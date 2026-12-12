"""Shared bpy helpers for POC scripts (import with sys.path insert of this folder)."""
import hashlib

import bpy


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_gltf(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def helper_objects():
    return {pb.custom_shape for o in bpy.data.objects if o.type == "ARMATURE" and o.pose
            for pb in o.pose.bones if pb.custom_shape}


def skeleton_fingerprint(arm_obj, nd=5):
    """Hash of bone names, parents and rest head/tail/roll (armature space).
    Equal fingerprints before/after == skeleton unchanged."""
    rows = []
    for b in sorted(arm_obj.data.bones, key=lambda b: b.name):
        rows.append((b.name, b.parent.name if b.parent else "",
                     tuple(round(v, nd) for v in b.head_local),
                     tuple(round(v, nd) for v in b.tail_local),
                     round(b.matrix_local.to_euler()[2], nd)))
    return {"bones": len(rows), "sha256": hashlib.sha256(repr(rows).encode()).hexdigest()}


def weight_audit(ob):
    """Per-mesh skinning audit using vertex groups."""
    me = ob.data
    names = {vg.index: vg.name for vg in ob.vertex_groups}
    nv = len(me.vertices)
    unweighted = 0
    max_inf = 0
    over4 = 0
    sum_dev = 0
    worst = 0.0
    used = set()
    for v in me.vertices:
        ws = [(g.group, g.weight) for g in v.groups if g.weight > 1e-6]
        if not ws:
            unweighted += 1
            continue
        max_inf = max(max_inf, len(ws))
        over4 += len(ws) > 4
        s = sum(w for _, w in ws)
        d = abs(s - 1.0)
        worst = max(worst, d)
        sum_dev += d > 0.01
        used.update(names[g] for g, _ in ws if g in names)
    return {"object": ob.name, "vertices": nv, "vertex_groups": len(ob.vertex_groups),
            "groups_used": len(used), "unweighted_vertices": unweighted,
            "max_influences": max_inf, "verts_over_4_influences": over4,
            "verts_weight_sum_off_by_>0.01": sum_dev, "worst_weight_sum_error": round(worst, 4),
            "armature_modifier": [m.object.name for m in ob.modifiers if m.type == "ARMATURE" and m.object]}


def mesh_stats(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    r = {"triangles": len(me.loop_triangles), "vertices": len(me.vertices),
         "uv_layers": len(me.uv_layers), "materials": [s.material.name if s.material else None
                                                        for s in ob.material_slots]}
    ev.to_mesh_clear()
    return r


def material_audit():
    out = []
    for m in bpy.data.materials:
        imgs = []
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    img = n.image
                    imgs.append({"image": img.name if img else None,
                                 "size": list(img.size) if img else None,
                                 "has_pixels": bool(img and img.size[0] > 0),
                                 "packed_or_file": img.filepath if img else None})
        out.append({"material": m.name, "users": m.users, "images": imgs})
    return out


def world_bbox(objs):
    from mathutils import Vector
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(min(a, b) for a, b in zip(mn, w))
            mx = Vector(max(a, b) for a, b in zip(mx, w))
    return mn, mx


def action_fcurves(act):
    """All F-curves of an action. Blender 5.x layered actions have no Action.fcurves."""
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out.extend(cb.fcurves)
    return out
