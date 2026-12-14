"""Render a Kagari .blend (old POC-01 or the new goal model) with one fixed neutral light rig and
fixed cameras, so before/after images are directly comparable.

blender -b --factory-startup -P scripts/kagari/kagari_goal_render.py -- --blend X.blend --out-dir DIR --prefix after \
    [--views reference,front,side,back,threeq,face,detail,iso,sword,roll] [--res 1024]
"""
import argparse
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

import kg_anim as A  # noqa: E402
import kg_reference_pose as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--blend", required=True)
ap.add_argument("--out-dir", required=True)
ap.add_argument("--prefix", required=True)
ap.add_argument("--views", default="front,side,back,threeq,face,detail,iso,sword,roll")
ap.add_argument("--res", type=int, default=1024)
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--engine", choices=("eevee", "cycles"), default="eevee")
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
if a.engine == "cycles":
    sc.render.engine = "CYCLES"
    sc.cycles.samples = a.samples
    sc.cycles.use_denoising = True
else:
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
    "reference": ("reference", lambda: aim(on_sphere(FULL_T, 4.3, 0, 0), FULL_T, ortho=2.08)),
    "hand": ("reference", lambda: aim(on_sphere(Vector((0.24, 0.0, 1.01)), 1.0, 24, 10),
                                   Vector((0.24, 0.0, 1.01)), lens=64)),
    "pouch": ("reference", lambda: aim(on_sphere(Vector((0, 0.02, 1.045)), 1.25, -37, 1),
                                   Vector((0, 0.02, 1.045)), lens=76)),
    "front": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 0, 0), FULL_T, ortho=2.08)),
    "side": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 90, 0), FULL_T, ortho=2.08)),
    "right": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, -90, 0), FULL_T, ortho=2.08)),
    "back": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 180, 0), FULL_T, ortho=2.08)),
    "rear_threeq": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 142, 8), FULL_T)),
    "boots": ("idle", lambda: aim(on_sphere(Vector((0, 0, 0.28)), 1.9, 23, 8),
                                   Vector((0, 0, 0.28)), lens=88)),
    "collar": ("idle", lambda: aim(on_sphere(Vector((0, 0, 1.46)), 1.35, 32, 8),
                                    Vector((0, 0, 1.46)), lens=82)),
    "threeq": ("idle", lambda: aim(on_sphere(FULL_T, 4.3, 38, 8), FULL_T)),
    "neutral": ("neutral", lambda: aim(on_sphere(FULL_T, 4.3, 24, 4), FULL_T)),
    "face": ("idle", lambda: aim(on_sphere(HEAD_T, 1.05, 24, 4), HEAD_T, lens=85)),
    "face_front": ("idle", lambda: aim(on_sphere(HEAD_T, 1.05, 0, 0), HEAD_T, lens=85)),
    "face_profile": ("idle", lambda: aim(on_sphere(HEAD_T, 1.05, 83, 0), HEAD_T, lens=85)),
    "detail": ("idle", lambda: aim(on_sphere(DET_T, 1.9, 32, 10), DET_T, lens=70)),
    "iso": ("idle", lambda: aim(on_sphere(Vector((0, 0.0, 0.9)), 12, 45, 38), Vector((0, 0.0, 0.9)), ortho=4.4)),
    "combat": ("Sword_Idle", lambda: aim(on_sphere(FULL_T, 4.3, 35, 8), FULL_T)),
    "sword": ("Sword_Attack", lambda: aim(on_sphere(FULL_T, 4.3, 35, 8), FULL_T)),
    "roll": ("Roll", lambda: aim(on_sphere(FULL_T, 4.3, 35, 8), FULL_T)),
}


def pose_for(kind):
    if kind == "reference":
        R.set_pose(arm, a.idle)
        return
    if kind in ("idle", "neutral"):
        s, _e = A.clip_range(arm, a.idle)
        A.pose(arm, a.idle, s)
        if kind == "neutral":
            # Freeze a presentation copy of the idle pose, then relax fingers.
            # The loaded file and all animation channels are left as authored.
            pose = {bone.name: bone.matrix_basis.copy() for bone in arm.pose.bones}
            A.pose(arm, None, s)
            for bone in arm.pose.bones:
                transform = pose[bone.name]
                if bone.name.startswith(("thumb_", "index_", "middle_", "ring_", "pinky_")):
                    loc, rot, scale = transform.decompose()
                    transform = Matrix.LocRotScale(loc, Quaternion().slerp(rot, 0.47), scale)
                bone.matrix_basis = transform
            bpy.context.view_layer.update()
        return
    s, e = A.clip_range(arm, kind)
    A.pose(arm, kind, int(s + (e - s) * (0.38 if kind == "Sword_Attack" else 0.45)))


done = []
for v in a.views.split(","):
    kind, setup = CAMS[v]
    pose_for(kind)
    setup()
    sc.render.film_transparent = v == "reference"
    if v == "reference":
        bpy.context.view_layer.update()
        landmarks = {}
        names = dict(chin="Head", waist="spine_01", hip="pelvis")
        for side in ("l", "r"):
            names.update({f"{k}_{side}": f"{b}_{side}" for k, b in (
                ("shoulder", "upperarm"), ("elbow", "lowerarm"), ("wrist", "hand"),
                ("thigh", "thigh"), ("knee", "calf"), ("ankle", "foot"), ("foot", "ball"))})
        for name, bone in names.items():
            point = arm.matrix_world @ arm.pose.bones[bone].head
            if name == "chin":
                point.z += 0.014
            ndc = world_to_camera_view(sc, cam, point)
            landmarks[name] = [ndc.x * a.res, (1 - ndc.y) * a.res]
        landmarks["stance_m"] = abs(arm.pose.bones["foot_l"].head.x - arm.pose.bones["foot_r"].head.x)
        with open(os.path.join(OUT, f"{a.prefix}_projected_landmarks.json"), "w", encoding="utf-8") as file:
            json.dump(landmarks, file, indent=2)
    path = os.path.join(OUT, f"{a.prefix}_{v}.png")
    t0 = time.perf_counter()
    sc.render.filepath = path
    res = bpy.ops.render.render(write_still=True)
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        raise RuntimeError(f"render produced no file: {path} ({res})")
    done.append((v, round(time.perf_counter() - t0, 2)))
print("RENDERED", done)
