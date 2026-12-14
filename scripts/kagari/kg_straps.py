"""Leather rig from the goal board: diagonal chest strap, asymmetric thigh straps and a hip pouch.
Everything conforms to the real torso/leg surface
(ray-cast / measured outlines), sits on top of the 1.05 cm tunic shell, and is rigged to the same bones."""
import math

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import kg_common as C
import kg_outfit as O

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


def _thigh_ring(shell, hip, knee, height, bins=32):
    center = hip.lerp(knee, (height - hip.z) / (knee.z - hip.z))
    ring = []
    for k in range(bins):
        angle = 2 * math.pi * k / bins
        outward = Vector((math.sin(angle), -math.cos(angle), 0))
        location, _, _, _ = shell.ray_cast(center + outward * 0.22, -outward, 0.22)
        if location is None:
            raise ValueError(f"thigh strap misses the trousers at z={height:.3f}, angle={angle:.2f}")
        ring.append(location + outward * 0.004)
    return ring


def build(rig, M, outfit):
    leather, brass = [], bmesh.new()
    # ---- diagonal chest strap (from the +X shoulder to the -X hip), brass buckle ring on it
    n = 14
    pts = [(C.lerp(0.105, -0.112, i / (n - 1)), C.lerp(1.385, 1.125, i / (n - 1))) for i in range(n)]
    path = _path_on_chest(rig, pts, CLEAR + 0.0035)
    if path:
        leather.append(_ribbon(path, 0.020))
        pb, nb = path[8]
        pa, _ = path[7]
        pc, _ = path[9]
        t = (pc - pa).normalized()
        w = t.cross(nb).normalized()
        rot = Matrix((w, t, nb)).transposed()
        for dy in (-0.0105, 0.0105):  # buckle frame bars across the strap
            _box(brass, pb + t * dy + nb * 0.004, rot, (0.027, 0.004, 0.006))
        for dx in (-0.012, 0.012):
            _box(brass, pb + w * dx + nb * 0.004, rot, (0.004, 0.025, 0.006))
        _box(brass, pb + nb * 0.0055, rot, (0.004, 0.022, 0.005))  # prong
    # The pouch side carries two thigh keepers. The opposite leg stays clean.
    side, bone = -1, "thigh_r"
    if outfit is None:  # also support a straps-only build
        leg = O.body_shell(rig, O.TORSO_ARMS_LEGS, CLEAR, z=(0.36, 1.535), absx=0.625)
    else:
        leg = bmesh.new()
        leg.from_mesh(outfit.data)
    bmesh.ops.delete(leg, geom=[v for v in leg.verts if v.co.x * side < 0], context="VERTS")
    shell = BVHTree.FromBMesh(leg)
    leg.free()
    hip, knee = rig.bone(bone)
    for height in (0.82, 0.695):
        rows = [_thigh_ring(shell, hip, knee, height + dz) for dz in (-0.012, 0.012)]
        leather.append(C.loft(rows, closed=True, uv_scale=(2.0, 0.4)))
        index = (len(rows[0]) // 8) * side
        outward = Vector((side, -1, 0)).normalized()
        across = outward.cross(Vector((0, 0, 1)))
        rotation = Matrix((across, outward, Vector((0, 0, 1)))).transposed()
        buckle = rows[0][index].lerp(rows[1][index], 0.5) + outward * 0.003
        for dz in (-0.010, 0.010):
            _box(brass, buckle + Vector((0, 0, dz)), rotation, (0.032, 0.005, 0.004))
        for dx in (-0.014, 0, 0.014):
            _box(brass, buckle + across * dx, rotation, (0.004, 0.005, 0.019))
    # ---- hip pouch on the -X side, hung from the belt
    cy, prof = rig.ring_profile(0.95, bins=48)
    r = prof[36][1] + CLEAR + 0.018
    px, py, pz = -r, cy + 0.012, 0.93
    rows = []
    for dz, width, depth in ((-0.042, 0.015, 0.029), (-0.028, 0.020, 0.037),
                             (0.024, 0.020, 0.038), (0.041, 0.017, 0.035)):
        rows.append([Vector((px + width * sx, py + depth * sy, pz + dz))
                     for sx, sy in ((0.7, -1), (1, -0.72), (1, 0.72), (0.7, 1),
                                    (-0.7, 1), (-1, 0.72), (-1, -0.72), (-0.7, -1))])
    pouch = C.loft(rows, closed=True, cap_first=True, cap_last=True)
    flap = [[Vector((px - x, py + y, pz + z)) for y in ys] for x, z, ys in (
        (0.004, 0.043, (-0.037, -0.019, 0, 0.019, 0.037)),
        (0.020, 0.032, (-0.038, -0.019, 0, 0.019, 0.038)),
        (0.023, 0.005, (-0.029, -0.018, 0, 0.018, 0.029)))]
    leather.append(C.loft(flap))
    _box(pouch, Vector((px - 0.003, py, 1.029)), Matrix.Identity(3), (0.012, 0.019, 0.124))
    _box(pouch, Vector((px - 0.004, py, 1.074)), Matrix.Identity(3), (0.016, 0.024, 0.013))
    C.box_uv(pouch, 4.0)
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
    return [o for o in (ob, bobj) if o is not None]
