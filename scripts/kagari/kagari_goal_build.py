"""KAGARI GOAL V1 - build the improved character headlessly.

blender -b --factory-startup -P scripts/kagari/kagari_goal_build.py -- \
    --female input/poc01/female/Superhero_Female_FullBody.gltf --ual input/poc01/ual/UAL1_Standard.glb \
    --palette docs/kagari_palette_v1.json --out-dir output/kagari_goal_v1 --name kagari_goal_v1

Pipeline: import real Quaternius Female -> fingerprint skeleton -> materials/textures -> costume
modules (hair, hood, mantle, cape, outfit, panels, wraps, boots, belt) -> remove concealed body
geometry -> attach UAL clips -> checkpoints (.blend) -> GLB export -> metrics JSON.
"""
import argparse
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))  # scripts/ (labcommon)

import bmesh  # noqa: E402
import bpy  # noqa: E402

import kg_anim as A  # noqa: E402
import kg_belt  # noqa: E402
import kg_boots  # noqa: E402
import kg_cape  # noqa: E402
import kg_common as C  # noqa: E402
import kg_face  # noqa: E402
import kg_hair  # noqa: E402
import kg_gloves  # noqa: E402
import kg_hood  # noqa: E402
import kg_mantle  # noqa: E402
import kg_materials as KM  # noqa: E402
import kg_outfit  # noqa: E402
import kg_shape  # noqa: E402
import kg_straps  # noqa: E402
import kg_wraps  # noqa: E402
import labcommon as L  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--female", required=True)
p.add_argument("--ual", required=True)
p.add_argument("--palette", default="docs/kagari_palette_refinement.json")
p.add_argument("--out-dir", required=True)
p.add_argument("--name", default="kagari_goal_v1")
p.add_argument("--only", default="", help="comma list of pieces to build (debug), default all")
p.add_argument("--no-export", action="store_true")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
OUT = os.path.abspath(a.out_dir)
os.makedirs(os.path.join(OUT, "checkpoints"), exist_ok=True)
paths = {k: os.path.join(OUT, f"{a.name}{v}") for k, v in {"blend": ".blend", "glb": ".glb",
                                                           "metrics": "_build_metrics.json"}.items()}
metrics = {"blender": bpy.app.version_string, "steps": {}, "errors": [], "pieces": {}}

# Keep face, fingers, pouch and clasps intact. Reduce redundant rings in broad garments.
RUNTIME_RATIOS = {
    "K_Cape": .64, "K_Mantle": .70, "K_MantleLap": .80, "K_Hood": .79,
    "K_Wraps": .71, "K_Belt": .74, "K_Boots": .77, "K_TrouserDetail": .83,
    "K_Tailoring": .88,
}


def step(name, fn):
    t0 = time.perf_counter()
    try:
        r = fn()
        metrics["steps"][name] = {"seconds": round(time.perf_counter() - t0, 3), "ok": True}
        return r
    except Exception as e:  # noqa: BLE001 - recorded, never swallowed
        metrics["steps"][name] = {"seconds": round(time.perf_counter() - t0, 3), "ok": False}
        metrics["errors"].append({"step": name, "error": repr(e), "trace": traceback.format_exc()[-1800:]})
        return None


