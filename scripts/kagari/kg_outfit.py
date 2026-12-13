"""Fitted charcoal outfit (tunic + sleeves + trousers) cut from the real body surface, plus tunic
skirt panels. Generic `body_shell` is reused by the boots module."""
import bmesh
from mathutils import Vector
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
    bm = body_shell(rig, TORSO_ARMS_LEGS, 0.0105, z=(0.36, 1.535), absx=0.625)
    # Fine stitched side seams are a separate skinned mesh so the outfit shell
    # remains a valid, independently decimated mesh for export.
    seam_parts = []
    for x in (-0.17, 0.17):
        pts = []
        for i in range(7):
            z = 1.10 + 0.055 * i
            hit, n = rig.ray((x, -0.7, z), (0, 1, 0), 1.5)
            if hit is not None:
                pts.append(hit + n * 0.012)
        if len(pts) > 1:
            seam = C.tube(pts, 0.0013, sides=4)
            seam_parts.append(seam)
    # A restrained trouser outseam follows each thigh below the tunic hem.
    for x in (-0.20, 0.20):
        pts = []
        for i in range(6):
            z = 0.43 + 0.060 * i
            hit, n = rig.ray((x, -0.7, z), (0, 1, 0), 1.5)
            if hit is not None:
                pts.append(hit + n * 0.012)
        if len(pts) > 1:
            seam = C.tube(pts, 0.00115, sides=4)
            seam_parts.append(seam)
    ob = C.make_object("K_Outfit", bm, M["charcoal"])
    C.decimate(ob, ratio)
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    C.box_uv(b2, 3.3)
    b2.to_mesh(ob.data)
    b2.free()
    C.rig_object(ob, rig)
    C.transfer_weights(ob, rig)
    seam_ob = None
    if seam_parts:
        seam_ob = C.make_object("K_OutfitSeams", C.merge(seam_parts), M["thread"])
        C.rig_object(seam_ob, rig)
        C.transfer_weights(seam_ob, rig)
    return [ob, seam_ob] if seam_ob is not None else ob


def panel_surface(rig, front_back, x, z):
    hit, _ = rig.ray((x, front_back * 0.5, z), (0, -front_back, 0))
    if hit is None:
        raise ValueError(f"tunic panel lacks a body reference at x={x:.4f}, z={z:.4f}")
    return hit


# Profiles are keyed by normalized height from belt to hem. Values are in meters:
# inner/outer widths, side flare, face clearance, weight sample height, cross-panel tilt.
FRONT_HEM = 0.78
FRONT_HEM_SLOPE = 0.067
FRONT_HEM_FLARE = 0.001
FRONT_HEM_CURVE = -0.0012
FRONT_PROFILE = (
    (0.0, 0.0107, 0.1115, 0.0, 0.015, -0.0257, 0.0146),
    (1 / 3, 0.0407, 0.1344, 0.0002, 0.0013, -0.001, 0.0019),
    (2 / 3, 0.043, 0.1595, 0.0252, 0.005, 0.0005, -0.0356),
    (1.0, 0.151, 0.1801, 0.0676, 0.0119, -0.0163, 0.0974),
)
BACK_PROFILE = (
    (0.0, 0.012, 0.105, 0.0, 0.036, 0.0, 0.0),
    (1 / 3, 0.060, 0.138, 0.012, 0.043, 0.0, 0.0),
    (2 / 3, 0.108, 0.171, 0.033, 0.050, 0.0, 0.0),
    (1.0, 0.108, 0.171, 0.035, 0.057, 0.0, 0.0),
)


def panel(rig, side, leg, rows=10, cols=6):
    """Build a curved flap and its body-derived skinning references."""
    front = side < 0
    profile = FRONT_PROFILE if front else BACK_PROFILE
    hem_height = FRONT_HEM if front else 0.79
    grid, weights = [], []
    for j in range(rows):
        t = j / (rows - 1)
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
            row.append(point + Vector((leg * (flare + FRONT_HEM_FLARE * bow),
                                       side * (clearance + tilt * (u - 0.5) + FRONT_HEM_CURVE * bow), 0)))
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
