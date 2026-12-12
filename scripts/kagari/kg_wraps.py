"""Forearm wraps: shingled helical ivory ribbons that follow the measured forearm radius,
with an end cuff at wrist and elbow. Weights follow the lowerarm bone."""
import math

import kg_common as C


def radius_profile(rig, side, n=20):
    head, tail = rig.bone("lowerarm_l" if side > 0 else "lowerarm_r")
    L = (tail - head).length
    axis = (tail - head).normalized()
    out = []
    for k in range(n):
        s = k / (n - 1)
        c = head + axis * (s * L)
        r = 0.0
        for v in rig.bm.verts:
            d = v.co - c
            a = d.dot(axis)
            if abs(a) < 0.007:
                r = max(r, (d - axis * a).length) if (d - axis * a).length < 0.09 else r
        out.append(r)
    return head, axis, L, out


def build(rig, M, turns=6.5, per_turn=20, width=0.040):
    parts = []
    for side in (1, -1):
        head, axis, L, prof = radius_profile(rig, side)
        s0, s1 = 0.05, 0.93
        K = int(turns * per_turn)
        rows = []
        for k in range(K):
            f = k / (K - 1)
            s = C.lerp(s0, s1, f)
            th = 2 * math.pi * turns * f + (0.4 if side > 0 else 2.4)
            turn_i = int(turns * f)
            r = C.table([(i / (len(prof) - 1), prof[i]) for i in range(len(prof))], s)[0]
            r += 0.011 + 0.0028 * (turn_i % 2)  # alternate layers
            taper = C.smoothstep(0.0, 0.03, f) * C.smoothstep(1.0, 0.97, f)
            w = width * (0.35 + 0.65 * taper)
            ctr = head + axis * (s * L)
            rad = C.Vector((0.0, math.cos(th), math.sin(th)))
            p = ctr + rad * r
            rows.append([p - axis * w / 2, p + rad * 0.0022, p + axis * w / 2])
        bm = C.loft(rows, closed=False, uv_scale=(1.0, turns * 1.5), flip=(side < 0))
        parts.append(bm)
        # cuffs (rolled end bands)
        for s in (0.045, 0.935):
            ctr = head + axis * (s * L)
            r = C.table([(i / (len(prof) - 1), prof[i]) for i in range(len(prof))], s)[0] + 0.0165
            ring = [ctr + C.Vector((0, math.cos(2 * math.pi * i / 24), math.sin(2 * math.pi * i / 24))) * r
                    for i in range(24)]
            parts.append(C.tube(ring, 0.0050, sides=5, closed=True))
    bm = C.merge(parts)
    ob = C.make_object("K_Wraps", bm, M["ivory"])
    C.rig_object(ob, rig)

    def w(co):
        side = "_l" if co.x > 0 else "_r"
        a = (abs(co.x) - 0.392) / 0.249
        up = 0.4 * C.smoothstep(0.12, 0.0, a)
        hd = 0.25 * C.smoothstep(0.88, 1.0, a)
        return {"lowerarm" + side: 1 - up - hd, "upperarm" + side: up, "hand" + side: hd}
    C.formula_weights(ob, w)
    return ob
