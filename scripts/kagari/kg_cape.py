"""Lined calf-length cape, draped around the shoulder attachment with static skinned folds."""

import math

import bmesh

import kg_common as C

BACK = [(0.31, 0.127), (0.52, 0.125), (0.76, 0.145), (0.86, 0.168), (0.96, 0.172),
        (1.06, 0.152), (1.16, 0.105), (1.26, 0.102), (1.36, 0.127), (1.44, 0.137)]


def point(u, t):
    z = C.lerp(1.44, 0.35, t)
    half = 0.145 + 0.195 * t ** 0.83
    # Asymmetric broad folds are drawn into narrower gathers at the yoke.
    fold_u = u + 0.14 * t * (1 - u * u)
    fold = 0.5 + 0.5 * math.sin((4.7 - 1.6 * t) * math.pi * fold_u + 0.9 * t)
    amplitude = C.lerp(0.014, 0.065, t ** 1.65)
    fine = 0.010 * (1 - t) * math.sin(9 * math.pi * u - 2 * t)
    y = (C.table(BACK, z)[0] + 0.039 + 0.147 * t ** 1.3
         - 0.034 * u * u + amplitude * fold + fine)
    drift = -0.027 * t ** 1.8
    edge = C.smoothstep(0.72, 1.0, t)
    return C.Vector((u * half * (1 + 0.02 * fold) + drift,
                     y, z + edge * (0.029 * abs(u) ** 1.5 - 0.014 * fold + 0.012 * u)))


def build(rig, M, cols=24, rows=28):
    grid = [[point(-1 + 2 * i / (cols - 1), j / (rows - 1)) for i in range(cols)] for j in range(rows)]
    ob = C.make_object("K_Cape", C.loft(grid, uv_scale=(2.4, 3.2)), M["wine"])
    ob.data.materials.append(M["wine_dark"])
    C.thin_shell(ob, 0.0025)
    shell = bmesh.new()
    shell.from_mesh(ob.data)
    edge = [r[0] for r in grid] + grid[-1][1:] + [r[-1] for r in grid[-2::-1]]
    binding = C.tube(edge, 0.002, sides=4)
    C.box_uv(binding, 4.0)
    for face in binding.faces:
        face.material_index = 1
    joined = C.merge([shell, binding])
    joined.to_mesh(ob.data)
    joined.free()
    C.rig_object(ob, rig)
    chain = [(0.98, "pelvis"), (1.10, "spine_01"), (1.22, "spine_02"), (1.36, "spine_03")]
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, chain))
    return ob
