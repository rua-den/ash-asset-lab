"""Long cape: shaped cloth hung from the shoulder blades with three broad folds, a flare away from
the legs (less clipping in combat), a scalloped hem, rolled edges and red piping.
Weights run spine_03 -> spine_02 -> spine_01 -> pelvis only (no leg bones)."""
import math

import kg_common as C

# z, y of the body's back surface (+ hips) that the cloth must clear
BACK = [(0.42, 0.120), (0.60, 0.125), (0.76, 0.145), (0.86, 0.168), (0.96, 0.172), (1.06, 0.152),
        (1.16, 0.105), (1.26, 0.102), (1.36, 0.127), (1.44, 0.137)]
Z_TOP, Z_BOT = 1.44, 0.44


def point(u, t):
    z = C.lerp(Z_TOP, Z_BOT, t)
    half = 0.15 + 0.25 * t ** 0.85
    # folds only push outward (>= 0) so troughs never dip behind the tunic panels / mantle
    amp = 0.002 + 0.085 * t ** 1.3
    fold = amp * (0.5 + 0.5 * math.sin(3 * math.pi * u + 1.2 * t))
    fine = 0.005 * (0.5 + 0.5 * math.sin(9 * math.pi * u + 5 * t))
    # A quieter second octave keeps the broad folds readable at game distance.
    fine += 0.0025 * (0.5 + 0.5 * math.sin(17 * math.pi * u - 3.5 * t)) * t ** 1.2
    y = C.table(BACK, z)[0] + 0.034 + 0.175 * t ** 1.5 - 0.06 * u * u * (1 - 0.5 * t) + fold + fine
    zz = z - 0.045 * (0.5 + 0.5 * math.sin(3 * math.pi * u + 1.2 * t)) * C.smoothstep(0.86, 1.0, t)
    return C.Vector((u * half * (1 + 0.03 * math.sin(3 * math.pi * u + 1.2 * t)), y, zz))


# Emblem from the goal board: a slim sigil cross (long vertical blade, crossbar, short lower bar, diamond
# finial and a base point). Each bar is a small grid sampled ON the cloth so it follows the folds.
T0, T1, HALF_U = 0.27, 0.56, 0.30      # cape (v) range and horizontal scale of the emblem box
EMBLEM_BARS = [  # (x0, x1, s0, s1) in a unit box, x in [-1,1], s in [0,1] top->bottom
    (-0.07, 0.07, 0.02, 0.92),
    (-0.52, 0.52, 0.24, 0.33),
    (-0.30, 0.30, 0.56, 0.62),
]
EMBLEM_TRIS = [  # polygons in (x, s): top diamond finial, bottom point, bar end caps
    [(0.0, 0.00), (0.17, 0.09), (0.0, 0.18), (-0.17, 0.09)],
    [(-0.13, 0.86), (0.13, 0.86), (0.0, 1.00)],
    [(-0.52, 0.22), (-0.62, 0.285), (-0.52, 0.35)],
    [(0.52, 0.22), (0.62, 0.285), (0.52, 0.35)],
]


def _on_cloth(x, sv, lift=0.0042):
    u, t = x * HALF_U, C.lerp(T0, T1, sv)
    p = point(u, t)
    n = (point(u + 1e-3, t) - point(u - 1e-3, t)).cross(point(u, t + 1e-3) - point(u, t - 1e-3))
    if n.y < 0:
        n = -n
    return p + n.normalized() * lift


def build_emblem():
    bms = []
    for x0, x1, s0, s1 in EMBLEM_BARS:
        nx, ns = 3, max(3, int(abs(s1 - s0) * (T1 - T0) / 0.02 * 6))
        rows = [[_on_cloth(C.lerp(x0, x1, i / (nx - 1)), C.lerp(s0, s1, j / (ns - 1))) for i in range(nx)]
                for j in range(ns)]
        bms.append(C.loft(rows, closed=False, uv_scale=(1, 1), flip=True))
    for poly in EMBLEM_TRIS:
        bm = C.bmesh.new()
        bm.loops.layers.uv.new("UVMap")
        try:
            bm.faces.new([bm.verts.new(_on_cloth(x, sv, 0.0052)) for x, sv in poly][::-1])
        except ValueError:
            pass
        bms.append(bm)
    for bm in bms:
        for f in bm.faces:
            f.material_index = 2
            f.smooth = False
    return bms


def build(rig, M, cols=26, rows=34):
    grid = [[point(-1 + 2 * i / (cols - 1), j / (rows - 1)) for i in range(cols)] for j in range(rows)]
    # Keep one continuous V span so the cape hem wear gradient appears only at
    # the actual lower hem instead of repeating as horizontal bands.
    bm = C.loft(grid, closed=False, uv_scale=(1.7, 1.0), flip=False)
    for f in bm.faces:
        f.material_index = 0
    edge = [r[0] for r in grid] + grid[-1][1:] + [r[-1] for r in grid[::-1]][1:]
    roll = C.tube(edge, 0.0052, sides=5)
    pipe = C.tube(grid[-3], 0.0022, sides=4)
    for f in roll.faces:
        f.material_index = 1
    for f in pipe.faces:
        f.material_index = 2
    bm = C.merge([bm, roll, pipe] + build_emblem())
    ob = C.make_object("K_Cape", bm, M["wine_cape"])
    ob.data.materials.append(M["wine_dark"])
    ob.data.materials.append(M["brass"])
    C.rig_object(ob, rig)
    chain = [(0.98, "pelvis"), (1.10, "spine_01"), (1.22, "spine_02"), (1.36, "spine_03")]
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, chain))
    return ob
