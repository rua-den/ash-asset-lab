"""Hood: parametric loft around the measured head with a semi-elliptical face opening, a cowl that
drapes over neck and shoulders, a back tail, folds, a rolled rim and thin red piping."""
import math

import bmesh

import kg_common as C

# z, centre-y, rx, ry_front, ry_back   (head: width +-0.088, front y -0.09, back y +0.11, top 1.767)
TAB = [(1.37, 0.040, 0.150, 0.120, 0.150),
       (1.43, 0.040, 0.150, 0.118, 0.145),
       (1.47, 0.035, 0.138, 0.108, 0.140),
       (1.52, 0.020, 0.124, 0.100, 0.142),
       (1.57, 0.012, 0.120, 0.102, 0.152),
       (1.62, 0.010, 0.127, 0.112, 0.162),
       (1.66, 0.010, 0.132, 0.121, 0.169),
       (1.70, 0.010, 0.128, 0.117, 0.162),
       (1.74, 0.012, 0.126, 0.117, 0.152),
       (1.78, 0.020, 0.100, 0.094, 0.118),
       (1.80, 0.032, 0.062, 0.058, 0.074),
       (1.815, 0.045, 0.0, 0.0, 0.0)]
OPEN_BOTTOM, OPEN_TOP = 1.473, 1.741
ZS = sorted([1.37, 1.40, 1.43] + [round(1.45 + 0.016 * k, 4) for k in range(21)]
            + [OPEN_BOTTOM, OPEN_TOP, 1.785, 1.80, 1.815])


def alpha(z):
    """Half-angle of the face opening at height z (semi-ellipse, 0 above the brim / below the chin)."""
    if not OPEN_BOTTOM < z < OPEN_TOP:
        return 0.0
    progress = (z - OPEN_BOTTOM) / (OPEN_TOP - OPEN_BOTTOM)
    return 2.16 * math.sqrt(progress * (1 - progress))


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
        wf = 0.25 + 0.75 * C.smoothstep(1.60, 1.45, z)
        f = 1 + wf * (0.040 * math.sin(6 * az + 4 * z) + 0.018 * math.sin(11 * az - 7 * z)) * (0.4 + 0.6 * bw + 0.5 * (1 - bw))
        f += 0.004 * math.sin(17 * az + 9 * z) * wf
        x = rx * s * f
        y = yc - ry * c * f
        zz = z
        if z < 1.55:  # back tail drapes lower over the shoulder blades
            zz = z - 0.07 * bw * (1.55 - z) / 0.18
        if z > 1.72:  # peak tilts backwards
            y += 0.035 * C.smoothstep(1.72, 1.815, z)
        pts.append(C.Vector((x, y, zz)))
    return pts


def build(rig, M, N=48):
    rows = [ring(z, N) for z in ZS]
    bm = C.loft(rows, closed=False, uv_scale=(2.5, 1.5), cap_last=False, flip=True)
    # close the crown with a small cap by welding the last (tiny) ring
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for f in bm.faces:
        f.material_index = 0
    # Follow both edges to the shared endpoints. Bridging the last interior
    # row with a straight rim segment left a triangular gap over the brow.
    bottom = rows[ZS.index(OPEN_BOTTOM)][0]
    top = rows[ZS.index(OPEN_TOP)][0]
    opening_rows = [row for z, row in zip(ZS, rows) if OPEN_BOTTOM < z < OPEN_TOP]
    arch = [bottom] + [row[0] for row in opening_rows] + [top] + [row[-1] for row in reversed(opening_rows)]
    rim = C.tube(arch, 0.0062, sides=6, closed=True)
    hem = C.tube(rows[0][:-1], 0.0055, sides=5, closed=True)
    piping = [point + C.Vector((0, -0.006, 0)) for point in arch]
    pipe = C.tube(piping, 0.0017, sides=4, closed=True)
    C.box_uv(rim, 3.3)
    C.box_uv(hem, 3.3)
    for f in pipe.faces:
        f.material_index = 1
    for t in (rim, hem):
        for f in t.faces:
            f.material_index = 0
    bm = C.merge([bm, rim, hem, pipe])
    ob = C.make_object("K_Hood", bm, M["wine"])
    ob.data.materials.append(M["brass"])
    C.rig_object(ob, rig)
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, [(1.36, "spine_03"), (1.47, "neck_01"), (1.58, "Head")]))
    return ob
