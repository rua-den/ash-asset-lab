"""Boots: leather shell cut from the real calf/foot with a toe box, toe spring, a real sole slab,
a rolled cuff, an ankle strap and a small aged-brass buckle on each boot."""
import math

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import kg_common as C
import kg_outfit as O

GROUPS = {"calf_l", "calf_r", "foot_l", "foot_r", "ball_l", "ball_r"}
TOP = 0.50


def _offset(co):
    return 0.0135 + 0.0045 * C.smoothstep(0.11, 0.02, co.z)


def _round_toe(bm, y_tip_pad=0.004, y_start=-0.025, n=3.2, bins=0.014):
    """Replace the base foot's toe bumps with a smooth, rounded toe box: every vertex of a forefoot slice
    is re-placed on a superellipse whose radii are the (smoothed) slice extents, tapering to a round tip."""
    for side in (1, -1):
        vs = [v for v in bm.verts if (v.co.x > 0) == (side > 0) and v.co.y < y_start + 0.02 and v.co.z < 0.13]
        if not vs:
            continue
        ys = sorted(v.co.y for v in vs)
        y_tip = ys[int(len(ys) * 0.08)] - y_tip_pad  # ignore the few spikes of the base toes
        for v in vs:
            v.co.y = max(v.co.y, y_tip)
        slices = {}
        for v in vs:
            slices.setdefault(int((v.co.y - y_tip) / bins), []).append(v)
        keys = sorted(slices)
        ext = {}
        for k in keys:
            xs = [v.co.x for v in slices[k]]
            zs = [v.co.z for v in slices[k]]
            ext[k] = ((max(xs) + min(xs)) / 2, (max(zs) + min(zs)) / 2, (max(xs) - min(xs)) / 2, (max(zs) - min(zs)) / 2)

        def smooth(k):
            nb = [ext[j] for j in (k - 1, k, k + 1) if j in ext]
            return [sum(e[i] for e in nb) / len(nb) for i in range(4)]
        for k in keys:
            cx, cz, w, h = smooth(k)
            for v in slices[k]:
                t = C.clamp((v.co.y - y_tip) / (y_start - y_tip))
                taper = max(math.sqrt(max(1 - (1 - t) ** 2, 0.0)), 0.18)
                wt, ht = w * taper, h * (0.35 + 0.65 * taper)
                blend = C.smoothstep(y_start + 0.02, y_start - 0.02, v.co.y)
                dx, dz = (v.co.x - cx) / max(w, 1e-4), (v.co.z - cz) / max(h, 1e-4)
                d = (abs(dx) ** n + abs(dz) ** n) ** (1 / n)
                if d < 1e-6:
                    continue
                tx, tz = cx + dx / d * wt, cz + dz / d * ht
                v.co.x += (tx - v.co.x) * blend
                v.co.z += (tz - v.co.z) * blend


def _strap_ring(shell, center, z, clearance, bins=24):
    """Cast inward onto the final boot shell at the height of each trim edge."""
    ring = []
    for k in range(bins):
        angle = k / bins * 2 * math.pi
        radial = Vector((math.sin(angle), -math.cos(angle), 0))
        location, _, _, _ = shell.ray_cast(Vector((*center, z)) + radial * 0.16, -radial, 0.16)
        if location is None:
            raise ValueError(f"boot trim lacks shell reference at z={z:.3f}, angle={angle:.2f}")
        ring.append(location + clearance * radial)
    return ring


