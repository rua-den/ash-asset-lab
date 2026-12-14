"""Fit the replacement throat and bind facial pieces to the existing 65-joint armature."""


import bmesh
from mathutils import Vector

import kg_common as C


JOIN_Z = 1.517


def remove_original_head(body):
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.bisect_plane(
        bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-6,
        plane_co=(0, 0, JOIN_Z), plane_no=(0, 0, 1), clear_outer=True,
    )
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()


def fit_neck(head, legacy_rig):
    """Conform the hidden join to the original throat, then blend to the new neck."""
    for vertex in head.data.vertices:
        position = vertex.co
        if position.z >= 1.540:
            continue
        center = Vector((0, .043, position.z))
        direction = Vector((position.x, position.y - center.y, 0))
        if direction.length < 1e-6:
            continue
        direction.normalize()
        point, _ = legacy_rig.ray(center + direction * .15, -direction, .14)
        if point is None:
            continue
        target = point - direction * .00055
        weight = C.smoothstep(1.540, 1.519, position.z)
        # Preserve each level so interpolation and the old body join stay continuous in Z.
        position.x = C.lerp(position.x, target.x, weight)
        position.y = C.lerp(position.y, target.y, weight)
    head.data.update()


def head_weights(weights, position):
    influence = C.smoothstep(1.527, 1.561, position.z)
    blended = {name: w * (1 - influence) for name, w in weights.items()}
    blended["Head"] = blended.get("Head", 0.0) + influence
    if sum(blended.values()) < 1e-5:
        return C.blend_chain(position.z, [(1.510, "neck_01"), (1.557, "Head")])
    return blended


def bind_head(head, rig):
    C.transfer_weights(head, rig, head_weights)
    C.rig_object(head, rig)


def bind_details(objects, rig):
    for ob in objects:
        C.formula_weights(ob, lambda _: {"Head": 1.0})
        C.rig_object(ob, rig)
