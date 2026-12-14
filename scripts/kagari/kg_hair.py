"""Hair: scalp cap + clumped strand ribbons, all conformed to the real skull by ray-casting
the body mesh. Short dark hair with swept bangs, side locks and crown volume. Rigid to Head."""
import math
import random

import bmesh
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
            lift = 0.007 + 0.008 * C.smoothstep(0.1, 0.9, t) + 0.0015 * math.sin(az * 5 + t * 3)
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
    # --- swept bangs: two overlapping layers form a soft curtain across the forehead (sweep to +X)
    for layer, (nb, w0, l0, l1, off) in enumerate(((14, 0.022, 0.008, 0.011, 0.0), (15, 0.013, 0.011, 0.015, 0.5))):
        for i in range(nb):
            t = (i + off) / (nb - 1)
            az0 = C.lerp(-0.90, 0.72, t) + rnd.uniform(-0.03, 0.03)
            sweep = 0.12 + 0.27 * t + rnd.uniform(-0.04, 0.06)
            e0 = el_low(az0) + math.radians(8)
            e1 = math.radians(12 + 8 * math.sin(i * 1.7 + layer) + rnd.uniform(-3, 4) + (8 if t < 0.25 else 0))
            s = strand(rig, az0, az0 + sweep, e0, e1, w0 + 0.005 * rnd.random(),
                       lift0=l0, lift1=l1 + 0.003 * rnd.random(), n=9)
            if s:
                parts.append(s)
    # --- side locks framing the face down to the jaw (choppy bob, goal board)
    for sgn in (-1, 1):
        for k, (az, ln, wd) in enumerate(((0.91, -34, 0.030), (1.07, -43, 0.030), (1.22, -39, 0.028),
                                         (1.38, -33, 0.026), (1.54, -27, 0.025))):
            s = strand(rig, sgn * az, sgn * (az + 0.09), math.radians(38 - 5 * k), math.radians(ln), wd,
                       lift0=0.012, lift1=0.022, n=10, curve=(1.0, 1.0))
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
