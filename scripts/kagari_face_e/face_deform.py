# Kagari face E: soft deformation field on rest-pose verts (Superhero_Female, Eyes, Eyebrows).
# Run inside Blender. Originals cached in bpy.app.driver_namespace["kg_orig"] so it is idempotent.
import bpy, math
from mathutils import Vector

P = dict(
    chin_raise=0.005,      # m lift at chin bottom (shortens lower face)
    jaw_narrow=0.12,       # x scale reduction at jaw/chin
    chin_point=0.0015,     # chin forward push
    nose_narrow=0.18, nose_flat=0.10,
    mouth_narrow=0.15, lip_full=0.0012,
    eye_scale=1.10, eye_tilt_deg=4.0, lid_drop=0.0012, lid_raise=0.0004,
    brow_drop=0.0015, brow_flatten=0.5, brow_thick=1.5, brow_inner_drop=0.0015,
)
P.update(bpy.app.driver_namespace.get("kg_params", {}))

def ss(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)

def fall(r, R):
    if r >= R: return 0.0
    q = r / R
    return (1 - q * q) ** 2

def plateau(r, r0, r1):
    return 1.0 if r <= r0 else (0.0 if r >= r1 else 1 - ss(r0, r1, r))

EYE_C = {1: Vector((0.0333, -0.066, 1.657)), -1: Vector((-0.0333, -0.066, 1.657))}

def eye_field(p, w_full=False):
    s = 1 if p.x >= 0 else -1
    c = EYE_C[s]
    d = p - c
    r = math.hypot(d.x, d.z)
    w = 1.0 if w_full else plateau(r, 0.021, 0.034) * ss(0.0, -0.04, p.y)
    if w <= 0: return p
    sc = 1 + (P["eye_scale"] - 1) * w
    a = math.radians(P["eye_tilt_deg"]) * w * s  # outer corner up
    dx, dz = d.x * sc, d.z * sc
    rx = dx * math.cos(a) - dz * math.sin(a)
    rz = dx * math.sin(a) + dz * math.cos(a)
    return Vector((c.x + rx, p.y, c.z + rz))

def lid_field(p, use_y=True):
    s = 1 if p.x >= 0 else -1
    c = EYE_C[s]
    dx, dz = p.x - c.x, p.z - c.z
    r = math.hypot(dx, dz)
    w = plateau(r, 0.011, 0.024) * (ss(-0.050, -0.062, p.y) if use_y else 1.0)
    if w <= 0: return p
    q = p.copy()
    if dz > 0:
        q.z -= P["lid_drop"] * w * ss(0.0, 0.004, dz)
    else:
        q.z += P["lid_raise"] * w * ss(0.0, 0.004, -dz)
    return q

def face_field(p):
    q = p.copy()
    wy = ss(-0.005, -0.05, p.y)
    if wy > 0:
        # lower face: shorten and narrow
        neck = ss(1.50, 1.535, p.z)
        lift = P["chin_raise"] * ss(1.595, 1.539, p.z) * neck * wy
        q.z += lift
        nar = P["jaw_narrow"] * ss(1.625, 1.55, p.z) * neck * ss(0.04, 0.0, p.y)
        q.x *= (1 - nar)
        q.y -= P["chin_point"] * fall((p - Vector((0, -0.09, 1.565))).length, 0.02)
        # nose
        w = fall((p - Vector((0, -0.098, 1.615))).length, 0.024)
        if w > 0:
            q.x *= (1 - P["nose_narrow"] * w)
            if p.y < -0.085:
                q.y += P["nose_flat"] * w * (-0.085 - p.y)
        # mouth
        w = fall((p - Vector((0, -0.094, 1.597))).length, 0.042)
        if w > 0:
            q.x *= (1 - P["mouth_narrow"] * w)
            q.y -= P["lip_full"] * fall(math.hypot(p.x, (p.z - 1.597) * 0.8), 0.013) * ss(-0.085, -0.092, p.y)
    return q

def brow_adjust(coords):
    # bin brow centreline by |x|
    bins = {}
    for p in coords:
        k = int(abs(p.x) / 0.004)
        bins.setdefault(k, []).append(p.z)
    curve = {k: sum(v) / len(v) for k, v in bins.items()}
    ks = sorted(curve)
    k0, k1 = ks[0], ks[-1]
    out = []
    for p in coords:
        k = int(abs(p.x) / 0.004)
        cz = curve[k]
        t = (k - k0) / max(1, (k1 - k0))
        line = curve[k0] + (curve[k1] - curve[k0]) * t
        target = cz + (line - cz) * P["brow_flatten"] - P["brow_drop"] - P["brow_inner_drop"] * (1 - t) ** 2
        out.append(Vector((p.x, p.y, target + (p.z - cz) * P["brow_thick"])))
    return out

def smooth_disp(me, src, new, iters=4, lam=0.5):
    nb = [[] for _ in src]
    for e in me.edges:
        a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    d = [n - o for n, o in zip(new, src)]
    act = [i for i, v in enumerate(src) if v.z > 1.50 and v.y < 0.03]
    for _ in range(iters):
        nd = list(d)
        for i in act:
            if nb[i]:
                avg = sum((d[j] for j in nb[i]), Vector()) / len(nb[i])
                nd[i] = d[i] + (avg - d[i]) * lam
        d = nd
    return [o + x for o, x in zip(src, d)]

def apply():
    orig = bpy.app.driver_namespace["kg_orig"]
    stats = {}
    for name in ("Superhero_Female", "Eyes", "Eyebrows"):
        me = bpy.data.objects[name].data
        src = orig[name]
        if name == "Superhero_Female":
            new = [lid_field(eye_field(face_field(p))) for p in src]
            new = smooth_disp(me, src, new, P.get('smooth_iters', 4))
        elif name == "Eyes":
            new = [eye_field(p, w_full=True) for p in src]
        else:
            brow_idx = [i for i, p in enumerate(src) if p.z > 1.668]
            adj = brow_adjust([src[i] for i in brow_idx])
            new = [lid_field(eye_field(p, w_full=True), use_y=False) for p in src]  # lashes follow the lids
            for i, p in zip(brow_idx, adj):
                new[i] = p
        mx = 0.0
        for v, a, b in zip(me.vertices, src, new):
            v.co = b
            mx = max(mx, (b - a).length)
        me.update()
        stats[name] = round(mx * 1000, 2)
    return stats

def reset():
    orig = bpy.app.driver_namespace["kg_orig"]
    for name, src in orig.items():
        me = bpy.data.objects[name].data
        for v, a in zip(me.vertices, src): v.co = a
        me.update()
