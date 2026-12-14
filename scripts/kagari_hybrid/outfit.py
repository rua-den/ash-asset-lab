"""Keep the Tripo drape and atlas, and isolate cape motion from the limbs."""
from collections import defaultdict

import bmesh
import bpy
from mathutils import Matrix, Vector

from bind import smooth


def aperture_field(p):
    x, y, z = p
    # A broad temple opening tapers at the collar and crown.
    w = 0.069 + 0.041 * smooth(1.455, 1.555, z) - 0.047 * smooth(1.633, 1.706, z)
    return max(abs(x - 0.016) - w, 1.447 - z, z - 1.690, y + 0.053)


def clip_face_aperture(obj):
    """Cut only the fused face patch, interpolating each original atlas loop at the cut."""
    source = obj.data
    coords = [v.co.copy() for v in source.vertices]
    values = [aperture_field(v) for v in coords]
    uv = source.uv_layers.active.data
    crossed = {}
    border = []
    faces, loops = [], []

    def intersection(a, b, ua, ub):
        t = values[a] / (values[a] - values[b])
        key = tuple(sorted((a, b)))
        if key not in crossed:
            crossed[key] = len(coords)
            coords.append(coords[a].lerp(coords[b], t))
        return crossed[key], ua.lerp(ub, t)

    for face in source.polygons:
        indices = list(face.vertices)
        uvs = [uv[i].uv.copy() for i in face.loop_indices]
        output = []
        cut = []
        for i, b in enumerate(indices):
            a = indices[i - 1]
            if (values[a] < 0) != (values[b] < 0):
                entry = intersection(a, b, uvs[i - 1], uvs[i])
                cut.append(entry)
                output.append(entry)
            if values[b] >= 0:
                output.append((b, uvs[i]))
        if len(output) >= 3:
            faces.append([i for i, _ in output])
            loops.append([coord for _, coord in output])
        if len(cut) == 2:
            border.append(cut)
    sculpt_faces = len(faces)
    turned = {}
    for a, b in border:
        for i, _ in (a, b):
            if i not in turned:
                p = coords[i]
                target = Vector((0.016, p.y + 0.40, 1.567))
                offset = (target - p).normalized() * 0.007
                turned[i] = len(coords)
                coords.append(p + offset)
        faces.append([b[0], a[0], turned[a[0]], turned[b[0]]])
        loops.append([b[1], a[1], a[1], b[1]])

    used = sorted({i for face in faces for i in face})
    to_index = {old: new for new, old in enumerate(used)}
    mesh = bpy.data.meshes.new("Tripo fitted hood aperture and original atlas")
    mesh.from_pydata([coords[i] for i in used], [], [[to_index[i] for i in face] for face in faces])
    mesh.update()
    layer = mesh.uv_layers.new(name=source.uv_layers.active.name)
    texture = source.materials[0]
    mesh.materials.append(texture)
    for polygon, coordinates in zip(mesh.polygons, loops, strict=True):
        polygon.use_smooth = True
        for index, point in zip(polygon.loop_indices, coordinates, strict=True):
            layer.data[index].uv = point
        if polygon.index >= sculpt_faces:
            polygon.use_smooth = False
    obj.data = mesh
    return len(border)


def cape_scores(mesh, colors):
    """Use paint and shape jointly so highlights and the inner cape stay with the drape."""
    scores = []
    for face in mesh.polygons:
        x, y, z = face.center
        r, g, _ = colors[list(face.vertices)].mean(axis=0)
        wool = smooth(0.030, 0.115, float(r - g))
        # Compare cross sections with the original side silhouette. The cape
        # diverges from the boots below the knee and from the hands at the wrist.
        depth = 0.023 + 0.052 * (1 - smooth(0.57, 1.02, z))
        back = smooth(depth - 0.020, depth + 0.014, y)
        outside_edge = smooth(0.211, 0.259, abs(x - 0.010))
        side_fold = outside_edge * (1 - smooth(0.765, 0.860, z))
        wrapped_edge = outside_edge * wool * smooth(-0.073, -0.011, y)
        nearest_coat = max(back * (0.74 + 0.26 * wool), side_fold, wrapped_edge)
        hem = smooth(0.365, 0.409, z)
        neckline = 1 - smooth(1.277, 1.325, z)
        scores.append(nearest_coat * hem * neckline)
    return scores


