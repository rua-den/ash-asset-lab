"""Fit the source A silhouette to the unchanged Quaternius rest skeleton."""
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Matrix, Vector


def smooth(low, high, value):
    x = max(0, min(1, (value - low) / (high - low)))
    return x * x * (3 - 2 * x)


def mix(a, b, t):
    return {name: (1 - t) * a.get(name, 0) + t * b.get(name, 0) for name in a.keys() | b.keys()}


def source_bones(arm):
    """Landmarks measured against the front/side slices of the imported model, in metres."""
    landmarks = {
        "pelvis": (0.015, -0.058, 0.906),
        "spine_01": (0.012, -0.064, 1.027),
        "spine_02": (0.008, -0.072, 1.142),
        "spine_03": (0.006, -0.073, 1.268),
        "neck_01": (0.018, -0.061, 1.447),
        "Head": (0.021, -0.074, 1.514),
        "clavicle_l": (0.039, -0.082, 1.374),
        "clavicle_r": (-0.022, -0.092, 1.374),
        "upperarm_l": (0.155, -0.050, 1.362),
        "upperarm_r": (-0.153, -0.063, 1.359),
        "lowerarm_l": (0.205, -0.047, 1.170),
        "lowerarm_r": (-0.207, -0.060, 1.176),
        "hand_l": (0.251, -0.087, 0.940),
        "hand_r": (-0.254, -0.119, 0.938),
        "thigh_l": (0.102, -0.035, 0.895),
        "thigh_r": (-0.107, -0.076, 0.903),
        "calf_l": (0.112, -0.031, 0.570),
        "calf_r": (-0.132, -0.082, 0.585),
        "foot_l": (0.147, 0.008, 0.119),
        "foot_r": (-0.165, -0.040, 0.126),
        "ball_l": (0.151, -0.083, 0.029),
        "ball_r": (-0.186, -0.142, 0.032),
        "fingertip_l": (0.261, -0.108, 0.786),
        "fingertip_r": (-0.266, -0.142, 0.777),
        "toe_l": (0.161, -0.139, 0.018),
        "toe_r": (-0.205, -0.194, 0.019),
    }
    follow = {
        "spine_01": "spine_02", "spine_02": "spine_03", "neck_01": "Head",
        "pelvis": "spine_01", "spine_03": "neck_01",
    }
    for side in ("l", "r"):
        follow.update({f"{a}_{side}": f"{b}_{side}" for a, b in (
            ("clavicle", "upperarm"), ("upperarm", "lowerarm"), ("lowerarm", "hand"),
            ("hand", "fingertip"), ("thigh", "calf"), ("calf", "foot"),
            ("foot", "ball"), ("ball", "toe"),
        )})
    transforms = {}
    matrices = arm.data.bones
    for name in landmarks.keys() & matrices.keys():
        bone = matrices[name]
        head = bone.head_local
        target = Vector(landmarks[name])
        matrix = Matrix.Identity(4)
        if name in follow:
            axis = bone.tail_local - head
            if name.startswith("hand"):
                axis = matrices["middle_03_" + name[-1]].tail_local - head
            span = Vector(landmarks[follow[name]]) - target
            unit = axis.normalized()
            shrink = span.length / axis.length
            outer = Matrix([[unit[i] * unit[j] for j in range(3)] for i in range(3)])
            align = axis.rotation_difference(span).to_matrix()
            matrix = (align @ (Matrix.Identity(3) + (shrink - 1) * outer)).to_4x4()
        matrix.translation = target - matrix.to_3x3() @ head
        transforms[name] = matrix
    return transforms


