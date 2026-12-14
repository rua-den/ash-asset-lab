"""Render matched head studies or the complete rig from real Blender scenes."""

import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kg_face_v3 as Face
from kg_face_materials_v3 import diagnostics
from kg_head_import import HeadSource


ANGLES = {"front": 0, "left": -90, "right": 90, "threeq": 37, "rear_threeq": 139}


def material(name, rgb, roughness=.5):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    return mat


def clay(head, eyes):
    head.data.materials.clear()
    head.data.materials.append(material("Neutral matte clay", (.40, .385, .36), .65))
    if eyes:
        eyes.data.materials.clear()
        eyes.data.materials.append(material("Slate clay sclera", (.43, .43, .42), .32))
        eyes.data.materials.append(material("Slate clay iris", (.108, .111, .116), .32))
        eyes.data.materials.append(material("Slate clay pupil", (.025, .025, .025), .30))
        if eyes.name == "K_Eyes":
            uv = eyes.data.uv_layers.active.uv
            for poly in eyes.data.polygons:
                r = sum((uv[i].vector - Vector((.5, .5))).length for i in poly.loop_indices) / len(poly.loop_indices)
                poly.material_index = 2 if r < .065 else int(r < .14)


def load_subject(args, key):
    if key == "REJECTED":
        bpy.ops.wm.open_mainfile(filepath=args.baseline, use_scripts=False)
        body = bpy.data.objects["Superhero_Female"]
        eyes = bpy.data.objects.get("Eyes")
        for ob in bpy.context.scene.objects:
            if ob.type == "ARMATURE":
                ob.data.pose_position = "REST"
            elif args.style == "clay" and ob not in (body, eyes):
                ob.hide_render = True
        if args.style == "clay":
            clay(body, eyes)
        return
    if key == "IMPORT":
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=args.import_head)
        meshes = [ob for ob in bpy.context.scene.objects if ob.type == "MESH"]
        orient = Matrix.Rotation(math.radians(args.import_yaw), 4, "Z")
        points = [orient @ ob.matrix_world @ vertex.co for ob in meshes for vertex in ob.data.vertices]
        top = max(p.z for p in points)
        scale = 1.75 / (top - min(p.z for p in points))
        face_pts = [p for p in points if p.z > top - .19 / scale]
        center_y = (min(p.y for p in face_pts) + max(p.y for p in face_pts)) / 2
        for ob in meshes:
            matrix = orient @ ob.matrix_world
            for vertex in ob.data.vertices:
                x, y, z = matrix @ vertex.co
                vertex.co = (x * scale, (y - center_y) * scale + .023, (z - top) * scale + 1.773)
            ob.parent = None
            ob.matrix_world.identity()
            clay(ob, None)
        return
    if args.blends and key not in {"BASE", "RAW"}:
        path = str(Path(args.blends) / f"kagari_v3_{key.lower()}.blend")
        bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        for ob in bpy.context.scene.objects:
            if ob.type == "ARMATURE":
                ob.data.pose_position = "REST"
            allowed = {"K_Face", "K_Eyes"} if args.style in {"clay", "albedo", "normal", "pbr"} else {"K_Face", "K_Eyes", "K_Hair", "K_Brows"}
            if args.style in {"clay", "albedo", "normal", "pbr", "hair"} and ob.type == "MESH" and ob.name not in allowed:
                ob.hide_render = True
        if args.style == "clay":
            clay(bpy.data.objects["K_Face"], bpy.data.objects["K_Eyes"])
        elif args.style in {"albedo", "normal"}:
            diagnostics(bpy.data.materials["K_FaceV3"], args.style)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source = HeadSource()
    if key == "RAW":
        def raw_project(point):
            return Face.project(point, raw=True)
        body = source.make_head("K_Face", source.vertices, raw_project)
        eyes = Face.eye_globes([raw_project(eye) for eye in source.eyes(source.vertices)])
    else:
        body, eyes = Face.build(source, key)
    clay(body, eyes)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.out) / f"clay_{key.lower()}.blend"))


def setup(scene, angle, resolution, samples, full=False):
    camera = bpy.data.objects.new("Matched orthographic camera", bpy.data.cameras.new("Review camera"))
    scene.collection.objects.link(camera)
    target = Vector((0, .025, .9 if full else 1.641))
    rad = math.radians(angle)
    camera.location = target + Vector((math.sin(rad), -math.cos(rad), .022 if not full else .02)) * 2
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1.93 if full else .299
    scene.camera = camera
    for name, relative, energy, size in (
        ("Soft key", (-1.4, -2.3, 2.0), 236, 2.6),
        ("Broad fill", (1.6, -1.2, .55), 104, 2.2),
        ("Neutral rim", (.3, 1.6, 1.4), 157, 2.2),
    ):
        light = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
        scene.collection.objects.link(light)
        light.location = target + Vector(relative)
        light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
        light.data.energy = energy
        light.data.shape = "DISK"
        light.data.size = size
    world = bpy.data.worlds.new("Neutral gray environment")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (.21, .215, .23, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = .42
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.render.film_transparent = False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--baseline")
    parser.add_argument("--import-head", help="Optional glTF source for import-option comparison")
    parser.add_argument("--import-yaw", type=float, default=0, help="Align the imported source to face -Y")
    parser.add_argument("--blends")
    parser.add_argument("--keys", default="RAW,BASE,REJECTED,A,B,C")
    parser.add_argument("--views", default="front,left,right,threeq,rear_threeq")
    parser.add_argument("--style", choices=("clay", "skin", "full", "hair", "albedo", "normal", "pbr"), default="clay")
    parser.add_argument("--res", type=int, default=512)
    parser.add_argument("--samples", type=int, default=16)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for key in args.keys.split(","):
        load_subject(args, key)
        scene = bpy.context.scene
        for view in args.views.split(","):
            before = set(scene.objects)
            setup(scene, ANGLES[view], args.res, args.samples, args.style == "full")
            scene.render.filepath = str(out / f"{args.style}_{key.lower()}_{view}.png")
            bpy.ops.render.render(write_still=True)
            for ob in set(scene.objects) - before:
                bpy.data.objects.remove(ob, do_unlink=True)


if __name__ == "__main__":
    main()
