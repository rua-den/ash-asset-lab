"""Build each head into a known V2 checkpoint without rebuilding its approved costume."""

import argparse
import json
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import kg_anim as Anim
import kg_common as C
import kg_face_materials_v3 as Skin
import kg_face_v3 as Face
import kg_hair_v3 as Hair
from kg_head_import import HeadSource, SOURCE
import kg_head_rig as Rig
import labcommon as L


def clips(armature):
    return [track.name for track in armature.animation_data.nla_tracks]


def optimize_head(head, maximum, source_triangles):
    # BMesh skips collapse if either vertex has zero weight. Save most resolution for the
    # exposed face and reduce the hidden skull first, without changing the costume budget.
    name = "Scalp and back of head"
    group = head.vertex_groups.new(name=name)
    for vertex in head.data.vertices:
        _, y, z = vertex.co
        if y < -.050 and 1.560 < z < 1.694:
            continue
        factor = C.smoothstep(-.049, .026, y)
        group.add([vertex.index], max(.012, factor), "REPLACE")
    mod = head.modifiers.new("Runtime scalp reduction", "DECIMATE")
    mod.ratio = maximum / source_triangles
    mod.vertex_group = name
    mod.vertex_group_factor = 19
    mod.use_collapse_triangulate = True
    with bpy.context.temp_override(object=head, active_object=head, selected_objects=[head]):
        bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    head.vertex_groups.remove(head.vertex_groups[name])
    if C.tri_count(head) > maximum + 48:
        raise ValueError(f"Protected face exceeds {maximum} triangles")


def build(args, candidate, source):
    bpy.ops.wm.open_mainfile(filepath=args.baseline, use_scripts=False)
    b = bpy.data.objects
    arm = b["Armature"]
    body = b["Superhero_Female"]
    legacy = C.Rig(arm, body)
    before = L.skeleton_fingerprint(arm)
    output = Path(args.out)
    name = f"kagari_v3_{candidate.lower()}"
    textures = output / "textures" / candidate.lower()

    for asset in ("Eyebrows", "Eyes", "K_Hair"):
        bpy.data.objects.remove(b[asset], do_unlink=True)
    head, eyes = Face.build(source, candidate)
    Rig.fit_neck(head, legacy)
    Rig.remove_original_head(body)
    Skin.skin(head, textures)
    Skin.eyes(eyes, textures)
    hair = Hair.haircut(head, textures)
    Hair.clear_hood(hair, b["K_Hood"])
    brows = Hair.brows(head)
    source_triangles = C.tri_count(head)
    rig_ids = clips(arm)
    if len(rig_ids) != 45 or len(arm.data.bones) != 65:
        raise ValueError("Unexpected V2 animation or skeleton contract")

    if not args.no_export:
        # Retain an editable pre-reduction file for each of the three candidates.
        Rig.bind_head(head, legacy)
        Rig.bind_details((eyes, hair, brows), legacy)
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(output / "authoring" / f"{name}.blend"), copy=True)
        # The approved costume is untouched. Assign only the remaining triangle budget to the head.
        rest = sum(C.tri_count(ob) for ob in bpy.context.scene.objects
                   if ob.type == "MESH" and ob not in (head, b["_ProxyBody"]) and not ob.hide_get())
        maximum = 39950 - rest
        if maximum < 4000:
            raise ValueError(f"Only {maximum} triangles available for head topology")
        if source_triangles > maximum:
            optimize_head(head, maximum, source_triangles)
            C.transfer_weights(head, legacy, Rig.head_weights)
    else:
        Rig.bind_head(head, legacy)
        Rig.bind_details((eyes, hair, brows), legacy)

    legacy.bm.free()
    if L.skeleton_fingerprint(arm) != before:
        raise ValueError("The V2 armature changed")
    before_path = output / f"{name}.blend"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(before_path))
    if not args.no_export:
        Anim.unmute_all(arm)
        bpy.ops.export_scene.gltf(filepath=str(output / f"{name}.glb"),
                                  export_format="GLB", export_apply=False,
                                  export_skins=True, export_animations=True,
                                  export_animation_mode="NLA_TRACKS", export_image_format="AUTO",
                                  use_visible=True, use_selection=False)
    runtime_head = C.tri_count(head)
    costume = {ob.name: C.tri_count(ob) for ob in bpy.context.scene.objects
               if ob.type == "MESH" and ob.name.startswith("K_") and ob not in (head, eyes, brows)}
    metrics = {
        "candidate": candidate,
        "skeleton_before": before,
        "skeleton_after": L.skeleton_fingerprint(arm),
        "skeleton_unchanged_in_blender": True,
        "clips": rig_ids,
        "errors": [],
        "triangles_costume": sum(costume.values()),
        "triangles_body_remaining": C.tri_count(body) + runtime_head,
        "triangles_eyes_brows": C.tri_count(eyes) + C.tri_count(brows),
        "head_triangles_authoring": source_triangles,
        "head_triangles_runtime": runtime_head,
        "hair_triangles": C.tri_count(hair),
        "costume": costume,
    }
    (output / f"{name}_build_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, help="Editable, optimized V2 Blender asset")
    parser.add_argument("--out", required=True)
    parser.add_argument("--head-source", default=SOURCE, help="Compatible MakeHuman OBJ and target directory")
    parser.add_argument("--candidates", default="ABC")
    parser.add_argument("--no-export", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.out = str(Path(args.out).resolve())
    args.baseline = str(Path(args.baseline).resolve())
    (Path(args.out) / "authoring").mkdir(parents=True, exist_ok=True)
    source = HeadSource(args.head_source)
    for candidate in args.candidates:
        build(args, candidate, source)


if __name__ == "__main__":
    main()
