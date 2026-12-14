"""Fitted medieval hood with a cut-back temple opening and a sewn neckline."""

import math

import bmesh

import kg_common as C

# Height, centre depth, width, brow radius and rear radius measured near the skull.
CUT = (
    (1.433, .047, .120, .126, .117), (1.465, .043, .113, .113, .114),
    (1.497, .037, .100, .101, .119), (1.53, .031, .088, .093, .123),
    (1.562, .024, .100, .100, .132), (1.594, .019, .105, .103, .132),
    (1.625, .016, .106, .107, .128), (1.657, .014, .107, .113, .122),
    (1.686, .012, .104, .114, .120), (1.707, .011, .101, .114, .116),
    (1.728, .012, .095, .108, .108), (1.744, .017, .089, .097, .100),
    (1.755, .026, .082, .087, .092), (1.768, .035, .067, .069, .076),
    (1.78, .045, .045, .047, .058), (1.79, .063, .020, .020, .035),
    (1.796, .071, .0, .0, .0),
)
OPENING = (
    (1.433, .0), (1.465, .24), (1.497, .67), (1.53, .99),
    (1.562, 1.20), (1.594, 1.38), (1.625, 1.49), (1.657, 1.51),
    (1.686, 1.42), (1.707, 1.28), (1.728, 1.06), (1.744, .78),
    (1.755, .42), (1.768, .0), (1.796, .0),
)


def _ring(row, sections):
    z, center, width, fore, rear = row
    gap = C.table(OPENING, z)[0]
    points = []
    for i in range(sections):
        t = i / (sections - 1)
        asymmetry = .073 * math.sin(math.pi * (z - 1.465) / .303) if gap else 0
        angle = C.lerp(gap - asymmetry, 2 * math.pi - gap - asymmetry, t)
        c, s = math.cos(angle), math.sin(angle)
        neck = C.smoothstep(1.65, 1.475, z)
        crown = C.smoothstep(1.73, 1.79, z)
        fold = (0.005 * math.sin(5 * angle + 17 * z)
                + 0.003 * math.sin(9 * angle - 26 * z)) * neck
        rim_pull = 0.009 * math.exp(-((z - 1.683) / .049) ** 2)
        rim_pull *= math.exp(-((min(t, 1 - t)) / .17) ** 2) if gap else 0
        radius = C.lerp(rear, fore, (1 + c) / 2)
        brow_cover = C.smoothstep(1.725, 1.754, z) * C.smoothstep(1.79, 1.773, z) * max(0, c)
        points.append(C.Vector(((width + fold) * s + .003 * crown,
                                center - (radius + fold) * c + rim_pull - .009 * brow_cover,
                                z - .034 * neck * max(0, -c) + .004 * s * neck + .006 * brow_cover)))
    return points


def build(rig, M, sections=39):
    rows = [_ring(row, sections) for row in CUT]
    outer = C.loft(rows, uv_scale=(2.4, 1.5))
    bmesh.ops.remove_doubles(outer, verts=outer.verts, dist=1e-5)
    ob = C.make_object("K_Hood", outer, M["wine"])
    ob.data.materials.append(M["wine_dark"])
    C.thin_shell(ob, .0026)

    opening = [row for item, row in zip(CUT, rows) if C.table(OPENING, item[0])[0]]
    arch = [rows[0][0]] + [row[0] for row in opening] + [rows[13][0]]
    arch += [row[-1] for row in reversed(opening)] + [rows[0][-1]]
    seam = C.tube(arch, .00165, sides=4, closed=False)
    crown = C.tube([row[sections // 2] for row in rows[4:-1]], .00125, sides=4)
    for part in (seam, crown):
        C.box_uv(part, 3.1)
        for face in part.faces:
            face.material_index = 1
    shell = bmesh.new()
    shell.from_mesh(ob.data)
    combined = C.merge([shell, seam, crown])
    combined.to_mesh(ob.data)
    combined.free()
    C.rig_object(ob, rig)
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, [(1.394, "spine_03"), (1.478, "neck_01"), (1.58, "Head")]))
    return ob
