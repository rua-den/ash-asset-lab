"""Render a Kagari .blend (old POC-01 or the new goal model) with one fixed neutral light rig and
fixed cameras, so before/after images are directly comparable.

blender -b --factory-startup -P scripts/kagari/kagari_goal_render.py -- --blend X.blend --out-dir DIR --prefix after \
    [--views front,side,back,threeq,face,detail,iso,sword,roll] [--res 1024]
"""
import argparse
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import kg_anim as A  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--blend", required=True)
ap.add_argument("--out-dir", required=True)
ap.add_argument("--prefix", required=True)
ap.add_argument("--views", default="front,side,back,threeq,face,detail,iso,sword,roll")
ap.add_argument("--res", type=int, default=1024)
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--idle", default="Idle_Loop")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
OUT = os.path.abspath(a.out_dir)
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.animation_data)

# --- fixed neutral scene (remove whatever lights/cameras the source file had)
for o in list(bpy.data.objects):
    if o.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.name.startswith("_Proxy") or o.name == "Icosphere":
        o.hide_render = True
engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
sc.render.resolution_x = sc.render.resolution_y = a.res
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
if hasattr(sc.eevee, "taa_render_samples"):
    sc.eevee.taa_render_samples = a.samples
sc.world = sc.world or bpy.data.worlds.new("W")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.08, 0.08, 0.10, 1)
bg.inputs[1].default_value = 0.55


def light(kind, loc, energy, name, size=None):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    if size and kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.95)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


light("SUN", (-2, -3, 4), 1.7, "Key")
light("AREA", (3, -2.5, 1.5), 140, "Fill", 3)
light("SUN", (2, 3, 3), 1.3, "BackKey")
light("AREA", (-3, 2.5, 2), 220, "BackFill", 3)
cd = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam


def aim(loc, target, lens=70, ortho=None):
    cd.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()


def on_sphere(target, dist, az_deg, el_deg):
    az, el = math.radians(az_deg), math.radians(el_deg)
    return target + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist


FULL_T = Vector((0, 0.02, 0.92))
HEAD_T = Vector((0, 0.01, 1.60))
DET_T = Vector((0.04, 0.02, 1.18))
CAMS = {  # name -> (pose clip, frame offset, camera setup)
    "front": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 0, 2), FULL_T)),
    "side": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 90, 2), FULL_T)),
    "back": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 180, 2), FULL_T)),
    "threeq": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 38, 8), FULL_T)),
    "face": ("idle", lambda: aim(on_sphere(HEAD_T, 1.05, 24, 4), HEAD_T, lens=85)),
    "detail": ("idle", lambda: aim(on_sphere(DET_T, 1.9, 32, 10), DET_T, lens=70)),
    "iso": ("idle", lambda: aim(on_sphere(Vector((0, 0.0, 0.9)), 12, 45, 38), Vector((0, 0.0, 0.9)), ortho=4.4)),
    "sword": ("Sword_Attack", lambda: aim(on_sphere(FULL_T, 4.3, 35, 8), FULL_T)),
    "roll": ("Roll", lambda: aim(on_sphere(FULL_T, 4.3, 35, 8), FULL_T)),
}


def pose_for(kind):
    if kind == "idle":
        s, _e = A.clip_range(arm, a.idle)
        A.pose(arm, a.idle, s)
        return
    s, e = A.clip_range(arm, kind)
    A.pose(arm, kind, int(s + (e - s) * (0.38 if kind == "Sword_Attack" else 0.45)))


done = []
for v in a.views.split(","):
    kind, setup = CAMS[v]
    pose_for(kind)
    setup()
    path = os.path.join(OUT, f"{a.prefix}_{v}.png")
    t0 = time.perf_counter()
    sc.render.filepath = path
    res = bpy.ops.render.render(write_still=True)
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        raise RuntimeError(f"render produced no file: {path} ({res})")
    done.append((v, round(time.perf_counter() - t0, 2)))
print("RENDERED", done)
