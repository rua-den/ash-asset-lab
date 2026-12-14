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
    band = C.loft([ring(Z0, -.0035), lo, hi, ring(Z1, -.0035), ring(Z0, -.0035)],
                  closed=True, uv_scale=(5.0, 0.7))
    bmesh.ops.remove_doubles(band, verts=band.verts, dist=1e-5)
    for f in band.faces:
        f.material_index = 0
    parts = [band, C.tube(lo, .00175, 5, closed=True), C.tube(hi, .00175, 5, closed=True)]
    raised_lo, raised_hi = ring(Z0, .006), ring(Z1, .006)
    for i in (4, 12, 21, 29, 40, 44):
        path = [lo[i] + Vector((0, 0, -0.004)), raised_lo[i].lerp(raised_hi[i], .16),
                raised_lo[i].lerp(raised_hi[i], .84), hi[i] + Vector((0, 0, 0.004))]
        parts.append(C.tube(path, 0.0031, 5))
    # strap tail hanging from the buckle (front, slightly to the side)
    r0 = prof[0][1] + clear
    for sign, length in ((1,.138),(-1,.099)):
        tail = []
        for j in range(17):
            t = j / 16
            z = Z0 - length * t
            x = sign * (.026 + (.099 if sign > 0 else .135) * t)
            end = .66 + .34 * C.smoothstep(1,.9,t)
            tail.append([Vector((x + dx * end, cy - r0 - .010 + .023 * t * t, z))
                         for dx in (-.013,-.003,.003,.013)])
        strip = C.loft(tail, uv_scale=(.5,1), flip=True)
        strip.faces.ensure_lookup_table()
        holes = [strip.faces[j*3+1] for j in (6,9,12)]
        bmesh.ops.delete(strip, geom=holes, context="FACES_ONLY")
        parts.append(strip)
        for edge in ([row[0] for row in tail], [row[-1] for row in tail]):
            parts.append(C.tube(edge,.0011,sides=4))
    for p in parts:
        for f in p.faces:
            if f.material_index != 0:
                f.material_index = 0
    # brass hardware
    brass = bmesh.new()
    fabric, _ = rig.ray(Vector((0, -.45, zc)), Vector((0, 1, 0)), .7)
    fy = min(cy - r0 - .008, fabric.y - .032) if fabric is not None else cy - r0 - .008

    def box(loc, size):
        bmesh.ops.create_cube(brass, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1.0)))
    bx = (-0.004, 0.0)
    frame = [(bx[0]+x, fy, zc+z) for x,z in ((-.025,-.019),(.025,-.019),(.029,-.015),
             (.029,.015),(.025,.019),(-.025,.019),(-.029,.015),(-.029,-.015))]
    brass = C.merge([brass, C.tube([Vector(p) for p in frame], .0038, sides=7, closed=True)])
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
