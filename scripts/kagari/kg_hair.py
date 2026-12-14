"""Hair: scalp cap + clumped strand ribbons, all conformed to the real skull by ray-casting
the body mesh. Short dark hair with swept bangs, side locks and crown volume. Rigid to Head."""
import math
import random

from mathutils import Vector

import kg_common as C

HC = Vector((0.0, 0.01, 1.66))  # skull centre (from measured landmarks)


def _dir(az, el):
    return Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))


def skull_point(rig, az, el, lift):
    d = _dir(az, el)
    loc, n = rig.ray(HC + d * 0.40, -d, 0.6)
    if loc is None:
        return None, None
    return loc + n * lift, n


def el_low(az):
    """Hairline elevation (radians) as a function of azimuth: low at the nape, high at the forehead."""
    a = abs((az + math.pi) % (2 * math.pi) - math.pi)  # 0 front .. pi back
    tab = [(0.0, 37), (0.6, 35), (1.2, 17), (1.7, 9), (2.3, -12), (3.15, -34)]
    deg = C.table(tab, a)[0]
    signed = (az + math.pi) % (2 * math.pi) - math.pi
    if signed > 0 and a < 1.3:  # swept part: hairline sits a bit lower on one side
        deg -= 5 * (1 - a / 1.3)
    return math.radians(deg)


def cap(rig, cols=44, rows=11):
    grid = []
    for j in range(rows):
        row = []
        for i in range(cols):
            az = 2 * math.pi * i / cols
            lo, hi = el_low(az), math.radians(84)
            t = j / (rows - 1)
            el = C.lerp(lo, hi, t ** 0.9)
            lift = 0.005 + 0.002 * C.smoothstep(0.1, 0.9, t) + 0.001 * math.sin(az * 5 + t * 3)
            p, _ = skull_point(rig, az, el, lift)
            if p is None:  # should not happen; fall back to the previous valid point
                p = row[-1] if row else HC
            row.append(p)
        grid.append(row)
    return C.loft(grid, closed=True, uv_scale=(2.0, 1.0), cap_last=True)


def strand(rig, az0, az1, el0, el1, width, lift0=0.010, lift1=0.016, n=9, bow=1.0, depth=0.0035,
           curve=(1.15, 0.9)):
    """Tapered, slightly arched ribbon hugging the skull from (az0,el0) to (az1,el1)."""
    pts = []
    for k in range(n):
        s = k / (n - 1)
        az = az0 + (az1 - az0) * s ** curve[0]
        el = el0 + (el1 - el0) * s ** curve[1]
        p, nrm = skull_point(rig, az, el, lift0 + (lift1 - lift0) * s)
        if p is None:
            return None
        pts.append((p, nrm))
    rows = []
    for k, (p, nrm) in enumerate(pts):
        a = pts[max(k - 1, 0)][0]
        b = pts[min(k + 1, len(pts) - 1)][0]
        t = (b - a).normalized()
        wv = t.cross(nrm).normalized()
        s = k / (len(pts) - 1)
        w = width * (1 - 0.96 * s ** 1.6) * bow
        rows.append([p - wv * w / 2, p + nrm * depth * (1 - s ** 2), p + wv * w / 2])
    return C.loft(rows, closed=False, uv_scale=(1.0, 1.0))


def build(rig, mat):
    rnd = random.Random(7)
    parts = [cap(rig)]
    # Long parent clumps sit over the scalp and split near the hairline.
    for i, (start, end, tip) in enumerate((
        (-.94, -.68, .03), (-.71, -.56, .18), (-.52, -.32, .15),
        (-.31, -.10, .14), (-.11, .18, .17), (.12, .41, .24),
        (.31, .63, .17), (.56, .88, .09), (.77, 1.06, -.03),
    )):
        for layer, width, lift in ((0, .027, .008), (1, .012, .011), (2, .009, .012)):
            shift = (-.028, .042, -.056)[layer]
            result = strand(rig, start + shift, end + shift, el_low(start) + .29,
                            tip + rnd.uniform(-.075, .075), width,
                            lift0=lift, lift1=lift + .002, n=9, depth=.0022,
                            curve=(.84, 1.15 + .2 * layer))
            if result is not None:
                parts.append(result)
    # --- side locks framing the face down to the jaw (choppy bob, goal board)
    for sgn in (-1, 1):
        for k, (az, ln, wd) in enumerate(((0.91, -34, 0.030), (1.07, -43, 0.030), (1.22, -39, 0.028),
                                         (1.38, -33, 0.026), (1.54, -27, 0.025))):
            s = strand(rig, sgn * az, sgn * (az + 0.09), math.radians(38 - 5 * k), math.radians(ln), wd,
                       lift0=0.009, lift1=0.016, n=10, curve=(1.0, 1.0))
            if s:
                parts.append(s)
    # --- crown volume flicks (back half only; the hood sits close to the brow)
    for i in range(7):
        az = math.pi + C.lerp(-1.3, 1.3, i / 6) + rnd.uniform(-0.08, 0.08)
        s = strand(rig, az, az + 0.30, math.radians(66), math.radians(38 + rnd.uniform(-3, 5)),
                   0.024, lift0=0.012, lift1=0.020, n=7)
        if s:
            parts.append(s)
    bm = C.merge(parts)
    ob = C.make_object("K_Hair", bm, mat)
    C.rig_object(ob, rig)

    def w(co):
        k = C.smoothstep(1.50, 1.60, co.z)
        return {"Head": k, "neck_01": 1 - k}
    C.formula_weights(ob, w)
    return ob