def remove_concealed_body(body):
    """Delete body faces fully hidden under garments (torso, legs, feet, upper/forearms). Keeps head,
    neck, hands and wrists, and everything above the neck base."""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    def covered(vertex):
        x = abs(vertex.co.x)
        shirt_line = 1.462 + 0.028 * C.smoothstep(0.085, 0.13, x)
        return x < 0.600 and vertex.co.z < shirt_line

    kill = [f for f in bm.faces if all(covered(v) for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    n = len(kill)
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()
    return n


def main():
    L.reset()
    objs = L.import_gltf(a.female)
    arm = next(o for o in objs if o.type == "ARMATURE")
    body = next(o for o in objs if o.name == "Superhero_Female")
    metrics["skeleton_before"] = L.skeleton_fingerprint(arm)
    metrics["base_triangles"] = C.tri_count(body)

    palette = KM.load_palette(a.palette)
    texture_dir = os.path.join(OUT, "textures")
    M = KM.build_materials(palette, texture_dir)
    KM.retune_skin_and_brows()
    rig = C.Rig(arm, body)

    # hidden clipping proxy: untouched copy of the original body (never exported)
    proxy = body.copy()
    proxy.data = body.data.copy()
    proxy.name = "_ProxyBody"
    bpy.context.scene.collection.objects.link(proxy)

    brows = bpy.data.objects["Eyebrows"]
    metrics["eye_depth"] = step("refine_face", lambda: kg_face.refine(
        body, bpy.data.objects["Eyes"], brows, texture_dir))
    step("decimate_brows", lambda: C.decimate(brows, 0.4))
    want = set(filter(None, a.only.split(",")))
    if {"tailoring", "leg_panels"} & want:
        want.add("outfit")
    made = {}
    builders = [("hair", lambda: kg_hair.build(rig, M["hair"])),
                ("hood", lambda: kg_hood.build(rig, M)),
                ("mantle", lambda: kg_mantle.build(rig, M)),
                ("cape", lambda: kg_cape.build(rig, M)),
                ("outfit", lambda: kg_outfit.build_outfit(rig, M)),
                ("tailoring", lambda: kg_outfit.build_tailoring(rig, M, made["outfit"])),
                ("leg_panels", lambda: kg_outfit.build_leg_panels(rig, M, made["outfit"])),
                ("panels", lambda: kg_outfit.build_panels(rig, M)),
                ("wraps", lambda: kg_wraps.build(rig, M)),
                ("boots", lambda: kg_boots.build(rig, M)),
                ("belt", lambda: kg_belt.build(rig, M)),
                ("straps", lambda: kg_straps.build(rig, M, made.get("outfit"))),
                ("gloves", lambda: kg_gloves.build(rig, M))]
    for name, fn in builders:
        if want and name not in want:
            continue
        made[name] = step(name, fn)
    fitted = [body, proxy, brows, bpy.data.objects["Eyes"]]
    fitted.extend(ob for ob in bpy.context.scene.objects if ob.name.startswith("K_"))
    step("fit_silhouette", lambda: kg_shape.refine(fitted))
    step("checkpoint_pieces", lambda: bpy.ops.wm.save_as_mainfile(
        filepath=os.path.join(OUT, "checkpoints", f"{a.name}_01_pieces.blend"), copy=True))
    if not a.no_export:
        for name, ratio in RUNTIME_RATIOS.items():
            ob = bpy.data.objects.get(name)
            if ob is not None:
                def reduce(ob=ob, ratio=ratio):
                    before = C.tri_count(ob)
                    C.decimate(ob, ratio)
                    names = {group.index: group.name for group in ob.vertex_groups}
                    weights = [{names[g.group]: g.weight for g in v.groups} for v in ob.data.vertices]
                    C.write_weights(ob, weights)
                    return {"before": before, "after": C.tri_count(ob)}
                metrics.setdefault("optimization", {})[name] = step(f"optimize_{name}", reduce)
    for name, ob in made.items():
        if ob is None:
            continue
        obs = ob if isinstance(ob, list) else [ob]
        metrics["pieces"][name] = {"triangles": sum(C.tri_count(o) for o in obs), "objects": [o.name for o in obs]}
    metrics["concealed_faces_removed"] = step("remove_concealed_body", lambda: remove_concealed_body(body))
    metrics["skeleton_after"] = L.skeleton_fingerprint(arm)
    metrics["skeleton_unchanged_in_blender"] = metrics["skeleton_after"] == metrics["skeleton_before"]
    metrics["clips"] = step("attach_ual", lambda: A.attach_ual_actions(arm, a.ual))

    proxy.parent = arm
    proxy.hide_set(True)
    proxy.hide_render = True
    step("pack_textures", bpy.ops.file.pack_all)
    step("save_blend", lambda: bpy.ops.wm.save_as_mainfile(filepath=paths["blend"]))

    if not a.no_export:
        def export():
            A.unmute_all(arm)
            bpy.ops.export_scene.gltf(filepath=paths["glb"], export_format="GLB", export_apply=False,
                                      export_skins=True, export_animations=True,
                                      export_animation_mode="NLA_TRACKS", export_image_format="AUTO",
                                      use_visible=True, use_selection=False)
        step("export_glb", export)
    for k in ("blend", "glb"):
        metrics[f"{k}_bytes"] = os.path.getsize(paths[k]) if os.path.exists(paths[k]) else None
    total = sum(v["triangles"] for v in metrics["pieces"].values())
    metrics["triangles_costume"] = total
    metrics["triangles_body_remaining"] = C.tri_count(body)
    metrics["triangles_eyes_brows"] = sum(C.tri_count(bpy.data.objects[n]) for n in ("Eyes", "Eyebrows"))


t0 = time.perf_counter()
main()
metrics["total_seconds"] = round(time.perf_counter() - t0, 2)
json.dump(metrics, open(paths["metrics"], "w", encoding="utf-8"), indent=2)
print("KAGARI_BUILD", "OK" if not metrics["errors"] else f"ERRORS={len(metrics['errors'])}")
sys.exit(1 if metrics["errors"] else 0)
