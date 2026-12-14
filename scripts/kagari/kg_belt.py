"""Belt: dark leather band that follows the measured waist outline, edge rolls, a small brass buckle
frame, a few small brass rivets and a short strap tail."""
import math

import bmesh
from mathutils import Matrix, Vector

import kg_common as C

Z0, Z1 = 1.095, 1.145


def build(rig, M):
    zc = (Z0 + Z1) / 2
    cy, prof = rig.ring_profile(zc, bins=48)
    clear = 0.0105 + 0.010

    def ring(z, extra=0.0):
        return [Vector((math.sin(a) * (r + clear + extra), cy - math.cos(a) * (r + clear + extra), z))
                for a, r in prof]
    lo, hi = ring(Z0), ring(Z1)
    band = C.loft([lo, hi], closed=True, uv_scale=(6.0, 0.6))
    for f in band.faces:
        f.material_index = 0
    parts = [band, C.tube(lo, 0.0035, 5, closed=True), C.tube(hi, 0.0035, 5, closed=True)]
    for i in (4, 12, 21, 29, 40, 44):
        path = [lo[i] + Vector((0, 0, -0.004)), lo[i].lerp(hi[i], 0.25).lerp(ring(Z0, 0.005)[i], 0.35),
                lo[i].lerp(hi[i], 0.83).lerp(ring(Z1, 0.005)[i], 0.65), hi[i] + Vector((0, 0, 0.004))]
        parts.append(C.tube(path, 0.0031, 5))
    # strap tail hanging from the buckle (front, slightly to the side)
    r0 = prof[0][1] + clear
    tail = []
    for j in range(7):
        t = j / 6
        z = Z0 - 0.098 * t
        tail.append([Vector((0.022 + 0.036 * t + dx, cy - r0 - 0.010 - 0.015 * t * t, z))
                     for dx in (-0.011, 0.0, 0.011)])
    parts.append(C.loft(tail, closed=False, uv_scale=(1, 1), flip=True))
    for p in parts:
        for f in p.faces:
            if f.material_index != 0:
                f.material_index = 0
    # brass hardware
    brass = bmesh.new()
    fy = cy - r0 - 0.004

    def box(loc, size):
        bmesh.ops.create_cube(brass, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1.0)))
    bx = (-0.004, 0.0)
    box((bx[0] - 0.016, fy, zc), (0.005, 0.009, 0.036))   # buckle frame: left bar
    box((bx[0] + 0.016, fy, zc), (0.005, 0.009, 0.036))   # right bar
    box((bx[0], fy, zc + 0.0165), (0.037, 0.009, 0.005))  # top bar
    box((bx[0], fy, zc - 0.0165), (0.037, 0.009, 0.005))  # bottom bar
    box((bx[0] + 0.004, fy - 0.001, zc), (0.0035, 0.008, 0.034))  # prong
    for sgn in (-1, 1):  # rivets
        for k in range(3):
            a = sgn * (0.45 + 0.22 * k)
            idx = int((a % (2 * math.pi)) / (2 * math.pi) * 48) % 48
            rr = prof[idx][1] + clear + 0.002
            ang = prof[idx][0]
            bmesh.ops.create_cone(brass, cap_ends=True, segments=6, radius1=0.0038, radius2=0.0030, depth=0.004,
                                  matrix=Matrix.Translation((math.sin(ang) * rr, cy - math.cos(ang) * rr, zc)) @
                                  Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for f in brass.faces:
        f.material_index = 1
    bm = C.merge(parts + [brass])
    ob = C.make_object("K_Belt", bm, M["leather"])
    ob.data.materials.append(M["brass"])
    C.rig_object(ob, rig)
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, [(0.98, "pelvis"), (1.22, "spine_01")]))
    return ob