def split_cape(obj, colors):
    mesh = obj.data
    scores = cape_scores(mesh, colors)
    connected = defaultdict(list)
    for face in mesh.polygons:
        for edge in face.edge_keys:
            connected[edge].append(face.index)
    adjacent = defaultdict(set)
    for faces in connected.values():
        for index in faces:
            adjacent[index].update(other for other in faces if other != index)
    labels = [score > 0.57 for score in scores]
    for _ in range(5):
        labels = [0.56 * score + 0.44 * sum(labels[j] for j in adjacent[i])
                  / max(1, len(adjacent[i])) > 0.53 for i, score in enumerate(scores)]

    pending = {i for i, label in enumerate(labels) if label}
    components = []
    while pending:
        queue = [pending.pop()]
        for i in queue:
            for neighbor in adjacent[i] & pending:
                pending.remove(neighbor)
                queue.append(neighbor)
        components.append(queue)
    keep_component = set(max(components, key=len))
    labels = [i in keep_component for i in range(len(labels))]

    cape = obj.copy()
    cape.data = mesh.copy()
    bpy.context.scene.collection.objects.link(cape)
    cape.name = "Kagari separated Tripo drape"
    for target, keep in ((obj, False), (cape, True)):
        bm = bmesh.new()
        bm.from_mesh(target.data)
        discard = [face for face in bm.faces if labels[face.index] != keep]
        bmesh.ops.delete(bm, geom=discard, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(target.data)
        bm.free()
        target.data.update()

    # Lift side folds away from upper legs. The hem remains the original fold
    # shape and is dragged from the torso rather than a wrist or calf.
    for vertex in cape.data.vertices:
        x, y, z = vertex.co
        lower = 1 - smooth(0.60, 1.33, z)
        vertex.co.y += lower * (0.057 + 0.026 * smooth(0.15, 0.33, abs(x)))
        vertex.co.x *= 1 + 0.018 * lower
    cape.data.update()
    return cape


def cape_weights(point):
    z = point.z
    anchor = smooth(0.76, 1.33, z)
    return {"spine_03": anchor, "pelvis": 1 - anchor}

def add_roll_fold(cape, source_coords, transforms, clip_ranges):
    """Gather the separated drape in the stock rolls while leaving every bone key untouched."""
    cape.shape_key_add(name="Basis")
    key = cape.shape_key_add(name="Drape fold for roll")
    for target, point in zip(key.data, source_coords, strict=True):
        tuck = 1 - smooth(0.54, 1.31, point.z)
        x, y, z = point
        folded = Vector((x * (1 + 0.20 * tuck), y + 0.039 * tuck,
                         z + 0.77 * max(0, 1.27 - z)))
        matrix = Matrix(((0, 0, 0, 0),) * 4)
        for name, weight in cape_weights(point).items():
            matrix += transforms[name] * weight
        target.co = matrix.inverted() @ folded
    data = cape.data.shape_keys.animation_data_create()
    for clip, (start, end) in clip_ranges.items():
        action = bpy.data.actions.new("Kagari fold " + clip)
        data.action = action
        for fraction, value in ((0.0, 0.0), (0.13, 0.78), (0.29, 1.0),
                                (0.61, 1.0), (0.80, 0.62), (1.0, 0.0)):
            key.value = value
            key.keyframe_insert(data_path="value", frame=start + (end - start) * fraction)
        slot = data.action_slot if hasattr(data, "action_slot") else None
        data.action = None
        track = data.nla_tracks.new()
        track.name = clip
        strip = track.strips.new(clip, start, action)
        if slot is not None:
            strip.action_slot = slot
        track.mute = True
    key.value = 0
