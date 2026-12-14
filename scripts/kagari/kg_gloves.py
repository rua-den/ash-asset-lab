"""Fingerless gloves: thin leather shell over palm, back of hand and thumb base (fingers stay bare),
cut from the real hand surface. The forearm wrap overlaps the wrist end."""
import math

import bmesh
from mathutils import Matrix, Vector

import kg_common as C
import kg_outfit as O

GROUPS = {"hand_l", "hand_r", "thumb_01_l", "thumb_01_r"}


def build(rig, M):
    bm = O.body_shell(rig, GROUPS, 0.0042, absx=0.700, extra=lambda c: abs(c.x) > 0.612, smooth=2,
                      min_member=0.45, floor=0.05)
    ob = C.make_object("K_Gloves", bm, M["leather"])
    C.decimate(ob, 0.6)
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    C.box_uv(b2, 2.0)
    parts = [b2]
    for sign in (-1, 1):
        center, _ = rig.bone("hand_l" if sign > 0 else "hand_r")
        center.x -= sign * 0.005
        rows = []
        for dx in (-0.008, 0.007):
            row = []
            for j in range(18):
                angle = 2 * math.pi * j / 18
                ray = Vector((0, math.cos(angle), math.sin(angle)))
                start = center + Vector((dx * sign, 0, 0))
                p, _ = rig.ray(start + ray * 0.07, -ray, 0.08)
                row.append((p if p is not None else start + ray * 0.025) + ray * 0.010)
            rows.append(row)
        parts.append(C.loft(rows, closed=True, uv_scale=(1.1, 0.3), flip=sign > 0))
        stud = bmesh.new()
        bmesh.ops.create_cone(stud, cap_ends=True, segments=8, radius1=0.004, radius2=0.0034,
                              depth=0.0032, matrix=Matrix.Translation(rows[0][4].lerp(rows[1][4], 0.5)))
        for face in stud.faces:
            face.material_index = 1
        parts.append(stud)
    joined = C.merge(parts)
    joined.to_mesh(ob.data)
    joined.free()
    ob.data.materials.append(M["brass"])
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    return ob
