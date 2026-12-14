"""Draped shoulder mantle, turn-back facing and high leather throat collar."""

import math

import bmesh
from mathutils import Matrix, Vector

import kg_common as C


def _cloth(rows=13, columns=44):
    grid = []
    for j in range(rows):
        t = j / (rows - 1)
        gap = C.lerp(0.18, 0.58, t ** 1.3)
        row = []
        for i in range(columns):
            theta = gap + (2 * math.pi - 2 * gap) * i / (columns - 1)
            s, c = math.sin(theta), math.cos(theta)
            rx = 0.106 + 0.139 * (1 - (1 - t) ** 1.75)
            fold = (0.0045 * math.sin(6 * theta + 0.7 * t) +
                    0.0020 * math.sin(11 * theta - 1.1 * t)) * t
            ry = C.lerp(0.105, 0.151 if c < 0 else 0.144, t) + fold
            drop = 0.128 + 0.062 * abs(s) ** 1.75 + 0.011 * max(0, -c)
            shoulder_ease = 0.036 * abs(s) ** 2 * math.sin(math.pi * t)
            z = 1.51 - drop * t + shoulder_ease + 0.40 * fold + 0.004 * s * t
            row.append(Vector(((rx + fold) * s, 0.038 - ry * c, z)))
        grid.append(row)
    return grid


def weights(co):
    side = "clavicle_l" if co.x > 0 else "clavicle_r"
    shoulder = 0.53 * C.smoothstep(0.06, 0.22, abs(co.x))
    neck = 0.65 * C.smoothstep(1.44, 1.54, co.z) * (1 - shoulder)
    return {"spine_03": 1 - shoulder - neck, "neck_01": neck, side: shoulder}


def _collar():
    # Flared leather throat guard. The front is held by a pair of brass hooks.
    rings = []
    for z, rx, ry, gap in ((1.454, 0.096, 0.100, 0.12), (1.482, 0.081, 0.091, 0.11),
                           (1.51, 0.073, 0.083, 0.14), (1.53, 0.074, 0.085, 0.21)):
        rings.append([Vector((rx * math.sin(a), 0.031 - ry * math.cos(a), z))
                      for a in (gap + (2 * math.pi - 2 * gap) * k / 31 for k in range(32))])
    collar = C.loft(rings, uv_scale=(2.5, 0.5))
    welt = C.tube(rings[-1], 0.002, sides=4)
    C.box_uv(welt, 3.3)
    return collar, welt


def build(rig, M):
    rows = _cloth()
    ob = C.make_object("K_Mantle", C.loft(rows, uv_scale=(3.3, 1.2), flip=True), M["wine"])
    for key in ("wine_dark", "leather", "brass"):
        ob.data.materials.append(M[key])
    C.thin_shell(ob, 0.0026)
    cloth = bmesh.new()
    cloth.from_mesh(ob.data)
    border = [row[0] for row in rows] + rows[-1][1:] + [row[-1] for row in rows[-2::-1]]
    binding = C.tube(border, 0.0018, sides=5)
    C.box_uv(binding, 4.0)
    for face in binding.faces:
        face.material_index = 2
    collar = _collar()
    for part in collar:
        for face in part.faces:
            face.material_index = 2
    hooks = bmesh.new()
    for side in (-1, 1):
        center = Vector((side * 0.028, -0.067, 1.477))
        arc = [center + Vector((0.008 * math.cos(theta), 0, 0.009 * math.sin(theta)))
               for theta in (2 * math.pi * k / 12 for k in range(12))]
        hooks = C.merge([hooks, C.tube(arc, 0.0018, sides=5, closed=True)])
    bmesh.ops.create_cube(hooks, size=1, matrix=Matrix.Translation((0, -0.072, 1.477))
                          @ Matrix.Diagonal((0.044, 0.005, 0.006, 1)))
    for face in hooks.faces:
        face.material_index = 3
    joined = C.merge([cloth, binding, *collar, hooks])
    joined.to_mesh(ob.data)
    joined.free()
    C.rig_object(ob, rig)
    C.formula_weights(ob, weights)
    return ob
