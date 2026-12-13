"""Boots: leather shell cut from the real calf/foot with a toe box, toe spring, a real sole slab,
a rolled cuff, an ankle strap and a small aged-brass buckle on each boot."""
import math

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import kg_common as C
import kg_outfit as O

GROUPS = {"calf_l", "calf_r", "foot_l", "foot_r", "ball_l", "ball_r"}
TOP = 0.50


def _offset(co):
    return 0.0135 + 0.0045 * C.smoothstep(0.11, 0.02, co.z)


def _strap_ring(shell, center, z, clearance, bins=24):
    """Cast inward onto the final boot shell at the height of each trim edge."""
    ring = []
    for k in range(bins):
        angle = k / bins * 2 * math.pi
        radial = Vector((math.sin(angle), -math.cos(angle), 0))
        location, _, _, _ = shell.ray_cast(Vector((*center, z)) + radial * 0.16, -radial, 0.16)
        if location is None:
            raise ValueError(f"boot trim lacks shell reference at z={z:.3f}, angle={angle:.2f}")
        ring.append(location + clearance * radial)
    return ring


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
    cuff_z = TOP - 0.012
    parts = []
    brass = bmesh.new()
    for side in (1, -1):
        boot = mb.copy()
        other_vertices = [v for v in boot.verts if v.co.x * side < 0]
        bmesh.ops.delete(boot, geom=other_vertices, context="VERTS")
        shell = BVHTree.FromBMesh(boot)
        boot.free()
        calf, ankle = rig.bone("calf_l" if side > 0 else "calf_r")

        def ring(z, clearance):
            center = ankle.lerp(calf, (z - ankle.z) / (calf.z - ankle.z))
            return _strap_ring(shell, (center.x, center.y), z, clearance)

        cuff = C.tube(ring(cuff_z, 0.006), 0.005, sides=6, closed=True)
        C.box_uv(cuff, 1.6)
        parts.append(cuff)
        for zs in (0.30, 0.415):
            rows = [ring(zs - 0.011, 0.004), ring(zs + 0.011, 0.004)]
            parts.append(C.loft(rows, closed=True, uv_scale=(1, 1)))
            out = max(ring(zs, 0.004), key=lambda p: p.x * side)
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
    C.transfer_weights(ob, rig)
    return ob