def region_weights(point, rgb, cape_override=None):
    x, y, z = point
    x = abs(x - 0.005)
    side = "_l" if point.x > 0.005 else "_r"
    red, green, blue = rgb
    red_fabric = smooth(0.055, 0.155, red - green) * (1 - smooth(0.27, 0.44, green))

    pelvis = {"pelvis": 1}
    torso = mix(pelvis, {"spine_01": 1}, smooth(0.91, 1.10, z))
    torso = mix(torso, {"spine_02": 1}, smooth(1.07, 1.23, z))
    torso = mix(torso, {"spine_03": 1}, smooth(1.22, 1.39, z))
    torso = mix(torso, {"neck_01": 1}, smooth(1.40, 1.49, z))
    torso = mix(torso, {"Head": 1}, smooth(1.45, 1.53, z))

    legs = mix({"thigh" + side: 1}, {"calf" + side: 1}, 1 - smooth(0.516, 0.635, z))
    legs = mix(legs, {"foot" + side: 1}, 1 - smooth(0.079, 0.175, z))
    toe = (1 - smooth(0.045, 0.102, z)) * (1 - smooth(-0.145, -0.076, y))
    legs = mix(legs, {"ball" + side: 1}, toe)
    leg_amount = (1 - smooth(0.81, 0.99, z)) * (0.55 + 0.45 * smooth(0.006, 0.11, x))
    base = mix(torso, legs, leg_amount)

    arms = mix({"upperarm" + side: 1}, {"lowerarm" + side: 1}, 1 - smooth(1.109, 1.237, z))
    arms = mix(arms, {"hand" + side: 1}, 1 - smooth(0.896, 0.982, z))
    arms = mix(arms, {"clavicle" + side: 1}, smooth(1.329, 1.429, z))
    arm_border = 0.122 + 0.305 * max(0, 1.25 - z)
    transition = 0.011 + 0.026 * smooth(1.23, 1.36, z)
    arm_amount = smooth(arm_border - transition, arm_border + transition, x)
    arm_amount *= smooth(0.738, 0.771, z) * (1 - smooth(1.396, 1.472, z))
    base = mix(base, arms, arm_amount)

    rear = smooth(-0.024, 0.058, y) * (1 - smooth(1.10, 1.32, z))
    trailing = red_fabric * (1 - smooth(1.25, 1.335, z)) * smooth(0.35, 0.43, z)
    cape_amount = max(trailing, rear * (1 - smooth(0.085, 0.16, x)))
    if z < 0.38:
        cape_amount = 0
    if cape_override is not None:
        cape_amount = cape_override
    cape = mix({"spine_02": 1}, {"spine_03": 1}, smooth(1.08, 1.31, z))
    cape = mix(cape, {"pelvis": 1}, (1 - smooth(0.60, 1.31, z)) * 0.78)
    return mix(base, cape, cape_amount)


def atlas_vertex_colors(mesh, image):
    w, h = image.size
    pixels = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    pixels = pixels.reshape(h, w, 4)
    accum = np.zeros((len(mesh.vertices), 3))
    n = np.zeros(len(mesh.vertices))
    uv_layer = mesh.uv_layers.active.data
    for loop in mesh.loops:
        u, v = uv_layer[loop.index].uv
        accum[loop.vertex_index] += pixels[min(h - 1, int(v % 1 * h)),
                                          min(w - 1, int(u % 1 * w)), :3]
        n[loop.vertex_index] += 1
    return accum / np.maximum(1, n[:, None])


def laplacian_weights(mesh, weights):
    neighbors = defaultdict(list)
    for edge in mesh.edges:
        a, b = edge.vertices
        neighbors[a].append(b)
        neighbors[b].append(a)
    for _ in range(3):
        next_weights = []
        for i, ws in enumerate(weights):
            count = len(neighbors[i])
            mean = defaultdict(float)
            for j in neighbors[i]:
                for name, value in weights[j].items():
                    if value > 0.001:
                        mean[name] += value / count
            next_weights.append(mix(ws, mean, 0.46) if count else ws)
        weights = next_weights
    return weights


def skin(obj, arm, transforms, weights):
    groups = {name: obj.vertex_groups.new(name=name) for name in sorted(transforms)}
    for vertex, candidates in zip(obj.data.vertices, weights, strict=True):
        keep = sorted(((name, w) for name, w in candidates.items() if w > 0.003),
                      key=lambda item: (-item[1], item[0]))[:4]
        total = sum(w for _, w in keep)
        matrix = Matrix(((0, 0, 0, 0),) * 4)
        for name, weight in keep:
            normalized = float(weight / total)
            matrix += transforms[name] * normalized
            groups[name].add([vertex.index], normalized, "REPLACE")
        vertex.co = matrix.inverted() @ vertex.co
    mod = obj.modifiers.new("Quaternius 65 | normalized body weights", "ARMATURE")
    mod.object = arm
    obj.parent = arm
    obj.data.update()


def normalize_donor_weights(obj):
    """Match the four-weight interchange budget before saving the editable file."""
    by_index = {group.index: group for group in obj.vertex_groups}
    for vertex in obj.data.vertices:
        weights = sorted(((g.group, g.weight) for g in vertex.groups if g.weight > 1e-6),
                         key=lambda row: (-row[1], row[0]))
        keep = weights[:4]
        total = sum(weight for _, weight in keep)
        if not total:
            raise RuntimeError(f"No donor weights for {obj.name} vertex {vertex.index}")
        for index, _ in weights[4:]:
            by_index[index].remove([vertex.index])
        for index, weight in keep:
            by_index[index].add([vertex.index], weight / total, "REPLACE")
