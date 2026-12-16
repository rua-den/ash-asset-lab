"""Strict long-cloak audit: evaluated mesh, actual contacts and a non-cloak lock.
Blender 5.x. Uses no simulations, network or model edits; only writes JSON.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
from math import floor, hypot, isfinite, sqrt
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "kagari"), str(HERE.parent)]
import kg_anim as anim
import labcommon as lab

R2_CLOAK = "K_Cape"
ALLOWED = {"pelvis", "spine_01", "spine_02", "spine_03"}
RAPID = {"Sprint_Loop", "Jog_Fwd_Loop"}
CONTACT_PARTS = ["K_Boots", "K_Outfit", "K_Gloves", "K_Wraps",
    "K_Collar", "K_Mantle", "K_MantleLap", "K_Pouch", "K_TunicPanels", "Superhero_Female"]


def val(v):
    if isinstance(v, (str, bool, int, float)) or v is None:
        return v
    return [val(x) for x in v]


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, allow_nan=False,
        separators=(",", ":")).encode()).hexdigest()


def tree_shader(mat):
    if not mat.node_tree:
        return {"diffuse_color": val(mat.diffuse_color)}
    rows = {}
    for n in mat.node_tree.nodes:
        row = {"type": n.bl_idname}
        for attr in ("operation", "blend_type", "clamp", "distribution", "interpolation",
                     "extension", "projection", "projection_blend", "uv_map", "space",
                     "layer_name", "data_type", "clamp_factor", "clamp_result"):
            if hasattr(n, attr):
                row[attr] = val(getattr(n, attr))
        inputs = {}
        for i, slot in enumerate(n.inputs):
            if hasattr(slot, "default_value") and slot.bl_idname != "NodeSocketVirtual":
                try:
                    inputs[str(i)] = val(slot.default_value)
                except (TypeError, ValueError):
                    pass
        row["inputs"] = inputs
        if getattr(n, "image", None):
            im = n.image
            row["image"] = [im.name, list(im.size), im.colorspace_settings.name,
                hashlib.sha256(bytes(im.packed_file.data)).hexdigest() if im.packed_file else None]
        rows[n.name] = row
    links = sorted((l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier)
                   for l in mat.node_tree.links)
    return [rows, links, val(mat.diffuse_color), mat.use_backface_culling]


def fcurves(act):
    curves = []
    for f in lab.action_fcurves(act):
        kp = [(val(k.co), val(k.handle_left), val(k.handle_right), k.interpolation)
              for k in f.keyframe_points]
        curves.append((f.data_path, f.array_index, f.extrapolation, kp))
    return sorted(curves)


def locked(arm):
    """Fingerprint baseline content except K_Cape; excludes render setup."""
    body = {}
    materials = {}
    for ob in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        if ob.type != "MESH" or ob.name == R2_CLOAK:
            continue
        me = ob.data
        names = {g.index: g.name for g in ob.vertex_groups}
        geom = {
          "parent": ob.parent.name if ob.parent else None,
          "matrix_local": val(ob.matrix_local),
          "coords": [val(v.co) for v in me.vertices],
          "faces": [(val(f.vertices), f.material_index, f.use_smooth) for f in me.polygons],
          "edge_flags": [(val(e.vertices), e.use_edge_sharp) for e in me.edges],
          "corner_normals": [val(n.vector) for n in me.corner_normals],
          "uv_layers": {layer.name: [val(uv.vector) for uv in layer.uv] for layer in me.uv_layers},
          "materials": [m.name if m else None for m in me.materials],
          "weights": [sorted((names[g.group], g.weight) for g in v.groups) for v in me.vertices],
          "groups": [g.name for g in ob.vertex_groups],
          "colors": {a.name:(a.domain,a.data_type,[val(x.color) for x in a.data])
                        for a in me.color_attributes if a.domain in ("CORNER","POINT")},
          "modifiers": [(m.name,m.type,m.show_viewport,m.show_render,
                         m.object.name if getattr(m,"object",None) else None)
                        for m in ob.modifiers],
        }
        body[ob.name] = digest(geom)
        for m in me.materials:
            if m and m.name not in materials:
                materials[m.name] = digest(tree_shader(m))
    bones = {
       b.name: [b.parent.name if b.parent else None, val(b.matrix_local), val(b.head_local),
                val(b.tail_local), b.use_deform] for b in arm.data.bones
    }
    timeline = {}
    for t in arm.animation_data.nla_tracks:
        arr = []
        for s in t.strips:
            arr.append([s.name, s.frame_start, s.frame_end, s.action_frame_start,
                        s.action_frame_end, s.scale, s.repeat, s.blend_type, s.extrapolation,
                        s.influence, digest(fcurves(s.action))])
        timeline[t.name] = arr
    return {"meshes": body, "materials": materials, "bones": digest(bones),
            "timeline": digest(timeline),
            "bone_count": len(bones), "clip_count": len(timeline),
            "fps": bpy.context.scene.render.fps,
            "fps_base": bpy.context.scene.render.fps_base,
            "unit_scale": bpy.context.scene.unit_settings.scale_length}


@dataclass
class Surface:
    coords: list
    tri: list
    tree: BVHTree


def surface(ob, dg):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    coords = [ev.matrix_world @ v.co for v in me.vertices]
    tri = [tuple(f.vertices) for f in me.loop_triangles]
    ev.to_mesh_clear()
    return Surface(coords, tri, BVHTree.FromPolygons(coords, tri, all_triangles=True))


def duplicates(co, tol=1e-6):
    kd=KDTree(len(co))
    for i,v in enumerate(co):
        kd.insert(v,i)
    kd.balance()
    return sum(k>i for i,v in enumerate(co) for _,k,_ in kd.find_range(v,tol))


def quantiles(x):
    ordered = sorted(x)
    return {k: round(ordered[round(t*(len(x)-1))], 8)
            for k,t in (("min",0),("p05",.05),("median",.5),("p95",.95),("max",1))}


def topology(cape):
    me = cape.data
    me.calc_loop_triangles()
    counts = Counter()
    face_corners = []
    for f in me.polygons:
        v = tuple(f.vertices)
        face_corners.append(f.normal.y)
        for a,b in zip(v,v[1:]+v[:1]):
            counts[tuple(sorted((a,b)))] += 1
    names = {x.index:x.name for x in cape.vertex_groups}
    groups = defaultdict(int)
    sums = []
    influence = []
    for v in me.vertices:
        g = [item for item in v.groups if item.weight>1e-8]
        rows = [x.weight for x in g]
        influence.append(len(rows))
        sums.append(abs(sum(rows)-1.0))
        for row in g:
            groups[names[row.group]] += 1
    aspect = []
    zero = 0
    for face in me.loop_triangles:
        a,b,c = [me.vertices[i].co for i in face.vertices]
        size = max((a-b).length_squared,(b-c).length_squared,(c-a).length_squared)
        zero += face.area<1e-10
        aspect.append(size/max(2*face.area,1e-18))
    normals=[c.vector for c in me.corner_normals]
    return {
      "vertices": len(me.vertices), "polygons": len(me.polygons),
      "triangles": len(me.loop_triangles), "face_type": dict(Counter(len(f.vertices) for f in me.polygons)),
      "boundary_edges_intentional": sum(n==1 for n in counts.values()),
      "faces_per_edge": dict(Counter(counts.values())),
      "duplicate_vertex_pairs_1um": duplicates([v.co for v in me.vertices]),
      "degenerate_triangles": zero,
      "triangle_longest_to_min_altitude": quantiles(aspect),
      "face_normal_back_axis_dot": quantiles(face_corners),
      "corner_normals_non_finite": sum(any(not isfinite(z) for z in n) for n in normals),
      "corner_normals_zero": sum(n.length<1e-7 for n in normals),
      "asset_materials": [m.name for m in me.materials],
      "double_sided": not any(m.use_backface_culling for m in me.materials),
      "influences": dict(Counter(influence)), "max_weight_sum_error": max(sums),
      "used_bone_weights": dict(groups), "out_of_chain_bones": sorted(set(groups)-ALLOWED),
      "modifier_stack": [(m.name,m.type,m.show_viewport,m.show_render) for m in cape.modifiers],
      "shape_targets": [s.name for s in me.shape_keys.key_blocks] if me.shape_keys else [],
      "collision": [m.name for o in bpy.context.scene.objects for m in o.modifiers
                    if m.type in ("COLLISION", "CLOTH")],
      "triangle_total": sum(len(o.data.loop_triangles) for o in bpy.context.scene.objects
                           if o.type=="MESH" and not o.hide_render and
                           (o.data.calc_loop_triangles() or True)),
    }


def geometry(cape, rest):
    verts = rest.coords
    n = len(verts)
    # Locked R2 uses a (43 by 31) quad lattice; candidate may explicitly
    # identify a different last row via the original UVs bottom.
    uv = cape.data.uv_layers.active.uv
    by_vert = defaultdict(list)
    for l in cape.data.loops:
        by_vert[l.vertex_index].append(uv[l.index].vector.y)
    lo = {i: min(v) for i,v in by_vert.items()}
    vmin, vmax = min(lo.values()), max(lo.values())
    last = sorted((i for i,v in lo.items() if v > vmax-1e-5),key=lambda i:verts[i].x)
    first = [i for i,v in lo.items() if v < vmin+1e-5]
    mid = [i for i,v in lo.items() if abs(v-(vmax+vmin)/2)<.018]
    assert len(last)==len(first)>=5 and mid
    # Spine-like fabric centerline along the same span coordinate, not the
    # varying lowest vertex; used to detect length changes during poses.
    rows = defaultdict(list)
    for i,u in lo.items():
        rows[round(u,6)].append(i)
    spine = [sorted(r,key=lambda i:verts[i].x)[len(r)//2] for _,r in sorted(rows.items())]
    wide = max(verts[i].x for i in last)-min(verts[i].x for i in last)
    st=[(i,direction) for i in last for direction in [verts[i].x]]
    samples = sorted(st, key=lambda p:p[1])
    return {"spine": spine, "top": first, "hem": last, "mid":mid,
            "edges": [samples[0][0],samples[-1][0]], "rest_hem_width": wide}


def line_length(points, indices):
    return sum((points[b]-points[a]).length for a,b in zip(indices,indices[1:]))


def horizontal_width(coords, ids, lat):
    values=[coords[i].dot(lat) for i in ids]
    return max(values)-min(values)


def nearest(coords, tree):
    # Distance from sampled vertices to evaluated triangles; intersections
    # separately set the true witness clearance to zero.
    return min(tree.find_nearest(v)[3] for v in coords)


def projected_heel_gap(heel,hem):
    # True orthographic side projection: (Y,Z). No perspective or camera
    # angle in this ruler. The geometry contact test remains independent.
    least=float('inf')
    for h in heel:
        for a,b in zip(hem,hem[1:]):
            dy,z=b.y-a.y,b.z-a.z
            denom=dy*dy+z*z
            f=0. if denom<1e-12 else max(0.,min(1.,((h.y-a.y)*dy+(h.z-a.z)*z)/denom))
            least=min(least,hypot(h.y-a.y-f*dy,h.z-a.z-f*z))
    return least

def self_hits(s):
    trip=[set(r) for r in s.tri]
    return sum(i<j and trip[i].isdisjoint(trip[j]) for i,j in s.tree.overlap(s.tree))


def audit():
    bp = bpy.data.objects
    cape = bp[R2_CLOAK]
    arm = cape.parent
    scene = bpy.context.scene
    result = {"blender": bpy.app.version_string,
              "blend_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
              "lock": locked(arm), "topology": topology(cape)}
    cloth_tracks = {t.name:t for t in cape.data.shape_keys.animation_data.nla_tracks}
    arm_tracks = {t.name:t for t in arm.animation_data.nla_tracks}
    proxy = bp["_ProxyBody"]
    proxy.hide_set(False)
    proxy.hide_viewport=False
    data = {}
    def switch(name):
        for bank in (cloth_tracks,arm_tracks):
            for track in bank.values():track.is_solo=False
            for k,track in bank.items():track.mute=k!=(name or 'Idle_Loop')
            if name is not None:bank[name].is_solo=True
        arm.data.pose_position='REST' if name is None else 'POSE'
        cape.data.shape_keys.animation_data.use_nla=name is not None
        arm.update_tag(refresh={'OBJECT','DATA','TIME'})
        cape.data.shape_keys.update_tag()
        for k in list(cape.data.shape_keys.key_blocks)[1:]:
            k.value=0.
        scene.frame_set(1)
    switch(None)
    dg = bpy.context.evaluated_depsgraph_get()
    rest = surface(cape,dg)
    measures = geometry(cape,rest)
    bootrest = surface(bp["K_Boots"],dg)
    ref = scene.unit_settings.scale_length
    lr = {}
    for sign,label in ((1,"L"),(-1,"R")):
        foot=[(i,p) for i,p in enumerate(bootrest.coords) if p.x*sign>.015 and p.z<.11]
        back=max(p.y for _,p in foot)
        toe=min(p.y for _,p in foot)
        # Foot heel patch is the last 15% of the boot's foot length, lower
        # 11 cm of the rest boot. Same vertex indices in every sampled pose.
        ids=[i for i,p in foot if p.y>=back-(back-toe)*.15]
        lr[label]={"heel_vertices": ids, "foot_length": back-toe}
    cuff = max(p.z for p in bootrest.coords)
    boot_min = min(p.z for p in bootrest.coords)
    cape_y = [p.y for p in rest.coords]
    topz = max(rest.coords[i].z for i in measures["top"])
    bottomz = min(rest.coords[i].z for i in measures["hem"])
    restlen = line_length(rest.coords,measures["spine"])
    result["standing_basis"] = {"hem_lowest_model_z": bottomz, "boot_cuff_model_z": cuff,
      "boot_base_model_z": boot_min, "hem_fraction_boot_height_below_cuff": (cuff-bottomz)/(cuff-boot_min),
      "side_hem_model_z": [rest.coords[i].z for i in measures["edges"]],
      "attached_to_lowest_vertical_m": (topz-bottomz)*ref,
      "cloth_centerline_m": restlen*ref, "rest_hem_width_m":measures['rest_hem_width']*ref,
      "cape_frontmost_y_m": min(cape_y)*ref, "cape_backmost_y_m": max(cape_y)*ref,
      "rest_nonadjacent_triangle_pairs": self_hits(rest)}
    result["heels"]={name:{"vertex_count":len(v["heel_vertices"]),"foot_length_m":v["foot_length"]*ref}
                     for name,v in lr.items()}
    frames_count = 0
    def frame_diagnostic(t):
        ip=floor(t)
        scene.frame_set(ip,subframe=t-ip)
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        s=surface(cape,dg)
        b=surface(proxy,dg)
        bad=0;max_inside=0.
        for p in s.coords:
            a,n,_,d=b.tree.find_nearest(p)
            distance=(p-a).dot(n)
            if distance<-.003 and d<.12:
                bad+=1;max_inside=max(max_inside,-distance)
        surfaces={n:surface(bp[n],dg) for n in CONTACT_PARTS if bp.get(n)}
        tris=s.tree.overlap(surfaces["K_Boots"].tree)
        counts={n:len(s.tree.overlap(ob.tree)) if n!="K_Boots" else len(tris) for n,ob in surfaces.items()}
        heels={}
        # Foot gaps are nearest-point sample bounds, not camera pixel distance.
        for label, p in lr.items():
            coords=surfaces['K_Boots'].coords
            pts=[coords[i] for i in p['heel_vertices']]
            heel_set=set(p['heel_vertices'])
            contact=sum(not heel_set.isdisjoint(surfaces['K_Boots'].tri[j]) for _,j in tris)
            # Pelvis-local heel elevation is used to find the actual high
            # drive pose even when the model moves in world space.
            mat=arm.pose.bones["pelvis"].matrix.inverted()
            heels[label]={"world_up_heel_above_pelvis":max(q.z for q in pts)-arm.pose.bones["pelvis"].head.z,
                "nearest_vertex_to_cape_m":nearest(pts,s.tree)*ref,
                "overlap_pairs":contact,
                "side_projected_hem_gap_m":projected_heel_gap(pts,[s.coords[j] for j in measures["hem"]])*ref}
        lateral=(arm.pose.bones["thigh_l"].matrix.translation-arm.pose.bones["thigh_r"].matrix.translation).normalized()
        width=horizontal_width(s.coords,measures["hem"],lateral)
        hem_z=[s.coords[i].z for i in measures["hem"]]
        pose_weights=[key.value for key in list(cape.data.shape_keys.key_blocks)[1:]]
        hem_out=arm.pose.bones["pelvis"].matrix.inverted()
        return {"frame":t,"contacts":counts,"self_pairs":self_hits(s),
            "proxy_inside_vertices_over_3mm":bad,"max_inside_m":max_inside*ref,
            "heel":heels,"hem_width_over_rest":width/measures["rest_hem_width"],
            "hem_z_m":[min(hem_z)*ref,max(hem_z)*ref],
            "arc_ratio":line_length(s.coords,measures["spine"])/restlen,
            "hem_pose_local_m":[val(hem_out@s.coords[i]) for i in measures["edges"]],
            "morph_weights":pose_weights}
    result["rest"]=frame_diagnostic(1.)
    for name, track in sorted(arm_tracks.items()):
        if name not in {"Jog_Fwd_Loop", "Sprint_Loop"} and "--quick" in sys.argv: continue
        switch(name)
        strip=track.strips[0]
        start=float(strip.frame_start)
        end=float(strip.frame_end)
        step=.5 if name in RAPID else 1.
        samples=[start+i*step for i in range(floor((end-start+1e-5)/step)+1)]
        if samples[-1]<end-1e-5:samples.append(end)
        rows=[frame_diagnostic(t) for t in samples]
        if name in RAPID and (len({tuple(r["morph_weights"]) for r in rows})<3 or len({r["heel"]["L"]["world_up_heel_above_pelvis"] for r in rows})<3):
            raise RuntimeError("Time not advancing in Blender: " + name)
        frames_count+=len(rows)
        data[name]=rows
        print("CLOAK_AUDIT",name,len(rows),sum(bool(r['contacts']['K_Boots']) for r in rows),flush=True)
    result["poses"] = data
    result["scored_frame_samples"] = frames_count
    return result


if __name__ == "__main__":
    destination=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    destination.write_text(json.dumps(audit(), indent=None, allow_nan=False)+"\n")
    print("CLOAK_AUDIT_OK",destination.name)

