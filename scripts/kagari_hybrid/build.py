"""Create real geometry trials and an editable, exportable Kagari hybrid."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "kagari")]

import bmesh
import bpy
from mathutils import Matrix

import kg_anim as A
import kg_common as K
import kg_materials as KM
import labcommon as L
from bind import (atlas_vertex_colors, laplacian_weights, normalize_donor_weights,
                  region_weights, skin, smooth, source_bones)
from common import FEMALE, OUT, UAL, import_source, render, set_camera, set_morph_track, studio, unmute_morph_tracks, write_json
from face import build_hair, build_neck_wrap, head_objects, remove_faces, repair_existing
from outfit import add_roll_fold, cape_weights, clip_face_aperture, split_cape


def outfit_material():
    directory = OUT / "textures"

    def image(name, color_space="Non-Color"):
        result = bpy.data.images.load(str(directory / f"{name}.png"))
        result.colorspace_settings.name = color_space
        return result

    mat = KM.make_material("Kagari woven cloth leather brass atlas", rough=0.8,
                           color_img=image("base_color", "sRGB"), normal_img=image("normal"),
                           normal_strength=0.68)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    for slot in ("Roughness", "Metallic"):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = image(slot.lower())
        nt.links.new(node.outputs["Color"], bsdf.inputs[slot])
    return mat


def stage_source(mat):
    obj = import_source()
    obj.name = "Kagari Tripo tailored outfit hood and boots"
    source_color = next(n.image for n in obj.active_material.node_tree.nodes
                        if n.type == "TEX_IMAGE" and "tripo_image" in n.image.filepath)
    matrix = Matrix.Scale(1.73 / obj.dimensions.z, 4) @ obj.matrix_world
    obj.data.transform(matrix)
    obj.matrix_world = Matrix.Identity(4)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj, source_color


def remove_tiny_fragments(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    unseen = set(bm.verts)
    specks = []
    while unseen:
        component = [unseen.pop()]
        for vertex in component:
            for edge in vertex.link_edges:
                other = edge.other_vert(vertex)
                if other in unseen:
                    unseen.remove(other)
                    component.append(other)
        if len(component) <= 35:
            specks.extend(component)
    bmesh.ops.delete(bm, geom=specks, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return len(specks)


def refine_outfit(obj):
    removed = remove_tiny_fragments(obj)
    for vertex in obj.data.vertices:
        x, y, z = vertex.co
        # Open the red hood lip around the new temples and move the cape folds
        # aft, keeping its UVs, curvature and fabric detail.
        hood = smooth(1.48, 1.55, z) * (1 - smooth(1.65, 1.72, z))
        if abs(x - 0.016) > 0.074 and y < -0.048:
            vertex.co.x += (x - 0.016) * 0.08 * hood
        sweep = smooth(-0.021, 0.075, y) * smooth(0.36, 0.48, z) * (1 - smooth(1.12, 1.31, z))
        vertex.co.y += 0.022 * sweep
        sole = 1 - smooth(0.015, 0.072, z)
        vertex.co.z = max(0, z - 0.004 * sole)
    obj.data.update()
    return removed


def get_donor():
    objects = L.import_gltf(str(FEMALE))
    arm = next(o for o in objects if o.type == "ARMATURE")
    body = bpy.data.objects["Superhero_Female"]
    eyes = bpy.data.objects["Eyes"]
    brows = bpy.data.objects["Eyebrows"]
    for obj in L.helper_objects():
        if obj:
            obj.hide_set(True)
            obj.hide_render = True
    return arm, body, eyes, brows


def face_trial(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = outfit_material()
    source, _ = stage_source(mat)
    arm, body, eyes, brows = get_donor()
    hair = None if args.trial == "repair" else build_hair(arm, body, OUT / "textures")
    if args.trial == "repair":
        KM.retune_skin_and_brows()
        repair_existing(source, eyes, brows)
        bpy.data.objects.remove(body, do_unlink=True)
    else:
        clip_face_aperture(source)
        head_objects(body, eyes, brows, hair, fresh=args.trial == "new")
    refine_outfit(source)
    build_neck_wrap()
    cam = studio()
    for view in ("face", "hood"):
        render(cam, view, OUT / f"trial_{args.trial}_{view}.png", args.resolution)


def material_record(objects):
    materials = {material for obj in objects for material in obj.data.materials}
    return [{
        "name": mat.name,
        "images": [{
            "name": node.image.name,
            "size": list(node.image.size),
            "packed": bool(node.image.packed_file),
            "color_space": node.image.colorspace_settings.name,
            "linked": any(output.is_linked for output in node.outputs),
        } for node in mat.node_tree.nodes if node.type == "TEX_IMAGE" and node.image],
    } for mat in sorted(materials, key=lambda mat: mat.name)]


def build(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = "METRIC"
    mat = outfit_material()
    source, color = stage_source(mat)
    arm, body, eyes, brows = get_donor()
    fingerprint = L.skeleton_fingerprint(arm)
    hair = build_hair(arm, body, OUT / "textures")
    hood_border_edges = clip_face_aperture(source)
    hands = body.copy()
    hands.data = body.data.copy()
    hands.name = "Kagari anatomical hands"
    bpy.context.scene.collection.objects.link(hands)
    remove_faces(hands, lambda p: abs(p.x) < 0.609)
    K.decimate(hands, 0.66)
    normalize_donor_weights(hands)
    head = head_objects(body, eyes, brows, hair)
    neck_wrap = build_neck_wrap()
    head.append(neck_wrap)
    specks = refine_outfit(source)
    K.decimate(brows, 0.34)
    transforms = source_bones(arm)
    cape = split_cape(source, atlas_vertex_colors(source.data, color))
    cape_design = [v.co.copy() for v in cape.data.vertices]
    skin(cape, arm, transforms, [cape_weights(v) for v in cape_design])
    remove_faces(source, lambda p: 0.73 < p.z < 0.922
                 and abs(p.x - 0.006) > (0.210 if p.x > 0 else 0.226))
    rgb = atlas_vertex_colors(source.data, color)
    weights = laplacian_weights(source.data,
        [region_weights(vertex.co, row, cape_override=0) for vertex, row in zip(source.data.vertices, rgb, strict=True)])
    skin(source, arm, transforms, weights)
    for obj in head:
        weights = []
        for vertex in obj.data.vertices:
            t = smooth(1.45, 1.515, vertex.co.z) if obj in (body, neck_wrap) else 1
            weights.append({"Head": t, "neck_01": 1 - t})
        skin(obj, arm, transforms, weights)
    clips = A.attach_ual_actions(arm, str(UAL))
    add_roll_fold(cape, cape_design, transforms, {clip: A.clip_range(arm, clip)
                                                 for clip in ("Roll", "Roll_RM")})
    objects = [source, cape, *head, hands]
    changed = L.skeleton_fingerprint(arm)
    if fingerprint != changed:
        raise RuntimeError("Quaternius skeleton fingerprint changed")
    weight_stats = [L.weight_audit(obj) for obj in objects]
    parts = {obj.name: L.mesh_stats(obj) for obj in objects}
    triangles = sum(part["triangles"] for part in parts.values())
    if triangles > 40_000 or any(row["unweighted_vertices"] or row["verts_over_4_influences"]
                                 for row in weight_stats):
        raise RuntimeError(f"Budget/weight failure: {triangles} triangles, {weight_stats}")
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    write_json(OUT / "material_audit.json", {
        "materials": material_record(objects),
        "atlas_normal": "Imported tangent convention retained. XY amplitude reduced, no green inversion.",
    })
    write_json(OUT / "rig_validation.json", {
        "before": fingerprint, "after": changed, "weights": weight_stats,
        "triangles": triangles, "parts": parts, "source_microfragment_vertices_removed": specks,
        "clips": clips, "new_hood_border_segments": hood_border_edges,
        "donor_hands_weighted_vertices": len(hands.data.vertices),
    })
    bpy.ops.object.select_all(action="DESELECT")
    for obj in [arm, *objects]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = arm
    A.unmute_all(arm)
    unmute_morph_tracks()
    glb = OUT / "kagari_hybrid_v1.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", export_apply=False,
                             export_animations=True, export_skins=True, export_image_format="AUTO",
                             export_animation_mode="NLA_TRACKS", use_selection=True)
    if not glb.is_file() or glb.stat().st_size < 1000:
        raise RuntimeError("No GLB produced")
    cam = studio()
    idle = A.clip_range(arm, "Idle_Loop")[0]
    set_morph_track("Idle_Loop")
    A.pose(arm, "Idle_Loop", idle)
    set_camera(cam, "threequarter")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "kagari_hybrid_v1.blend"))
    for view in args.views.split(","):
        clip, percentage = {"attack": ("Sword_Attack", 0.38), "roll": ("Roll", 0.45)}.get(
            view, ("Idle_Loop", 0))
        start, end = A.clip_range(arm, clip)
        set_morph_track(clip)
        A.pose(arm, clip, round(start + (end - start) * percentage))
        render(cam, view, OUT / f"hybrid_{view}.png", args.resolution)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trial", choices=["repair", "adapt", "new"])
    parser.add_argument("--resolution", type=int, default=640)
    parser.add_argument("--views", default="front,threequarter,side,back,face,hood,isometric,attack,roll")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.trial:
        face_trial(args)
    else:
        build(args)


if __name__ == "__main__":
    main()
