"""ASH Asset Lab - reusable Blender pipeline (bpy only, no MCP, no network).

Run headless:
    blender -b --factory-startup -P scripts/blender_pipeline.py -- \
        --input input/Skeleton_Rogue.glb --out-dir output/kagari_test --name kagari_test

Steps: import -> stats -> save .blend -> EEVEE preview PNG -> export GLB -> metrics JSON.
Each step is timed; failures are recorded in metrics.json (never silently swallowed).
"""
import argparse
import json
import math
import os
import sys
import time
import traceback

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, help=".glb/.gltf/.obj/.fbx/.blend source")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--resolution", type=int, default=1024)
    p.add_argument("--samples", type=int, default=32, help="EEVEE TAA samples")
    p.add_argument("--no-animations", action="store_true", help="export GLB without animation clips")
    return p.parse_args(argv)


def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_asset(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    else:
        raise ValueError(f"unsupported input extension: {ext}")


def helper_objects():
    """Objects the importer adds only as bone display shapes (e.g. 'Icosphere').
    They are not part of the asset: exclude from stats/framing and hide them."""
    return {pb.custom_shape for o in bpy.data.objects if o.type == "ARMATURE" and o.pose
            for pb in o.pose.bones if pb.custom_shape}


def asset_meshes():
    skip = helper_objects()
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o not in skip]


def scene_stats():
    """Triangle count is computed on evaluated meshes (modifiers applied)."""
    dg = bpy.context.evaluated_depsgraph_get()
    tris = verts = 0
    meshes = 0
    for ob in asset_meshes():
        meshes += 1
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        verts += len(me.vertices)
        ev.to_mesh_clear()
    armatures = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    textures = []
    for img in bpy.data.images:
        if img.type == "IMAGE" and img.size[0] > 0:
            textures.append({"name": img.name, "width": img.size[0], "height": img.size[1]})
    return {
        "mesh_objects": meshes,
        "triangles": tris,
        "vertices": verts,
        "armatures": len(armatures),
        "bones": sum(len(a.data.bones) for a in armatures),
        "materials": len(bpy.data.materials),
        "actions": len(bpy.data.actions),
        "textures": textures,
    }


def world_bounds():
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for ob in asset_meshes():
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            mins = Vector((min(mins[i], w[i]) for i in range(3)))
            maxs = Vector((max(maxs[i], w[i]) for i in range(3)))
    return mins, maxs


def setup_preview(resolution, samples):
    sc = bpy.context.scene
    for h in helper_objects():
        h.hide_render = True
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = resolution
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = samples

    mins, maxs = world_bounds()
    center = (mins + maxs) / 2
    size = (maxs - mins)
    radius = max(size.x, size.y, size.z)

    # neutral dark-grey world, so it reads as a "turntable" preview
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.12, 0.12, 0.14, 1)
    bg.inputs[1].default_value = 0.6

    # 3-point lighting
    def add_light(kind, loc, energy, name):
        data = bpy.data.lights.new(name, kind)
        data.energy = energy
        ob = bpy.data.objects.new(name, data)
        sc.collection.objects.link(ob)
        ob.location = loc
        return ob

    add_light("SUN", center + Vector((radius, -radius * 2, radius * 2)), 3.0, "Key")
    add_light("AREA", center + Vector((-radius * 2, -radius, radius)), 200 * radius, "Fill")
    add_light("AREA", center + Vector((0, radius * 2, radius)), 150 * radius, "Rim")

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    dist = radius * 1.9
    cam.location = center + Vector((dist * 0.55, -dist, dist * 0.25))
    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_preview(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    res = bpy.ops.render.render(write_still=True)
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        raise RuntimeError(f"render produced no file: {path} (operator returned {res})")


def export_glb(path, with_animations):
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_animations=with_animations,
        export_apply=False,
        export_image_format="AUTO",
        use_selection=False,
    )


def main():
    a = parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    inp = os.path.abspath(a.input)
    paths = {
        "blend": os.path.join(a.out_dir, f"{a.name}.blend"),
        "glb": os.path.join(a.out_dir, f"{a.name}.glb"),
        "preview": os.path.join(a.out_dir, f"{a.name}_preview.png"),
        "metrics": os.path.join(a.out_dir, f"{a.name}_metrics.json"),
    }
    metrics = {
        "blender_version": bpy.app.version_string,
        "input": inp,
        "input_bytes": os.path.getsize(inp) if os.path.exists(inp) else None,
        "steps": {},
        "errors": [],
        "outputs": paths,
    }

    def step(name, fn):
        t0 = time.perf_counter()
        try:
            r = fn()
            metrics["steps"][name] = {"seconds": round(time.perf_counter() - t0, 3), "ok": True}
            return r
        except Exception as e:  # noqa: BLE001 - recorded, then re-evaluated below
            metrics["steps"][name] = {"seconds": round(time.perf_counter() - t0, 3), "ok": False}
            metrics["errors"].append({"step": name, "error": repr(e), "trace": traceback.format_exc()})
            return None

    t_total = time.perf_counter()
    step("clean", clean_scene)
    step("import", lambda: import_asset(inp))
    metrics["stats"] = step("stats", scene_stats)
    step("save_blend", lambda: bpy.ops.wm.save_as_mainfile(filepath=paths["blend"]))
    step("setup_preview", lambda: setup_preview(a.resolution, a.samples))
    step("render_preview", lambda: render_preview(paths["preview"]))
    step("export_glb", lambda: export_glb(paths["glb"], not a.no_animations))
    metrics["total_seconds"] = round(time.perf_counter() - t_total, 3)
    for k in ("blend", "glb", "preview"):
        metrics[f"{k}_bytes"] = os.path.getsize(paths[k]) if os.path.exists(paths[k]) else None

    with open(paths["metrics"], "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print("PIPELINE_RESULT", "OK" if not metrics["errors"] else "FAILED", paths["metrics"])
    if metrics["errors"]:
        sys.exit(1)


main()
