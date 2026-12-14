"""Shared helpers for the Kagari goal-model build (bpy only, headless safe).

Conventions: Blender Z-up, the character faces -Y, armature at identity (rest pose = T-pose).
Every costume piece is rigged by (a) weights transferred from the real Quaternius Female body
(nearest surface, barycentric) or (b) an explicit formula, then limited to 4 influences.
"""
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc


# ------------------------------------------------------------------ small maths
def hex_lin(h):
    """'#RRGGBB' (sRGB) -> linear RGBA for Principled inputs."""
    h = h.lstrip("#")
    s = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in s) + (1.0,)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(a, b, x):
    t = clamp((x - a) / (b - a)) if b != a else 0.0
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def table(tab, z):
    """Piecewise-linear lookup. tab = [(z, v0, v1, ...)] ascending in z. Returns tuple of values."""
    if z <= tab[0][0]:
        return tab[0][1:]
    for a, b in zip(tab, tab[1:]):
        if z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return tuple(lerp(x, y, t) for x, y in zip(a[1:], b[1:]))
    return tab[-1][1:]


# ------------------------------------------------------------------ rig / body access
class Rig:
    """Holds the armature, the (original) body mesh and a rest-pose BVH used for weight transfer
    and surface conformance."""

    def __init__(self, arm, body):
        self.arm = arm
        self.body = body
        self.gname = {vg.index: vg.name for vg in body.vertex_groups}
        self.bm = bmesh.new()
        self.bm.from_mesh(body.data)
        self.bm.transform(body.matrix_world)
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        self.bm.faces.ensure_lookup_table()
        self.dl = self.bm.verts.layers.deform.active
        self.bvh = BVHTree.FromBMesh(self.bm)

    def bone(self, name):
        b = self.arm.data.bones[name]
        return b.head_local.copy(), b.tail_local.copy()

    def surface_weights(self, co):
        """{bone: weight} interpolated at the nearest body surface point to `co`."""
        loc, _n, idx, _d = self.bvh.find_nearest(co)
        face = self.bm.faces[idx]
        verts = list(face.verts)
        bary = poly_3d_calc([v.co for v in verts], loc)
        out = {}
        for v, bw in zip(verts, bary):
            for g, w in v[self.dl].items():
                out[self.gname[g]] = out.get(self.gname[g], 0.0) + w * bw
        return out

    def ray(self, origin, direction, dist=1.0):
        """First body hit along a ray -> (location, normal) or (None, None)."""
        loc, n, _i, _d = self.bvh.ray_cast(origin, direction, dist)
        return (loc, n) if loc is not None else (None, None)

    def ring_profile(self, z, center_y=None, bins=48, band=0.012, max_x=0.30):
        """Outline of the torso/legs at height z: list of (az, r) polar samples around (0, cy).
        az=0 points to the character's front (-Y), +az towards +X."""
        pts = [v.co for v in self.bm.verts if abs(v.co.z - z) < band and abs(v.co.x) < max_x]
        if not pts:
            raise RuntimeError(f"no body verts at z={z}")
        ys = [p.y for p in pts]
        cy = center_y if center_y is not None else (min(ys) + max(ys)) / 2
        rad = [0.0] * bins
        for p in pts:
            a = math.atan2(p.x, -(p.y - cy)) % (2 * math.pi)
            r = math.hypot(p.x, p.y - cy)
            k = int(a / (2 * math.pi) * bins) % bins
            rad[k] = max(rad[k], r)
        # fill empty bins from neighbours, smooth
        for _ in range(bins):
            for k in range(bins):
                if rad[k] == 0:
                    n = [rad[(k - 1) % bins], rad[(k + 1) % bins]]
                    n = [x for x in n if x > 0]
                    if n:
                        rad[k] = sum(n) / len(n)
        sm = [(rad[k - 1] + 2 * rad[k] + rad[(k + 1) % bins]) / 4 for k in range(bins)]
        return cy, [((k + 0.5) / bins * 2 * math.pi, sm[k]) for k in range(bins)]


# ------------------------------------------------------------------ weights
def limit_normalize(d, max_inf=4, floor=0.01):
    items = sorted(((k, v) for k, v in d.items() if v > floor), key=lambda kv: -kv[1])[:max_inf]
    s = sum(v for _, v in items)
    return {k: v / s for k, v in items} if s > 0 else {}


def write_weights(ob, per_vertex):
    """per_vertex: list of {bone: weight} aligned with ob.data.vertices."""
    ob.vertex_groups.clear()
    groups = {}
    for i, d in enumerate(per_vertex):
        for name, w in limit_normalize(d).items():
            if name not in groups:
                groups[name] = ob.vertex_groups.new(name=name)
            groups[name].add([i], w, "REPLACE")


def transfer_weights(ob, rig, remap=None):
    per = []
    for v in ob.data.vertices:
        d = rig.surface_weights(ob.matrix_world @ v.co)
        per.append(remap(d, v.co) if remap else d)
    write_weights(ob, per)


def formula_weights(ob, fn):
    write_weights(ob, [fn(ob.matrix_world @ v.co) for v in ob.data.vertices])


