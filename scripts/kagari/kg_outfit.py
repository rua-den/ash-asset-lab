"""Fitted charcoal outfit (tunic + sleeves + trousers) cut from the real body surface, plus tunic
skirt panels. Generic `body_shell` is reused by the boots module."""
import math

import bmesh
from mathutils import Vector

import kg_common as C


def body_shell(rig, groups, offset, z=None, absx=None, extra=None, smooth=3, min_member=0.5, floor=0.12):
    """Shell of the body surface (offset along welded normals), cut to a bone-weight region.
    groups: set of bone names; z=(lo,hi); absx=max |x|; extra(co)->bool on face centres."""
    bm = rig.bm.copy()
    for l in list(bm.loops.layers.uv):
        bm.loops.layers.uv.remove(l)
    dl = bm.verts.layers.deform.active
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.normal_update()
    nrm = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts:
        o = offset(v.co) if callable(offset) else offset
        v.co += nrm[v] * o
    C.smooth_verts(bm, smooth, 0.5)
    planes = []
    if z:
        planes += [((0, 0, z[0]), (0, 0, 1), "inner"), ((0, 0, z[1]), (0, 0, 1), "outer")]
    if absx:
        planes += [((absx, 0, 0), (1, 0, 0), "outer"), ((-absx, 0, 0), (-1, 0, 0), "outer")]
    for co, no, side in planes:
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no,
                               clear_inner=(side == "inner"), clear_outer=(side == "outer"))
    gidx = {i for i, n in rig.gname.items() if n in groups}

    def memb(v):
        return sum(w for g, w in v[dl].items() if g in gidx)

    kill = []
    for f in bm.faces:
        m = [memb(v) for v in f.verts]
        if min(m) < floor or sum(m) / len(m) < min_member or (extra and not extra(f.calc_center_median())):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for f in bm.faces:
        f.smooth = True
    return bm


TORSO_ARMS_LEGS = {"spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "pelvis", "neck_01",
                   "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r",
                   "thigh_l", "thigh_r", "calf_l", "calf_r"}


def build_outfit(rig, M, ratio=0.42):
    bm = body_shell(rig, TORSO_ARMS_LEGS, 0.0105, z=(0.36, 1.535), absx=0.625)
    ob = C.make_object("K_Outfit", bm, M["charcoal"])
    C.decimate(ob, ratio)
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    C.box_uv(b2, 3.3)
    b2.to_mesh(ob.data)
    b2.free()
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    return ob


def panel(rig, side, z_belt=1.115, z_hem=0.74, cols=11, rows=10):
    """Tunic skirt panel hanging from the belt: side=-1 front, +1 back. The cloth clears the widest
    part of the body above it (running min/max of the body surface)."""
    zs = [C.lerp(z_belt, z_hem, j / (rows - 1)) for j in range(rows)]
    ys, run = [], None
    for z in zs:
        cy, prof = rig.ring_profile(z, bins=48)
        y = cy - prof[0][1] if side < 0 else cy + prof[24][1]
        run = y if run is None else (min(run, y) if side < 0 else max(run, y))
        ys.append(run)
    rows_pts = []
    for j, z in enumerate(zs):
        t = j / (rows - 1)
        half = 0.10 + 0.075 * t
        row = []
        for i in range(cols):
            u = -1 + 2 * i / (cols - 1)
            y = ys[j] + side * (0.026 + 0.045 * t ** 1.3) - side * 0.05 * u * u * (1 - t)
            y += side * 0.010 * math.sin(4 * math.pi * u + 2 * t) * t
            zz = z
            row.append(Vector((u * half, y, zz)))
        rows_pts.append(row)
    return rows_pts


def split_panel(grid):
    """Split a front/back panel into two disconnected leg-following flaps.

    Keep a narrow center opening, wider at the hem. Even the trim tube
    vertices remain on their assigned side (minimum gap > trim radius).
    """
    center = len(grid[0]) // 2
    if len(grid[0]) < 5 or len(grid[0]) % 2 == 0:
        raise ValueError("panel grid needs an odd number of columns >= 5")
    halves = []
    for sign in (-1, 1):
        half = []
        for j, row in enumerate(grid):
            t = j / (len(grid) - 1)
            gap = C.lerp(0.008, 0.020, t)
            cols = row[:center + 1] if sign < 0 else row[center:]
            pts = [v.copy() for v in cols]
            inner = pts[-1] if sign < 0 else pts[0]
            inner.x = sign * gap
            half.append(pts)
        halves.append(half)
    return halves


def build_panels(rig, M):
    parts = []
    for side in (-1, 1):
        for grid in split_panel(panel(rig, side, z_hem=0.76)):
            bm = C.loft(grid, closed=False, uv_scale=(0.4, 1.3), flip=(side > 0))
            for f in bm.faces:
                f.material_index = 0
            hem = C.tube(grid[-1], 0.0045, sides=5)
            le = C.tube([r[0] for r in grid], 0.0042, sides=5)
            re = C.tube([r[-1] for r in grid], 0.0042, sides=5)
            pipe = C.tube(grid[-2], 0.002, sides=4)
            for t in (hem, le, re):
                for f in t.faces:
                    f.material_index = 0
            for f in pipe.faces:
                f.material_index = 1
            parts += [bm, hem, le, re, pipe]
    bm = C.merge(parts)
    ob = C.make_object("K_TunicPanels", bm, M["charcoal"])
    ob.data.materials.append(M["thread"])
    C.rig_object(ob, rig)

    # Determine anatomical side from the actual armature, not a naming
    # convention. The mesh is constructed in the rig's world-space frame.
    thighs = ("thigh_l", "thigh_r")
    ordered = sorted(thighs, key=lambda name: (
        rig.arm.matrix_world @ rig.arm.data.bones[name].head_local).x)
    if not ((rig.arm.matrix_world @ rig.arm.data.bones[ordered[0]].head_local).x < 0
            < (rig.arm.matrix_world @ rig.arm.data.bones[ordered[1]].head_local).x):
        raise ValueError("expected thighs on opposite sides of the center plane")

    def w(co):
        # Belt stays attached to pelvis; lower flap follows only its own leg.
        # Unlike the previous 45% cap, hem follows thigh rotation fully.
        t = C.smoothstep(1.10, 0.90, co.z)
        thigh = ordered[1] if co.x > 0 else ordered[0]
        return {"pelvis": 1 - t, thigh: t}

    C.formula_weights(ob, w)
    return ob
