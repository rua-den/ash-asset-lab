"""Fitted charcoal outfit (tunic + sleeves + trousers) cut from the real body surface, plus tunic
skirt panels. Generic `body_shell` is reused by the boots module."""
import math

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

import kg_common as C


def body_shell(rig, groups, offset, z=None, absx=None, extra=None, smooth=3, min_member=0.5, floor=0.12):
    """Shell of the body surface (offset along welded normals), cut to a bone-weight region.
    groups: set of bone names; z=(lo,hi); absx=max |x|; extra(co)->bool on face centres."""
    bm = rig.bm.copy()
    for l in list(bm.loops.layers.uv):
        bm.loops.layers.uv.remove(l)
    dl = bm.verts.layers.deform.active
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.normal_update()
    nrm = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts:
        o = offset(v.co) if callable(offset) else offset
        v.co += nrm[v] * o
    C.smooth_verts(bm, smooth, 0.5)
    planes = []
    if z:
        planes += [((0, 0, z[0]), (0, 0, 1), "inner"), ((0, 0, z[1]), (0, 0, 1), "outer")]
    if absx:
        planes += [((absx, 0, 0), (1, 0, 0), "outer"), ((-absx, 0, 0), (-1, 0, 0), "outer")]
    for co, no, side in planes:
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no,
                               clear_inner=(side == "inner"), clear_outer=(side == "outer"))
    gidx = {i for i, n in rig.gname.items() if n in groups}

    def memb(v):
        return sum(w for g, w in v[dl].items() if g in gidx)

    kill = []
    for f in bm.faces:
        m = [memb(v) for v in f.verts]
        if min(m) < floor or sum(m) / len(m) < min_member or (extra and not extra(f.calc_center_median())):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for f in bm.faces:
        f.smooth = True
    return bm


TORSO_ARMS_LEGS = {"spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "pelvis", "neck_01",
                   "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r",
                   "thigh_l", "thigh_r", "calf_l", "calf_r"}


def build_outfit(rig, M, ratio=0.42):
    def clearance(co):
        knee = C.smoothstep(.485,.535,co.z) * C.smoothstep(.69,.58,co.z)
        hip = C.smoothstep(.80,.91,co.z) * C.smoothstep(1.06,.94,co.z)
        front = C.smoothstep(.052,-.072,co.y)
        ripple = .0028 * knee * math.sin(111*co.z + 20*abs(co.x))
        ripple += .0025 * hip * math.sin(108*co.z - 25*abs(co.x))
        return .011 + ripple * front
    bm = body_shell(rig, TORSO_ARMS_LEGS, clearance, z=(0.36, 1.535), absx=0.625, smooth=2)
    ob = C.make_object("K_Outfit", bm, M["charcoal"])
    C.decimate(ob, ratio)
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    C.box_uv(b2, 3.3)
    b2.to_mesh(ob.data)
    b2.free()
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    return ob


def build_leg_panels(rig, M, outfit):
    panels = []
    for sign in (-1, 1):
        leg = bmesh.new()
        leg.from_mesh(outfit.data)
        bmesh.ops.delete(leg, geom=[v for v in leg.verts if sign * v.co.x < 0], context="VERTS")
        shell = BVHTree.FromBMesh(leg)
        leg.free()

        def point(height, angle, lift):
            forward = C.Vector((math.sin(angle), -math.cos(angle), 0))
            center = Vector((.1114*sign, .037, height))
            p, _, _, _ = shell.ray_cast(center + forward * .16, -forward, .17)
            if p is None:
                raise ValueError(f"Trouser construction misses the shell at z={height:.3f}")
            return p + forward * lift

        for angle, end in ((1.49 * sign, .897), (-1.19 * sign, .78)):
            seam = C.tube([point(C.lerp(.505,end,i/19),angle + .06 * math.sin(i*.31),.0017)
                           for i in range(20)], .00105, sides=4)
            C.box_uv(seam, 5.0)
            for f in seam.faces:
                f.material_index = 1
            panels.append(seam)
        grid = []
        for j in range(13):
            t = j/12
            width = .38 + .54 * math.sin(math.pi*t)**.8
            row = []
            for i in range(11):
                u = i/10
                angle = C.lerp(-width,width,u)
                z = C.lerp(.495,.649,t) + .015*(2*u-1)**2
                lift = .0028 + .0028 * math.sin(math.pi * t) * (1 + .56 * math.sin(20*t+6*u))
                row.append(point(z,angle,lift))
            grid.append(row)
        panels.append(C.loft(grid,uv_scale=(1,.85)))
        seam = C.tube(grid[1] + [row[-1] for row in grid[2:-1]], .00115,sides=4)
        C.box_uv(seam,4)
        for f in seam.faces:
            f.material_index = 1
        panels.append(seam)
    ob = C.make_object("K_TrouserDetail", C.merge(panels), M["bodice_side"])
    ob.data.materials.append(M["leather"])
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    return ob