def blend_chain(z, chain):
    """chain = [(z, bone), ...] descending/ascending anchors -> two-bone linear blend at height z."""
    chain = sorted(chain)
    if z <= chain[0][0]:
        return {chain[0][1]: 1.0}
    for (za, ba), (zb, bb) in zip(chain, chain[1:]):
        if z <= zb:
            t = (z - za) / (zb - za)
            return {ba: 1 - t, bb: t}
    return {chain[-1][1]: 1.0}


# ------------------------------------------------------------------ mesh builders
def loft(rows, closed=False, uv_scale=(1.0, 1.0), cap_last=False, cap_first=False, flip=False):
    """rows: list (v direction) of lists (u direction) of Vectors -> bmesh with UV layer."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    n = len(rows[0])
    verts = [[bm.verts.new(p) for p in r] for r in rows]
    m = len(rows)
    ncols = n if closed else n - 1
    for j in range(m - 1):
        for i in range(ncols):
            i2 = (i + 1) % n
            quad = [verts[j][i], verts[j][i2], verts[j + 1][i2], verts[j + 1][i]]
            if flip:
                quad.reverse()
            try:
                f = bm.faces.new(quad)
            except ValueError:
                continue
            f.smooth = True
            us = (i / ncols, (i + 1) / ncols, (i + 1) / ncols, i / ncols)
            vs = (j / (m - 1),) * 2 + ((j + 1) / (m - 1),) * 2
            ordr = list(zip(us, vs))
            if flip:
                ordr.reverse()
            for loop, (u, v) in zip(f.loops, ordr):
                loop[uvl].uv = (u * uv_scale[0], v * uv_scale[1])
    for cap, row in ((cap_first, verts[0]), (cap_last, verts[-1])):
        if cap and closed:
            try:
                bm.faces.new(row[::-1] if cap_first and row is verts[0] else row)
            except ValueError:
                pass
    bm.normal_update()
    return bm


def tube(points, radius, sides=5, closed=False, cap=True):
    """Round-section tube along a polyline (parallel-transport frames)."""
    bm = bmesh.new()
    n = len(points)
    if n < 2:
        return bm
    tang = []
    for i in range(n):
        a = points[(i - 1) % n] if closed else points[max(i - 1, 0)]
        b = points[(i + 1) % n] if closed else points[min(i + 1, n - 1)]
        t = (b - a)
        tang.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    up = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tang[0].cross(up).normalized()
    rings = []
    for i in range(n):
        nrm = (nrm - tang[i] * nrm.dot(tang[i]))
        nrm = nrm.normalized() if nrm.length > 1e-9 else tang[i].orthogonal().normalized()
        bin_ = tang[i].cross(nrm).normalized()
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            ring.append(bm.verts.new(points[i] + (nrm * math.cos(a) + bin_ * math.sin(a)) * radius))
        rings.append(ring)
    segs = n if closed else n - 1
    for i in range(segs):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            k2 = (k + 1) % sides
            try:
                f = bm.faces.new([r0[k], r0[k2], r1[k2], r1[k]])
                f.smooth = True
            except ValueError:
                pass
    if cap and not closed:
        for ring in (rings[0][::-1], rings[-1]):
            try:
                bm.faces.new(ring)
            except ValueError:
                pass
    bm.normal_update()
    return bm


def merge(bms):
    """Join several bmeshes into the first one (UV layers aligned by name)."""
    base = bms[0]
    for other in bms[1:]:
        me = bpy.data.meshes.new("_m")
        other.to_mesh(me)
        base_me = bpy.data.meshes.new("_b")
        base.to_mesh(base_me)
        base.free()
        base = bmesh.new()
        base.from_mesh(base_me)
        base.from_mesh(me)
        bpy.data.meshes.remove(me)
        bpy.data.meshes.remove(base_me)
        other.free()
    return base


def box_uv(bm, scale=2.5):
    """Box projection: per face, project along the dominant normal axis (cloth tiling)."""
    uvl = bm.loops.layers.uv.verify()
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            c = lp.vert.co
            u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]
            lp[uvl].uv = (u * scale, v * scale)


def smooth_verts(bm, iters=2, factor=0.5, keep=None):
    for _ in range(iters):
        newpos = {}
        for v in bm.verts:
            if keep and keep(v):
                continue
            nb = [e.other_vert(v).co for e in v.link_edges]
            if nb:
                newpos[v] = v.co.lerp(sum(nb, Vector()) / len(nb), factor)
        for v, c in newpos.items():
            v.co = c


# ------------------------------------------------------------------ objects
def make_object(name, bm, material=None, collection=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    if material is not None:
        me.materials.append(material)
    return ob


def decimate(ob, ratio):
    md = ob.modifiers.new("Dec", "DECIMATE")
    md.ratio = ratio
    md.use_collapse_triangulate = True
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        if ob.modifiers[0] != md:
            bpy.ops.object.modifier_move_to_index(modifier=md.name, index=0)
        bpy.ops.object.modifier_apply(modifier=md.name)


def thin_shell(ob, thickness):
    """Bake a thin lining and finished rim with the material in slot one."""
    md = ob.modifiers.new("Lining", "SOLIDIFY")
    md.thickness = thickness
    md.offset = -1
    md.material_offset = 1
    md.material_offset_rim = 1
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier=md.name)


def rig_object(ob, rig):
    ob.parent = rig.arm
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = rig.arm
    return ob


def tri_count(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    ev.to_mesh_clear()
    return n
