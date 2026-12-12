"""Leather rig from the goal board: diagonal chest strap with a brass buckle, minimal red stitch seams,
two buckled straps on each thigh and a hip pouch. Everything conforms to the real torso/leg surface
(ray-cast / measured outlines), sits on top of the 1.05 cm tunic shell, and is rigged to the same bones."""
import math

import bmesh
from mathutils import Matrix, Vector

import kg_common as C

CLEAR = 0.0105  # outfit shell offset


def _front_hit(rig, x, z):
    return rig.ray(Vector((x, -0.7, z)), Vector((0, 1, 0)), 1.5)


def _path_on_chest(rig, pts, lift):
    out = []
    for x, z in pts:
        loc, n = _front_hit(rig, x, z)
        if loc is None:
            return None
        out.append((loc + n * lift, n))
    return out


def _ribbon(path, width, bulge=0.0022):
    rows = []
    for k, (p, n) in enumerate(path):
        a = path[max(k - 1, 0)][0]
        b = path[min(k + 1, len(path) - 1)][0]
        t = (b - a).normalized()
        w = t.cross(n).normalized()
        rows.append([p - w * width / 2, p + n * bulge, p + w * width / 2])
    return C.loft(rows, closed=False, uv_scale=(1.0, 3.0))


def _box(bm, loc, rot, size):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ rot.to_4x4() @ Matrix.Diagonal((*size, 1.0)))


def _thigh_ring(rig, side, zc, extra, bins=20):
    pts = [v.co for v in rig.bm.verts if abs(v.co.z - zc) < 0.006 and (v.co.x > 0) == (side > 0) and abs(v.co.x) > 0.02]
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    rad = [0.0] * bins
    for p in pts:
        a = math.atan2(p.x - cx, -(p.y - cy)) % (2 * math.pi)
        k = int(a / (2 * math.pi) * bins) % bins
        rad[k] = max(rad[k], math.hypot(p.x - cx, p.y - cy))
    fill = sum(rad) / max(1, sum(1 for r in rad if r))
    rad = [r if r else fill for r in rad]
    ring = lambda dz: [Vector((cx + math.sin((k + .5) / bins * 2 * math.pi) * (rad[k] + extra),
                               cy - math.cos((k + .5) / bins * 2 * math.pi) * (rad[k] + extra), zc + dz))
                       for k in range(bins)]
    return (cx, cy), rad, ring


def build(rig, M):
    leather, brass, thread = [], bmesh.new(), []
    # ---- diagonal chest strap (from the +X shoulder to the -X hip), brass buckle ring on it
    n = 14
    pts = [(C.lerp(0.105, -0.150, i / (n - 1)), C.lerp(1.385, 1.125, i / (n - 1))) for i in range(n)]
    path = _path_on_chest(rig, pts, CLEAR + 0.0035)
    if path:
        leather.append(_ribbon(path, 0.030))
        pb, nb = path[8]
        pa, _ = path[7]
        pc, _ = path[9]
        t = (pc - pa).normalized()
        w = t.cross(nb).normalized()
        rot = Matrix((w, t, nb)).transposed()
        for dy in (-0.0105, 0.0105):  # buckle frame bars across the strap
            _box(brass, pb + t * dy + nb * 0.004, rot, (0.040, 0.004, 0.006))
        for dx in (-0.019, 0.019):
            _box(brass, pb + w * dx + nb * 0.004, rot, (0.004, 0.025, 0.006))
        _box(brass, pb + nb * 0.0055, rot, (0.004, 0.022, 0.005))  # prong
    # ---- minimal red stitch seams down the front of the tunic
    for x0, x1 in ((0.050, 0.040), (-0.050, -0.040)):
        sp = _path_on_chest(rig, [(C.lerp(x0, x1, i / 9), C.lerp(1.34, 1.15, i / 9)) for i in range(10)], CLEAR + 0.0018)
        if sp:
            thread.append(C.tube([p for p, _ in sp], 0.0016, 4))
    # ---- thigh straps (two per leg) with brass buckles on the outer side
    for side in (1, -1):
        for zc in (0.80, 0.63):
            (cx, cy), rad, ring = _thigh_ring(rig, side, zc, CLEAR + 0.006)
            leather.append(C.loft([ring(-0.014), ring(0.014)], closed=True, uv_scale=(2.0, 0.4)))
            out = max(ring(0.0), key=lambda p: p.x * side) + Vector((side * 0.006, 0, 0))
            _box(brass, out, Matrix.Identity(3), (0.006, 0.020, 0.030))
            _box(brass, out + Vector((side * 0.003, 0, 0)), Matrix.Identity(3), (0.004, 0.012, 0.020))
    # ---- hip pouch on the -X side, hung from the belt
    cy, prof = rig.ring_profile(0.95, bins=48)
    r = prof[36][1] + CLEAR + 0.018
    px, py, pz = -r, cy + 0.012, 0.93
    pouch = bmesh.new()
    _box(pouch, Vector((px, py, pz)), Matrix.Identity(3), (0.040, 0.078, 0.085))
    _box(pouch, Vector((px - 0.003, py, pz + 0.030)), Matrix.Identity(3), (0.046, 0.084, 0.040))  # flap
    _box(pouch, Vector((px - 0.002, py, 1.07)), Matrix.Identity(3), (0.012, 0.012, 0.05))  # belt loop strap
    _box(brass, Vector((px - 0.026, py, pz + 0.020)), Matrix.Identity(3), (0.005, 0.012, 0.012))  # clasp
    leather.append(pouch)

    parts_l = [b for b in leather if len(b.verts)]
    bl = C.merge(parts_l)
    ob = C.make_object("K_LeatherRig", bl, M["leather"])
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)

    mb = C.merge([brass]) if len(brass.verts) else None
    bobj = None
    if mb is not None:
        for f in mb.faces:
            f.smooth = False
        bobj = C.make_object("K_Hardware", mb, M["brass"])
        C.rig_object(bobj, rig)
        C.transfer_weights(bobj, rig)
    seam = None
    if thread:
        seam = C.make_object("K_Seams", C.merge(thread), M["thread"])
        C.rig_object(seam, rig)
        C.transfer_weights(seam, rig)
    return [o for o in (ob, bobj, seam) if o is not None]
