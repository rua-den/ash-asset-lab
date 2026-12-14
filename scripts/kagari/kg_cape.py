"""Lined calf-length cape, draped around the shoulder attachment with static skinned folds."""

import math

import bmesh

import kg_common as C

BACK = [(0.31, 0.127), (0.52, 0.125), (0.76, 0.145), (0.86, 0.168), (0.96, 0.172),
        (1.06, 0.152), (1.16, 0.105), (1.26, 0.102), (1.36, 0.127), (1.44, 0.137)]


def point(u, t):
    z = C.lerp(1.44, 0.354, t)
    half = 0.142 + 0.201 * t ** .78
    # A few deep gravity-driven folds diverge from small compressed yoke gathers.
    fold_u = u + .15*t*(1-u*u) - .046*math.sin(t*math.pi*1.8)
    fold = .52 + .32 * math.sin(3.65 * math.pi * fold_u + .65*t)
    fold += .16 * math.sin(7.10 * math.pi * fold_u - 1.55*t)
    amplitude = C.lerp(.012,.085,t**1.65)
    gathers = .014 * (1-t)**3 * math.sin(10*math.pi*u-2*t)
    y = (C.table(BACK, z)[0] + .048 + .125 * t ** 1.3
         - .032 * u * u + amplitude * fold + gathers)
    y = C.lerp(.142 + .008 * (1 - u*u), y, C.smoothstep(0, .19, t))
    drift = -.033 * t ** 1.8
    edge = C.smoothstep(0.72, 1.0, t)
    return C.Vector((u * half * (1 + 0.02 * fold) + drift,
                     y, z + edge * (.033 * abs(u) ** 1.55 - .018 * fold + .014 * u)))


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
    hem_stitch = [point(-1+2*i/(cols-1), .975) + C.Vector((0,.002,0)) for i in range(cols)]
    trim = C.tube(hem_stitch,.00125,sides=4)
    C.box_uv(trim,6)
    for face in trim.faces:
        face.material_index = 2
    joined = C.merge([shell, binding, trim])
    joined.to_mesh(ob.data)
    joined.free()
    ob.data.materials.append(M["thread"])
    C.rig_object(ob, rig)
    chain = [(0.98, "pelvis"), (1.10, "spine_01"), (1.22, "spine_02"), (1.36, "spine_03")]
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, chain))
    return ob