def build_tailoring(rig, M, outfit):
    """Cut an overlapping front pattern from fitted shell samples."""
    bm = bmesh.new()
    bm.from_mesh(outfit.data)
    shell = BVHTree.FromBMesh(bm)
    bm.free()

    def surface(x, z, gap):
        point, _, _, _ = shell.ray_cast(Vector((x, -.50, z)), Vector((0, 1, 0)), .9)
        if point is None:
            raise ValueError(f"Garment pattern misses the fitted shell at {x:.3f}, {z:.3f}")
        return point + Vector((0, -gap, 0))

    parts = []

    def panel(grid, slot):
        mesh = C.loft(grid, uv_scale=(1, 1), flip=grid[0][-1].x < grid[0][0].x)
        for face in mesh.faces:
            face.material_index = slot
        parts.append(mesh)

    def seam(path, radius=.00125):
        mesh = C.tube(path, radius, sides=4)
        C.box_uv(mesh, 6.0)
        for face in mesh.faces:
            face.material_index = 3
        parts.append(mesh)

    center = []
    for j in range(15):
        t = j / 14
        z = C.lerp(1.105, 1.421, t)
        half = C.table(((0,.025),(.40,.024),(.65,.015),(1,.030)),t)[0]
        center.append([surface(C.lerp(-half,half,i/6), z, .006)
                       for i in range(7)])
    panel(center, 2)
    seam([surface(.002, C.lerp(1.115,1.421,i/19), .007) for i in range(20)], .00105)

    for sign in (-1, 1):
        chest, side, waist = [], [], []
        for j in range(12):
            t = j / 11
            for grid, low, high in ((chest, .38, 1), (side, 0, 1), (waist, 0, .40)):
                height = C.lerp(low, high, t)
                inner = C.table(((0,.021),(.39,.030),(.66,.019),(1,.026)), height)[0]
                division = C.table(((0,.081),(.39,.072),(.65,.089),(1,.091)), height)[0]
                outside = C.table(((0,.109),(.36,.101),(.65,.118),(1,.112)), height)[0]
                start, stop = (division - .003, outside) if grid is side else (inner, division + .002)
                row = []
                for k in range(8):
                    u = k / 7
                    x = sign * C.lerp(start, stop, u)
                    z = C.lerp(1.104, 1.417, height)
                    z += .031 * u * math.sin(math.pi * height) * (.55 if sign < 0 else 1)
                    ease = .0024 * (1 + math.sin(47 * height + 7 * u)) * (1 - height) ** 4
                    gap = (.0065 if grid is chest else .0048) + 4 * u * (1 - u) * ease
                    row.append(surface(x, z, gap))
                grid.append(row)
        panel(chest, 0)
        panel(side, 1)
        panel(waist, 2)
        seam(chest[0])
        seam([row[0] for row in chest])
        seam([row[0] for row in side])
        seam(waist[0], .0017)
    ob = C.make_object("K_Tailoring", C.merge(parts), M["bodice"])
    for key in ("bodice_side", "bodice_center", "leather"):
        ob.data.materials.append(M[key])
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    return ob


def panel_surface(rig, front_back, x, z):
    hit, _ = rig.ray((x, front_back * 0.5, z), (0, -front_back, 0))
    if hit is None:
        raise ValueError(f"tunic panel lacks a body reference at x={x:.4f}, z={z:.4f}")
    return hit


