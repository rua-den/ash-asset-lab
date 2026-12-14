"""Bias-cut shoulder mantle, lapped chest panel and separate leather throat guard."""

import math

import bmesh
from mathutils import Matrix, Vector

import kg_common as C


def weights(co):
    side = "clavicle_l" if co.x > 0 else "clavicle_r"
    shoulder = .47 * C.smoothstep(.06, .22, abs(co.x))
    neck = .64 * C.smoothstep(1.44, 1.54, co.z) * (1 - shoulder)
    return {"spine_03": 1 - shoulder - neck, "neck_01": neck, side: shoulder}


def _point(t, a, lap=0.0):
    s, c = math.sin(a), math.cos(a)
    bend = math.sin(math.pi * t)
    width = .106 + .135 * (1 - (1 - t) ** 1.7)
    fold = t * (.007 * math.sin(6 * a + .75 * t) + .003 * math.sin(12 * a - 1.1 * t))
    depth = C.lerp(.105, .164 if c < 0 else .168, t) + fold
    drop = .130 + .059 * abs(s) ** 1.7 + .011 * max(0, -c)
    z = 1.512 - t * drop + .051 * abs(s) ** 2 * bend + .45 * fold
    z += .010 * abs(s)**4 * math.sin(math.pi * t**1.45)
    return Vector(((width + fold) * s - .005 * t, .035 - c * (depth + lap), z + .011 * s * t))


def _mantle():
    rows = []
    for j in range(12):
        t = j / 11
        gap = .12 + .22 * t
        rows.append([_point(t, C.lerp(gap, 2 * math.pi - gap, k / 37)) for k in range(38)])
    return rows


def _lap():
    rows = []
    for j in range(9):
        row = []
        for k in range(23):
            u = k / 22
            edge = .94 - .24 * C.smoothstep(.26, 1.0, u) + .032 * math.sin(math.pi * u)
            t = C.lerp(.07 + .05 * u, edge, j / 8)
            a = C.lerp(-.50 - .31 * t, .43 + .18 * t, u)
            row.append(_point(t, a, .005))
        rows.append(row)
    return rows


def _finished_cloth(name, rows, M, thickness):
    ob = C.make_object(name, C.loft(rows, uv_scale=(2.9, 1.25), flip=True), M["wine"])
    ob.data.materials.append(M["wine_dark"])
    C.thin_shell(ob, thickness)
    return ob


def _trim(ob, rows):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    edge = [row[0] for row in rows] + rows[-1][1:] + [row[-1] for row in rows[-2::-1]]
    binding = C.tube(edge, .0015, sides=5)
    C.box_uv(binding, 4)
    for face in binding.faces:
        face.material_index = 1
    merged = C.merge([bm, binding])
    merged.to_mesh(ob.data)
    merged.free()


def _collar(rig, M):
    rows = []
    for z, rx, ry, gap in ((1.445,.097,.091,.17), (1.470,.088,.090,.11),
                           (1.494,.074,.082,.095), (1.517,.071,.081,.13),
                           (1.535,.073,.082,.18)):
        rows.append([Vector((rx * math.sin(a), .029 - ry * math.cos(a), z))
                     for a in (gap + (2 * math.pi - 2 * gap) * i / 30 for i in range(31))])
    collar = C.loft(rows, uv_scale=(2.1, .48))
    trim = [C.tube(row, .0017, sides=4, cap=True) for row in rows[1::2] + rows[-1:]]
    brass = bmesh.new()
    for position in (_point(.23, -.38, .009), _point(.19, .45, .009)):
        x, y, z = position
        center = Vector((x, y, z))
        ring = [center + Vector((.007 * math.cos(a), 0, .007 * math.sin(a)))
                for a in (2 * math.pi * i / 12 for i in range(12))]
        brass = C.merge([brass, C.tube(ring, .0019, sides=5, closed=True)])
        bmesh.ops.create_cone(brass, cap_ends=True, segments=10, radius1=.0048, radius2=.0042,
                              depth=.0036, matrix=Matrix.Translation(center) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for face in brass.faces:
        face.material_index = 2
    for part in trim:
        C.box_uv(part, 3.2)
        for face in part.faces:
            face.material_index = 1
    ob = C.make_object("K_Collar", C.merge([collar, *trim, brass]), M["leather"])
    for key in ("wine_dark", "brass"):
        ob.data.materials.append(M[key])
    C.rig_object(ob, rig)
    C.formula_weights(ob, weights)
    return ob


def build(rig, M):
    mantle_rows, lap_rows = _mantle(), _lap()
    mantle = _finished_cloth("K_Mantle", mantle_rows, M, .0023)
    lap = _finished_cloth("K_MantleLap", lap_rows, M, .0028)
    for ob, rows in ((mantle, mantle_rows), (lap, lap_rows)):
        _trim(ob, rows)
        C.rig_object(ob, rig)
        C.formula_weights(ob, weights)
    return [mantle, lap, _collar(rig, M)]