def build(rig, M, ratio=0.55):
    bm = O.body_shell(rig, GROUPS, _offset, z=(-0.03, TOP), smooth=4, min_member=0.5)
    _round_toe(bm)
    bm.normal_update()
    # --- sole: lower the underside smoothly (no extrusion => no jagged toe edge); heel sits lower still
    for sgn in (1, -1):
        vs = [v for v in bm.verts if (v.co.x > 0) == (sgn > 0) and v.co.z < 0.07]
        if not vs:
            continue
        cy0 = sum(v.co.y for v in vs) / len(vs)
        for v in vs:
            drop = 0.024 * C.smoothstep(0.035, -0.015, v.co.z)
            drop += 0.012 * C.smoothstep(cy0 + 0.01, cy0 + 0.07, v.co.y) * C.smoothstep(0.035, -0.015, v.co.z)
            v.co.z -= drop
    # toe spring
    for v in bm.verts:
        if v.co.z < 0.06 and v.co.y < -0.10:
            v.co.z += 0.014 * C.smoothstep(-0.10, -0.20, v.co.y)
    bm.normal_update()
    ob = C.make_object("K_Boots", bm, M["leather"])
    C.decimate(ob, ratio)
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    C.box_uv(b2, 1.6)
    b2.to_mesh(ob.data)
    b2.free()
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)

    # --- rolled cuff + ankle strap + brass buckle (merged into the same object, material slots)
    mb = bmesh.new()
    mb.from_mesh(ob.data)
    cuff_z = TOP - 0.012
    parts = []
    brass = bmesh.new()
    for side in (1, -1):
        boot = mb.copy()
        other_vertices = [v for v in boot.verts if v.co.x * side < 0]
        bmesh.ops.delete(boot, geom=other_vertices, context="VERTS")
        # Capture the lowest shell outline before freeing the BVH. This is a
        # reliable welt path even where the ankle-centered ray misses the
        # dropped sole at toe and heel angles.
        shell_points = [v.co.copy() for v in boot.verts]
        shell = BVHTree.FromBMesh(boot)
        boot.free()
        calf, ankle = rig.bone("calf_l" if side > 0 else "calf_r")

        def ring(z, clearance):
            center = ankle.lerp(calf, (z - ankle.z) / (calf.z - ankle.z))
            return _strap_ring(shell, (center.x, center.y), z, clearance)

        cuff = C.tube(ring(cuff_z, 0.006), 0.005, sides=6, closed=True)
        C.box_uv(cuff, 1.6)
        parts.append(cuff)
        # Low block heel and a narrow welt make the sole read as a constructed
        # boot from the isometric camera. Both are attached to the same calf
        # chain through the final weight transfer below.
        heel = bmesh.new()
        bmesh.ops.create_cube(
            heel, size=1.0,
            matrix=Matrix.Translation(Vector((ankle.x, ankle.y + 0.085, -0.006))) @
                   Matrix.Diagonal((0.045, 0.060, 0.026, 1.0)))
        for f in heel.faces:
            f.smooth = True
        parts.append(heel)
        low_z = min(p.z for p in shell_points)
        low = [p for p in shell_points if p.z <= low_z + 0.012]
        # Monotonic-chain hull gives a stable closed sole perimeter; angle
        # sorting the dense underside vertices can create self-crossing strips.
        xy = sorted({(round(p.x, 6), round(p.y, 6)): p for p in low}.items())
        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        lower = []
        for (x, y), p in xy:
            while len(lower) >= 2 and cross(lower[-2][0], lower[-1][0], (x, y)) <= 0:
                lower.pop()
            lower.append(((x, y), p))
        upper = []
        for (x, y), p in reversed(xy):
            while len(upper) >= 2 and cross(upper[-2][0], upper[-1][0], (x, y)) <= 0:
                upper.pop()
            upper.append(((x, y), p))
        outline = [p for _, p in (lower[:-1] + upper[:-1])]
        welt = C.tube(outline, 0.0028, sides=5, closed=True)
        C.box_uv(welt, 1.6)
        parts.append(welt)
        # lace-up front: crossing rungs over the instep/shin (front arc of the shell = bins around angle 0)
        bins = 24
        for zl in (0.115, 0.150, 0.185, 0.220, 0.255):
            rr = ring(zl, 0.0045)
            arc = [rr[k % bins] for k in range(-3, 4)]
            parts.append(C.tube(arc, 0.0034, sides=5))
        for zl in (0.1325, 0.1675, 0.2025, 0.2375):
            a, b = ring(zl - 0.0175, 0.0045), ring(zl + 0.0175, 0.0045)
            for sgn in (1, -1):
                parts.append(C.tube([a[(sgn * 2) % bins], ring(zl, 0.0052)[0], b[(-sgn * 2) % bins]], 0.0028, sides=4))
        for zs in (0.30, 0.415):
            rows = [ring(zs - 0.017, 0.006), ring(zs + 0.017, 0.006)]
            parts.append(C.loft(rows, closed=True, uv_scale=(1, 1)))
            out = max(ring(zs, 0.004), key=lambda p: p.x * side)
            bmesh.ops.create_cube(brass, size=1.0,
                                  matrix=Matrix.Translation(out + Vector((side * 0.006, 0, 0))) @
                                  Matrix.Diagonal((0.010, 0.026, 0.034, 1.0)))
    for p in parts:
        for f in p.faces:
            f.material_index = 0
    for f in brass.faces:
        f.material_index = 1
        f.smooth = False
    mb_parts = [mb] + parts + [brass]
    merged = C.merge(mb_parts)
    merged.to_mesh(ob.data)
    merged.free()
    ob.data.materials.append(M["brass"])
    C.transfer_weights(ob, rig)
    return ob
