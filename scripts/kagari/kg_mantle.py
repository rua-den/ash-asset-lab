"""Shoulder mantle: two layered crimson capelets (long under-layer, shorter upper layer) with a front
opening closed by a small aged-brass clasp, scalloped hems, rolled edges and red piping.
Rigged to spine/clavicle (not to the arms) so it does not stretch when the arms move."""
import math

import bmesh
from mathutils import Matrix

import kg_common as C

# z, centre-y, rx, ry_front, ry_back   (under-layer; upper layer = +0.014 on all radii)
TAB_B = [(1.20, -0.020, 0.215, 0.140, 0.150),
         (1.26, -0.018, 0.226, 0.150, 0.158),
         (1.32, -0.012, 0.240, 0.160, 0.166),
         (1.38, 0.015, 0.258, 0.152, 0.166),
         (1.43, 0.035, 0.216, 0.122, 0.142),
         (1.47, 0.042, 0.165, 0.108, 0.122),
         (1.51, 0.045, 0.128, 0.102, 0.112)]
GAP = 0.14  # half-angle of the front opening


def layer(z0, grow, N=44):
    zs = [z0 + (1.51 - z0) * k / 9 for k in range(10)]
    rows = []
    for z in zs:
        yc, rx, ryf, ryb = C.table(TAB_B, z)
        rx, ryf, ryb = rx + grow, ryf + grow, ryb + grow
        row = []
        for i in range(N):
            az = GAP + (2 * math.pi - 2 * GAP) * i / (N - 1)
            c, s = math.cos(az), math.sin(az)
            fold_weight = 0.35 + 0.65 * C.smoothstep(1.42, 1.26, z)
            f = 1 + 0.05 * math.sin(8 * az + 3 * z) * fold_weight
            f += 0.0035 * math.sin(17 * az - 5 * z) * fold_weight
            ry = C.lerp(ryb, ryf, 0.5 + 0.5 * c)
            dz = -0.022 * (0.5 + 0.5 * math.cos(7 * az)) * C.clamp(1 - (z - z0) / 0.05)  # scalloped hem
            # hem swings out a little (cloth weight), more at the back
            flare = 0.012 * C.clamp(1 - (z - z0) / 0.08)
            row.append(C.Vector((rx * s * f * (1 + flare), yc - ry * c * f * (1 + flare), z + dz)))
        rows.append(row)
    return rows


def weights(co):
    side = "clavicle_l" if co.x > 0 else "clavicle_r"
    cl = 0.25 * C.smoothstep(0.06, 0.20, abs(co.x))
    if co.z >= 1.40:
        return {"spine_03": 0.62 - cl * 0.4, "neck_01": 0.10 if co.z > 1.46 else 0.0, side: cl + 0.28}
    if co.z >= 1.29:
        return {"spine_03": 0.75 - cl * 0.5, side: cl + 0.2, "spine_02": 0.05}
    return {"spine_02": 0.6, "spine_03": 0.4}


def build(rig, M):
    parts = []
    for z0, grow, mat_i, rollmat in ((1.26, 0.0, 1, 1), (1.345, 0.014, 0, 0)):
        rows = layer(z0, grow)
        bm = C.loft(rows, closed=False, uv_scale=(4.3, 1.0), flip=True)
        for f in bm.faces:
            f.material_index = mat_i
        hem = C.tube(rows[0], 0.0055, sides=5)
        le = C.tube([r[0] for r in rows], 0.0050, sides=5)
        re = C.tube([r[-1] for r in rows], 0.0050, sides=5)
        for t in (hem, le, re):
            for f in t.faces:
                f.material_index = rollmat
        parts += [bm, hem, le, re]
        if mat_i == 0:  # red piping just above the upper layer hem
            pipe = C.tube(rows[1], 0.0022, sides=4)
            for f in pipe.faces:
                f.material_index = 2
            parts.append(pipe)
    # brass clasp at the front opening of the collar
    yc, rx, ryf, ryb = C.table(TAB_B, 1.455)
    cl = bmesh.new()
    bmesh.ops.create_cone(cl, cap_ends=True, segments=14, radius1=0.0155, radius2=0.0155, depth=0.006,
                          matrix=Matrix.Translation((0, yc - ryf - 0.016, 1.455)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    bmesh.ops.create_cone(cl, cap_ends=True, segments=10, radius1=0.0075, radius2=0.0050, depth=0.006,
                          matrix=Matrix.Translation((0, yc - ryf - 0.0205, 1.455)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for f in cl.faces:
        f.material_index = 3
        f.smooth = True
    parts.append(cl)
    bm = C.merge(parts)
    ob = C.make_object("K_Mantle", bm, M["wine"])
    for k in ("wine_dark", "brass", "brass"):
        ob.data.materials.append(M[k])
    # slot order: 0 wine, 1 wine_dark, 2 thread, 3 brass
    ob.data.materials[0], ob.data.materials[1] = M["wine"], M["wine_dark"]
    C.rig_object(ob, rig)
    C.formula_weights(ob, weights)
    return ob
