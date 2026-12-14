"""Closed low-poly boot lasts with layered sole, heel, toe cap and skinned shaft."""

import math

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import kg_common as C

COUNT = 24
UPPER = (
    # z, front y, back y, half width at the ball, half width at the heel
    (0.012, -0.148, 0.141, 0.062, 0.046),
    (0.025, -0.155, 0.140, 0.063, 0.046),
    (0.046, -0.141, 0.138, 0.061, 0.046),
    (0.063, -0.106, 0.135, 0.054, 0.045),
    (0.083, -0.036, 0.132, 0.046, 0.044),
    (0.103, 0.005, 0.132, 0.041, 0.043),
    (0.126, 0.027, 0.132, 0.039, 0.043),
)


def _last_ring(side, profile):
    z, front, back, toe, heel = profile
    mid = (front + back) / 2
    depth = (back - front) / 2
    row = []
    for i in range(COUNT):
        a = 2 * math.pi * i / COUNT
        c, s = math.cos(a), math.sin(a)
        y = mid - depth * math.copysign(abs(c) ** 0.84, c)
        w = C.lerp(heel, toe, C.smoothstep(0.09, -0.06, y))
        x = side * (0.112 + 0.013 * C.smoothstep(0.08, -0.115, y)) + w * math.copysign(abs(s) ** 0.76, s)
        toe_spring = 0.009 * C.smoothstep(-0.079, -0.153, y)
        row.append(Vector((x, y, z + toe_spring)))
    return row


def _shaft_ring(rig, shell, side, z, extra=0):
    calf, ankle = rig.bone("calf_l" if side > 0 else "calf_r")
    center = ankle.lerp(calf, (z - ankle.z) / (calf.z - ankle.z))
    row = []
    for i in range(COUNT):
        a = 2 * math.pi * i / COUNT
        radial = Vector((math.sin(a), -math.cos(a), 0))
        origin = Vector((center.x, center.y, z)) + radial * 0.16
        p, _, _, _ = shell.ray_cast(origin, -radial, 0.167)
        if p is None:
            raise ValueError(f"Boot shaft misses calf at {z:.3f}, {a:.2f}")
        pinch = C.smoothstep(.29,.16,z)
        crease = pinch * (.0041 * math.sin(104*z + 2.4*math.sin(a) + .8*side)
                          + .0013 * math.sin(7*a + 73*z))
        trouser_ease = 0.008 * C.smoothstep(0.32, 0.44, z)
        row.append(p + radial * (0.010 + extra + crease + trouser_ease))
    return row


def _slot(part, index):
    for face in part.faces:
        face.material_index = index
    return part


def build(rig, M):
    parts = []
    for side in (-1, 1):
        leg = rig.bm.copy()
        bmesh.ops.delete(leg, geom=[v for v in leg.verts if v.co.x * side < 0], context="VERTS")
        shell = BVHTree.FromBMesh(leg)
        leg.free()
        last = [_last_ring(side, row) for row in UPPER]
        calf = [_shaft_ring(rig, shell, side, z) for z in (
            .146,.159,.176,.190,.206,.223,.249,.281,.326,.369,.410,.450,.493)]
        parts.append(C.loft(last + calf, closed=True, cap_first=True, uv_scale=(2.5, 2.5)))
        toecap = []
        for j, ring in enumerate(last[1:5]):
            row = []
            for k in range(-7,8):
                a = k * math.tau / COUNT
                p = ring[k % COUNT].copy()
                p.y -= .0031 * max(.18, math.cos(a))
                p.z += .0021 + .0016 * math.sin(j * math.pi/3)
                row.append(p)
            toecap.append(row)
        parts.append(_slot(C.loft(toecap, uv_scale=(1.1,.65)),3))
        boot_seam = C.tube(toecap[-1], .0013, sides=4)
        C.box_uv(boot_seam, 5)
        parts.append(_slot(boot_seam, 1))
        panel = []
        for row in calf[3:]:
            panel.append([p + Vector((.0011 * side,-.0032,0)) for p in row[-4:] + row[:5]])
        parts.append(_slot(C.loft(panel, uv_scale=(.75,1.6)),3))
        # Broad continuous toe and heel on the ground-facing sole.
        sole = [_last_ring(side, row) for row in (
            (-0.015, -0.148, 0.145, 0.063, 0.048),
            (-0.008, -0.157, 0.149, 0.068, 0.051),
            (0.014, -0.156, 0.148, 0.067, 0.050),
            (0.022, -0.150, 0.142, 0.063, 0.047))]
        parts.append(_slot(C.loft(sole, closed=True, cap_first=True, cap_last=True, uv_scale=(2, 0.5)), 1))
        heel = [_last_ring(side, row) for row in (
            (-0.032, 0.047, 0.143, 0.041, 0.044),
            (-0.027, 0.034, 0.148, 0.047, 0.048),
            (-0.010, 0.024, 0.148, 0.049, 0.050))]
        parts.append(_slot(C.loft(heel, closed=True, cap_first=True, cap_last=True, uv_scale=(1.6, 0.5)), 1))
        # Toe breast seam and shaft seam are deliberately separate edit-mode islands.
        toe = [p + Vector((0, -0.0015, 0.002)) for p in last[2][-6:] + last[2][:7]]
        spine = [row[COUNT // 2] + Vector((0, 0.001, 0)) for row in calf]
        for points, radius, closed, material in (
            (sole[-1], 0.0017, True, 0), (toe, 0.00145, False, 1),
            (spine, 0.00155, False, 1), (calf[-1], 0.0034, True, 1)
        ):
            trim = C.tube(points, radius, sides=5, closed=closed)
            C.box_uv(trim, 3.0)
            parts.append(_slot(trim, material))
        for height in (0.194, 0.453):
            band = [_shaft_ring(rig, shell, side, height + dz, 0.003) for dz in (-0.010, 0.010)]
            parts.append(_slot(C.loft(band, closed=True, uv_scale=(2.1, 0.3)), 1))
            outer = max(_shaft_ring(rig, shell, side, height, 0.006), key=lambda p: p.x * side - 0.4 * p.y)
            buckle = bmesh.new()
            for dz, dy, sx, sy, sz in (
                (-0.008, 0, 0.005, 0.026, 0.004), (0.008, 0, 0.005, 0.026, 0.004),
                (0, -0.010, 0.005, 0.004, 0.016), (0, 0.010, 0.005, 0.004, 0.016),
            ):
                bmesh.ops.create_cube(buckle, size=1.0,
                    matrix=Matrix.Translation(outer + Vector((0, dy, dz))) @ Matrix.Diagonal((sx, sy, sz, 1)))
            parts.append(_slot(buckle, 2))
    ob = C.make_object("K_Boots", C.merge(parts), M["boot"])
    ob.data.materials.append(M["sole"])
    ob.data.materials.append(M["brass"])
    ob.data.materials.append(M["boot_panel"])
    C.rig_object(ob, rig)

    def weight(co):
        side = "_l" if co.x > 0 else "_r"
        calf = C.smoothstep(0.075, 0.16, co.z)
        ball = C.smoothstep(-0.040, -0.098, co.y) * (1 - calf)
        fitted = {"calf" + side: calf, "ball" + side: ball, "foot" + side: 1 - calf - ball}
        top = C.smoothstep(0.32, 0.455, co.z)
        if top:
            fitted = {bone: w * (1 - top) for bone, w in fitted.items()}
            for bone, w in rig.surface_weights(co).items():
                fitted[bone] = fitted.get(bone, 0) + w * top
        return fitted

    C.formula_weights(ob, weight)
    return ob
