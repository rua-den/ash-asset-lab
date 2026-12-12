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
    y = C.table(BACK, z)[0] + 0.034 + 0.175 * t ** 1.5 - 0.06 * u * u * (1 - 0.5 * t) + fold + fine
    zz = z - 0.045 * (0.5 + 0.5 * math.sin(3 * math.pi * u + 1.2 * t)) * C.smoothstep(0.86, 1.0, t)
    return C.Vector((u * half * (1 + 0.03 * math.sin(3 * math.pi * u + 1.2 * t)), y, zz))


def build(rig, M, cols=26, rows=34):
    grid = [[point(-1 + 2 * i / (cols - 1), j / (rows - 1)) for i in range(cols)] for j in range(rows)]
    bm = C.loft(grid, closed=False, uv_scale=(1.7, 3.3), flip=False)
    for f in bm.faces:
        f.material_index = 0
    edge = [r[0] for r in grid] + grid[-1][1:] + [r[-1] for r in grid[::-1]][1:]
    roll = C.tube(edge, 0.0052, sides=5)
    pipe = C.tube(grid[-3], 0.0022, sides=4)
    for f in roll.faces:
        f.material_index = 1
    for f in pipe.faces:
        f.material_index = 2
    bm = C.merge([bm, roll, pipe])
    ob = C.make_object("K_Cape", bm, M["wine"])
    ob.data.materials.append(M["wine_dark"])
    ob.data.materials.append(M["brass"])
    C.rig_object(ob, rig)
    chain = [(0.98, "pelvis"), (1.10, "spine_01"), (1.22, "spine_02"), (1.36, "spine_03")]
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, chain))
    return ob
