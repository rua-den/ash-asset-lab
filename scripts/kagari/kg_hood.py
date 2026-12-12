"""Hood: parametric loft around the measured head with a semi-elliptical face opening, a cowl that
drapes over neck and shoulders, a back tail, folds, a rolled rim and thin red piping."""
import math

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
ZS = [1.37, 1.40, 1.43] + [round(1.45 + 0.016 * k, 4) for k in range(21)] + [1.785, 1.80, 1.815]


def alpha(z):
    """Half-angle of the face opening at height z (semi-ellipse, 0 above the brim / below the chin)."""
    zc, half, amax = 1.607, 0.134, 1.08
    t = 1 - ((z - zc) / half) ** 2
    return amax * math.sqrt(t) if t > 0 else 0.0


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
    import bmesh
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for f in bm.faces:
        f.material_index = 0
    # rim roll along the opening and a bottom hem roll (material 0 = wine), piping (material 1)
    left = [r[0] for r in rows if alpha(ZS[rows.index(r)]) > 0.02]
    right = [r[-1] for r in rows if alpha(ZS[rows.index(r)]) > 0.02]
    arch = left + right[::-1]
    rim = C.tube(arch, 0.0062, sides=6, closed=False)
    hem = C.tube(rows[0], 0.0055, sides=5, closed=False)
    inl = [r[1] for r in rows if alpha(ZS[rows.index(r)]) > 0.02]
    inr = [r[-2] for r in rows if alpha(ZS[rows.index(r)]) > 0.02]
    pipe = C.tube(inl + inr[::-1], 0.0022, sides=4, closed=False)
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
