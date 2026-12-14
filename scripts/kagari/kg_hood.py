"""Hood: parametric loft around the measured head with a semi-elliptical face opening, a cowl that
drapes over neck and shoulders, a back tail, folds, a rolled rim and thin red piping."""
import math

import bmesh

import kg_common as C

# z, centre-y, rx, ry_front, ry_back   (head: width +-0.088, front y -0.09, back y +0.11, top 1.767)
TAB = [(1.425, 0.046, 0.128, 0.116, 0.137),
       (1.47, 0.036, 0.116, 0.103, 0.127),
       (1.52, 0.027, 0.109, 0.100, 0.127),
       (1.57, 0.020, 0.110, 0.101, 0.135),
       (1.62, 0.016, 0.112, 0.108, 0.136),
       (1.66, 0.014, 0.113, 0.117, 0.134),
       (1.70, 0.012, 0.113, 0.124, 0.128),
       (1.738, 0.012, 0.106, 0.123, 0.116),
       (1.76, 0.023, 0.092, 0.104, 0.104),
       (1.78, 0.034, 0.071, 0.071, 0.080),
       (1.794, 0.051, 0.039, 0.037, 0.055),
       (1.802, 0.070, 0.0, 0.0, 0.0)]
OPEN_BOTTOM, OPEN_TOP = 1.487, 1.748
ZS = sorted({z for z, *_ in TAB} | {round(1.442 + 0.014 * k, 4) for k in range(25)}
            | {OPEN_BOTTOM, OPEN_TOP})


def alpha(z):
    """Half-angle of the face opening at height z (semi-ellipse, 0 above the brim / below the chin)."""
    if not OPEN_BOTTOM < z < OPEN_TOP:
        return 0.0
    progress = (z - OPEN_BOTTOM) / (OPEN_TOP - OPEN_BOTTOM)
    return 2.53 * math.sqrt(progress * (1 - progress))


def ring(z, N):
    """One arc of the hood at height z; includes both opening edges."""
    yc, rx, ryf, ryb = C.table(TAB, z)
    a0 = alpha(z)
    pts = []
    for i in range(N):
        az = a0 + (2 * math.pi - 2 * a0) * i / (N - 1)
        c, s = math.cos(az), math.sin(az)
        ry = C.lerp(ryb, ryf, 0.5 + 0.5 * c)
        bw = max(0.0, -c) ** 2  # back weight
        # folds: stronger on the low cowl and at the back
        wf = C.smoothstep(1.70, 1.48, z)
        f = 1 + wf * (0.047 * math.sin(5 * az + 15 * z) + 0.026 * math.sin(9 * az - 20 * z))
        x = rx * s * f
        y = yc - ry * c * f
        zz = z + 0.006 * s * C.smoothstep(1.43, 1.60, z) * C.smoothstep(1.79, 1.69, z)
        if z < 1.55:  # back tail drapes lower over the shoulder blades
            zz = z - 0.07 * bw * (1.55 - z) / 0.18
        pts.append(C.Vector((x, y, zz)))
    return pts


def build(rig, M, N=40):
    rows = [ring(z, N) for z in ZS]
    bm = C.loft(rows, closed=False, uv_scale=(2.5, 1.5))
    # close the crown with a small cap by welding the last (tiny) ring
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    # Follow both edges to the shared endpoints. Bridging the last interior
    # row with a straight rim segment left a triangular gap over the brow.
    bottom = rows[ZS.index(OPEN_BOTTOM)][0]
    top = rows[ZS.index(OPEN_TOP)][0]
    opening_rows = [row for z, row in zip(ZS, rows) if OPEN_BOTTOM < z < OPEN_TOP]
    arch = [bottom] + [row[0] for row in opening_rows] + [top] + [row[-1] for row in reversed(opening_rows)]
    rim = C.tube(arch, 0.0019, sides=5, closed=True)
    C.box_uv(rim, 3.3)
    ob = C.make_object("K_Hood", bm, M["wine"])
    ob.data.materials.append(M["wine_dark"])
    C.thin_shell(ob, 0.003)
    # The rolled edge is a separate edit-mode island with the existing lining material.
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for face in rim.faces:
        face.material_index = 1
    combined = C.merge([bm, rim])
    combined.to_mesh(ob.data)
    combined.free()
    C.rig_object(ob, rig)
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, [(1.36, "spine_03"), (1.47, "neck_01"), (1.58, "Head")]))
    return ob
