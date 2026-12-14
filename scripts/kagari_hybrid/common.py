"""Shared source import, evidence lighting and cameras."""
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "input/female warrior 3d model/tripo_convert_e7fe64b5-5787-435e-96db-c3b51b0bf863.fbx"
FEMALE = ROOT / "input/poc01/female/Superhero_Female_FullBody.gltf"
UAL = ROOT / "input/poc01/ual/UAL1_Standard.glb"
OUT = ROOT / "output/kagari_hybrid_v1"
VIEWS = {
    "front": (0, 2, 0.89, 1.94),
    "threequarter": (38, 8, 0.89, 1.94),
    "side": (90, 2, 0.89, 1.94),
    "back": (180, 2, 0.89, 1.94),
    "face": (12, 2, 1.585, 0.32),
    "hood": (39, 8, 1.57, 0.51),
    "isometric": (42, 38, 0.85, 4.4),
    "attack": (36, 10, 0.84, 2.45),
    "roll": (36, 10, 0.55, 2.45),
}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def import_source():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(SOURCE))
    meshes = [obj for obj in set(bpy.data.objects) - before if obj.type == "MESH"]
    if len(meshes) != 1:
        raise RuntimeError(f"Expected the audited single Tripo mesh, got {len(meshes)}")
    return meshes[0]


def studio():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.world = bpy.data.worlds.new("Slate studio")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs[0].default_value = (0.052, 0.061, 0.078, 1)
    background.inputs[1].default_value = 0.55
    kit = bpy.data.collections.new("Evidence studio")
    scene.collection.children.link(kit)
    for name, location, power, size, color in [
        ("Key", (-2.4, -3, 3.1), 480, 2.4, (1.0, 0.89, 0.78)),
        ("Fill", (2.4, -2.1, 2.0), 310, 2.8, (0.76, 0.85, 1.0)),
        ("Rim", (0.8, 1.9, 2.9), 650, 2.1, (0.93, 0.83, 1.0)),
    ]:
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.size, data.color = power, size, color
        light = bpy.data.objects.new(name, data)
        kit.objects.link(light)
        light.location = location
        light.rotation_euler = (Vector((0, 0, 1.12)) - light.location).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("Evidence camera", bpy.data.cameras.new("Evidence lens"))
    kit.objects.link(cam)
    scene.camera = cam
    return cam


def set_camera(cam, name):
    azimuth, elevation, z, width = VIEWS[name]
    azimuth, elevation = math.radians(azimuth), math.radians(elevation)
    target = Vector((0, 0, z))
    direction = Vector((math.sin(azimuth) * math.cos(elevation),
                        -math.cos(azimuth) * math.cos(elevation), math.sin(elevation)))
    cam.location = target + 5 * direction
    cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width


def render(cam, name, path, resolution=640):
    scene = bpy.context.scene
    set_camera(cam, name)
    scene.render.resolution_x = scene.render.resolution_y = resolution
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    if not path.is_file() or path.stat().st_size < 1000:
        raise RuntimeError(f"Missing render: {path}")

def set_morph_track(clip):
    """Keep garment corrective tracks in step with the reviewed skeleton clip."""
    for mesh in bpy.data.meshes:
        keys = mesh.shape_keys
        if keys is None or keys.animation_data is None:
            continue
        for track in keys.animation_data.nla_tracks:
            track.mute = track.name != clip
        for key in keys.key_blocks[1:]:
            key.value = 0


def unmute_morph_tracks():
    for mesh in bpy.data.meshes:
        keys = mesh.shape_keys
        if keys and keys.animation_data:
            for track in keys.animation_data.nla_tracks:
                track.mute = False
