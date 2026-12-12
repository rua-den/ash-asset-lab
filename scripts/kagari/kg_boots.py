"""Boots: leather shell cut from the real calf/foot with a toe box, toe spring, a real sole slab,
a rolled cuff, an ankle strap and a small aged-brass buckle on each boot."""
import math

import bmesh
from mathutils import Matrix, Vector

import kg_common as C
import kg_outfit as O

GROUPS = {"calf_l", "calf_r", "foot_l", "foot_r", "ball_l", "ball_r"}
TOP = 0.50


def _offset(co):
    return 0.0135 + 0.0045 * C.smoothstep(0.11, 0.02, co.z)


def _slab_ring(bm, side, z, band=0.006, extra=0.0045, bins=20):
    pts = [v.co for v in bm.verts if abs(v.co.z - z) < band and (v.co.x > 0) == (side > 0)]
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    rad = [0.0] * bins
    for p in pts:
        a = math.atan2(p.x - cx, -(p.y - cy)) % (2 * math.pi)
        k = int(a / (2 * math.pi) * bins) % bins
        rad[k] = max(rad[k], math.hypot(p.x - cx, p.y - cy))
    for k in range(bins):
        if rad[k] == 0:
            rad[k] = sum(rad) / max(1, sum(1 for r in rad if r))
    ring = [Vector((cx + math.sin((k + .5) / bins * 2 * math.pi) * (rad[k] + extra),
                    cy - math.cos((k + .5) / bins * 2 * math.pi) * (rad[k] + extra), z)) for k in range(bins)]
    return (cx, cy), ring


def build(rig, M, ratio=0.55):
    bm = O.body_shell(rig, GROUPS, _offset, z=(-0.03, TOP), smooth=4, min_member=0.5)
    bm.normal_update()
    # --- sole slab: extrude the flat underside downward
    bot = [f for f in bm.faces if f.normal.z < -0.55 and all(v.co.z < 0.055 for v in f.verts)]
    ret = bmesh.ops.extrude_face_region(bm, geom=bot)
    newv = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    for v in newv:
        v.co.z -= 0.026
    # chunky heel: the rear part of the sole sits lower
    for sgn in (1, -1):
        vs = [v for v in newv if (v.co.x > 0) == (sgn > 0)]
        if vs:
            cy0 = sum(v.co.y for v in vs) / len(vs)
            for v in vs:
                if v.co.y > cy0 + 0.02:
                    v.co.z -= 0.014
    # flare the sole edge slightly outwards (about each foot's centroid)
    for sgn in (1, -1):
        vs = [v for v in newv if (v.co.x > 0) == (sgn > 0)]
        if vs:
            cx = sum(v.co.x for v in vs) / len(vs)
            cy = sum(v.co.y for v in vs) / len(vs)
            for v in vs:
                d = Vector((v.co.x - cx, v.co.y - cy, 0))
                if d.length > 1e-6:
                    v.co += d.normalized() * 0.005
    # round the toe box: heavy smoothing of the forefoot erases the toe bumps of the base foot
    toe = [v for v in bm.verts if v.co.y < -0.075 and v.co.z < 0.115]
    for _ in range(6):
        bmesh.ops.smooth_vert(bm, verts=toe, factor=0.7, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    # toe spring
    for v in bm.verts:
        if v.co.z < 0.06 and v.co.y < -0.10:
            v.co.z += 0.014 * C.smoothstep(-0.10, -0.20, v.co.y)
    bm.normal_update()
    ob = C.make_object("K_Boots", bm, M["leather"])
    C.decimate(ob, ratio)
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    C.box_uv(b2, 1.6)
    b2.to_mesh(ob.data)
    b2.free()
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)

    # --- rolled cuff + ankle strap + brass buckle (merged into the same object, material slots)
    mb = bmesh.new()
    mb.from_mesh(ob.data)
    ref = O.body_shell(rig, GROUPS, 0.0135, z=(-0.03, TOP), smooth=3)
    parts = []
    brass = bmesh.new()
    for side in (1, -1):
        (cx, cy), cuff = _slab_ring(ref, side, TOP - 0.004, extra=0.0035)
        parts.append(C.tube(cuff, 0.0062, sides=5, closed=True))
        for zs in (0.30, 0.415):
            (cx, cy), strap = _slab_ring(ref, side, zs, extra=0.0035)
            rows = [[Vector((p.x, p.y, p.z - 0.011)) for p in strap], [Vector((p.x, p.y, p.z + 0.011)) for p in strap]]
            parts.append(C.loft(rows, closed=True, uv_scale=(1, 1)))
            out = max(strap, key=lambda p: p.x * side)
            bmesh.ops.create_cube(brass, size=1.0,
                                  matrix=Matrix.Translation(out + Vector((side * 0.004, 0, 0))) @
                                  Matrix.Diagonal((0.008, 0.016, 0.022, 1.0)))
    for p in parts:
        for f in p.faces:
            f.material_index = 0
    for f in brass.faces:
        f.material_index = 1
        f.smooth = False
    mb_parts = [mb] + parts + [brass]
    merged = C.merge(mb_parts)
    merged.to_mesh(ob.data)
    merged.free()
    ob.data.materials.append(M["brass"])
    ref.free()
    C.transfer_weights(ob, rig)
    return ob
