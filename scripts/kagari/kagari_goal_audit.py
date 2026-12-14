"""Blender-side audit of the finished model (run headless):
 - weights: unweighted vertices and max influences per vertex, per costume object
 - clipping: nearest-normal penetration heuristic against _ProxyBody; 12 evenly spaced frames per UAL clip
 - material/texture references: after re-opening the .blend (images packed / present)
 - contact sheet: before/after PNGs composed with numpy (no extra dependencies)
Usage: blender -b --factory-startup -P kagari_goal_audit.py -- --blend X.blend --out-dir DIR [--before-dir DIR] [--before-prefix NAME] [--dense-clips CLIP,CLIP]"""
import json
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
opt = dict(zip(argv[::2], argv[1::2]))
OUT = os.path.abspath(opt["--out-dir"])
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(opt["--blend"]))
rep = {}

costume = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("K_")]
body = bpy.data.objects["_ProxyBody"]
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
dg = bpy.context.evaluated_depsgraph_get()

# ---- weights
w = {}
for o in costume + [bpy.data.objects.get("Eyebrows")]:
    if o is None:
        continue
    un = mx = 0
    for v in o.data.vertices:
        gs = [g.weight for g in v.groups if g.weight > 1e-4]
        un += len(gs) == 0
        mx = max(mx, len(gs))
    w[o.name] = {"verts": len(o.data.vertices), "unweighted": un, "max_influences": mx}
rep["weights"] = w

# ---- textures
rep["images"] = [{"name": i.name, "size": list(i.size), "packed": bool(i.packed_file), "has_data": i.has_data}
                 for i in bpy.data.images if i.type == "IMAGE" and i.name not in ("Render Result", "Viewer Node")]
rep["materials"] = len(bpy.data.materials)

# ---- clipping
body.hide_set(False)
body.hide_viewport = False
bpy.context.view_layer.update()
for t in arm.animation_data.nla_tracks:
    t.mute = True
ad = arm.animation_data
ad.action = None
tracks = {t.name: t for t in ad.nla_tracks}


def inside_fraction(ob, bvh, tol):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    n = bad = 0
    for v in me.vertices:
        p = mw @ v.co
        loc, nor, idx, dist = bvh.find_nearest(p)
        if loc is None:
            continue
        n += 1
        if (p - loc).dot(nor) < -tol and dist < 0.12:
            bad += 1
    ev.to_mesh_clear()
    return bad, n


clip = {}
sample_counts = {}
sample_frames = {}
worst_frames = {}
dense_names = set(filter(None, opt.get("--dense-clips", "").split(",")))
if dense_names - tracks.keys():
    raise ValueError(f"unknown dense clips: {sorted(dense_names - tracks.keys())}")
dense_tunic = {}
check = [o for o in costume if o.name != "K_Hair"]
hood = bpy.data.objects.get("K_Hood")
hair = bpy.data.objects.get("K_Hair")
cloth_contact = {}
for name, tr in tracks.items():
    tr.mute = False
    strip = tr.strips[0]
    f0, f1 = int(strip.frame_start), int(strip.frame_end)
    res = {}
    frames = sorted({round(f0 + (f1 - f0) * k / 11) for k in range(12)})
    sample_counts[name] = len(frames)
    sample_frames[name] = frames
    regular_frames = set(frames)
    if name in dense_names:
        dense_tunic[name] = {}
        frames = range(f0, f1 + 1)
    worst_frames[name] = {}
    contact = {"face_pairs": 0, "frame": f0}
    for f in frames:
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        be = body.evaluated_get(dg)
        me = be.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(be.matrix_world)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bvh = BVHTree.FromBMesh(bm)
        be.to_mesh_clear()
        for o in check:
            if f not in regular_frames and o.name != "K_TunicPanels":
                continue
            bad, n = inside_fraction(o, bvh, 0.003)
            if n == 0:
                raise RuntimeError(f"empty clipping sample: {name}/{o.name}/{f}")
            frac = bad / n
            if name in dense_names and o.name == "K_TunicPanels":
                dense_tunic[name][f] = frac * 100
            if f in regular_frames and (o.name not in res or frac > res[o.name]):
                res[o.name] = frac
                worst_frames[name][o.name] = f
        bm.free()
        if hood and hair and f in regular_frames:
            # Their rest and pose meshes share the armature's local coordinate system.
            overlap = BVHTree.FromObject(hood, dg).overlap(BVHTree.FromObject(hair, dg))
            if len(overlap) > contact["face_pairs"]:
                contact = {"face_pairs": len(overlap), "frame": f}
    tr.mute = True
    clip[name] = {k: v * 100 for k, v in res.items()}
    cloth_contact[name] = contact
rep["clipping_pct_verts_inside_body_max_over_12_samples"] = clip
rep["clipping_sample_counts"] = sample_counts
rep["clipping_sample_frames"] = sample_frames
rep["clipping_worst_frames"] = worst_frames
rep["dense_tunic_clipping_pct_by_frame"] = dense_tunic
rep["hood_hair_contact"] = cloth_contact
rep["clipping_tolerance_m"] = 0.003
rep["clipping_max_nearest_distance_m"] = 0.12
agg = {}
for c in clip.values():
    for k, v in c.items():
        agg[k] = max(agg.get(k, 0), v)
rep["clipping_worst_clip_pct"] = agg
rep["clipping_clips_over_2pct"] = sorted([f"{n}:{o}={v}" for n, c in clip.items() for o, v in c.items() if v > 2.0])

# ---- contact sheet (before row on top, after row below) via numpy
def load(path, size):
    img = bpy.data.images.load(path)
    if tuple(img.size) != (size, size):
        img.scale(size, size)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(size, size, 4)
    bpy.data.images.remove(img)
    return a

views = ["front", "threeq", "side", "back", "sword", "roll"]
cell = 512
rows = []
sources = ((os.path.abspath(opt["--before-dir"]) if opt.get("--before-dir") else None,
            opt.get("--before-prefix", "before")), (OUT, "kagari_goal_v1"))
for d, pre in sources if opt.get("--skip-sheet") != "true" else ():
    if not d:
        continue
    cells = []
    for v in views:
        cells.append(load(os.path.join(d, f"{pre}_{v}.png"), cell))
    rows.append(np.concatenate(cells, axis=1))
if rows:
    sheet = np.concatenate(rows[::-1], axis=0)  # Blender pixel rows run bottom-up: reverse so BEFORE ends up on top
    img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
    img.pixels = sheet.ravel().tolist()
    img.filepath_raw = os.path.join(OUT, "kagari_goal_v1_before_after.png")
    img.file_format = "PNG"
    img.save()
    rep["contact_sheet"] = img.filepath_raw
json.dump(rep, open(os.path.join(OUT, "kagari_goal_v1_audit.json"), "w"), indent=1)
print("AUDIT_DONE", json.dumps({k: rep[k] for k in ("clipping_worst_clip_pct", "clipping_clips_over_2pct")}))