# Profiles are keyed by normalized height from belt to hem. Values are in meters:
# inner/outer widths, side flare, face clearance, weight sample height, cross-panel tilt.
FRONT_HEM = 0.78
FRONT_HEM_SLOPE = 0.067
FRONT_PANEL_LENGTH = 0.48
FRONT_PROFILE = (
    (0.0, 0.0107, 0.1115, 0.0, 0.015, -0.0257, 0.0146),
    (1 / 3, 0.0407, 0.1344, 0.0002, 0.0013, -0.001, 0.0019),
    (2 / 3, 0.043, 0.1595, 0.0252, 0.005, 0.0005, -0.0356),
    (1.0, 0.151, 0.1801, 0.0676, 0.0119, -0.0163, 0.0974),
)
BACK_PROFILE = (
    (0.0, 0.012, 0.105, 0.0, 0.019, 0.0, 0.0),
    (1 / 3, 0.021, 0.135, 0.004, 0.021, 0.0, 0.0),
    (2 / 3, 0.030, 0.147, 0.006, 0.025, 0.0, 0.0),
    (1.0, 0.044, 0.157, 0.009, 0.028, 0.0, 0.0),
)


def panel(rig, side, leg, rows=10, cols=6):
    """Build a curved flap and its body-derived skinning references."""
    front = side < 0
    profile = FRONT_PROFILE if front else BACK_PROFILE
    hem_height = FRONT_HEM if front else 0.962
    # Trim the existing front profile at the hip, keeping its weight samples
    # aligned with the same part of the body as the original long panels.
    length = FRONT_PANEL_LENGTH if front else 1.0
    grid, weights = [], []
    for j in range(rows):
        t = length * j / (rows - 1)
        z = C.lerp(1.115, hem_height, t)
        inner, outer, flare, clearance, weight_height, tilt = C.table(profile, t)
        row = []
        for i in range(cols):
            u = i / (cols - 1)
            x = leg * C.lerp(inner, outer, u)
            # Raise the outer front corner to clear the forearm stroke.
            height = z + FRONT_HEM_SLOPE * t ** 3 * (u - 0.35) if front else z
            point = panel_surface(rig, side, x, height)
            reference = panel_surface(rig, side, x, height + weight_height)
            bow = 4 * u * (1 - u) * t ** 2 if front else 0.0
            row.append(point + Vector((leg * (flare + 0.001 * bow),
                                       side * (clearance + tilt * (u - 0.5) - 0.0012 * bow), 0)))
            weights.append(rig.surface_weights(reference))
        grid.append(row)
    return grid, weights


def build_panels(rig, M):
    parts, points, weights = [], [], []
    for side in (-1, 1):
        for leg in (-1, 1):
            grid, flap_weights = panel(rig, side, leg)
            points.extend(point for row in grid for point in row)
            weights.extend(flap_weights)
            cloth = C.loft(grid, closed=False, uv_scale=(0.4, 1.3), flip=(side * leg < 0))
            hem = C.tube(grid[-1], 0.003, sides=5)
            inner = C.tube([row[0] for row in grid], 0.0028, sides=5)
            outer = C.tube([row[-1] for row in grid], 0.0028, sides=5)
            stitch = C.tube([p + Vector((0, side * 0.0015, 0)) for p in grid[-2]], 0.0014, sides=4)
            for trim in (hem, inner, outer, stitch):
                C.box_uv(trim, 3.3)
            for face in stitch.faces:
                face.material_index = 1
            parts.extend((cloth, hem, inner, outer, stitch))

    ob = C.make_object("K_TunicPanels", C.merge(parts), M["charcoal"])
    ob.data.materials.append(M["thread"])
    C.rig_object(ob, rig)

    # Each trim ring moves with its cloth anchor so the seam follows the flap.
    anchors = KDTree(len(points))
    for idx, point in enumerate(points):
        anchors.insert(point, idx)
    anchors.balance()
    C.formula_weights(ob, lambda point: weights[anchors.find(point)[1]])
    return ob
