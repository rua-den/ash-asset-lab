"""Check R34 cape contacts over every integer clip frame in Blender 5.3."""
from pathlib import Path
import hashlib
import json
import runpy

import bpy
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
GLB = HERE.parents[1] / "output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb"
_, SHA, _ = runpy.run_path(str(HERE / "build_review.py"))["REVIEW"]
SELF_TEST = {"A_TPose", "Idle_Loop", "Walk_Loop", "Jog_Fwd_Loop", "Sprint_Loop"}
OBSTACLES = ("K_Boots", "K_BootWelts", "K_Outfit.001", "K_Gloves")


def select_clip(name, owners):
    for owner in owners:
        ad = owner.animation_data
        if ad is None:
            continue
        for track in ad.nla_tracks:
            track.mute = True
        if name in ad.nla_tracks:
            strip = ad.nla_tracks[name].strips[0]
            ad.action = strip.action
            if strip.action_slot:
                ad.action_slot = strip.action_slot
        else:
            ad.action = None
            for key in getattr(owner, "key_blocks", ()):
                key.value = 0


def check():
    if not bpy.app.background:
        raise RuntimeError("Use a fresh background process")
    if hashlib.sha256(GLB.read_bytes()).hexdigest() != SHA:
        raise ValueError("Assemble the R34 GLB in the viewer first")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(GLB), import_pack_images=True)
    scene = bpy.context.scene
    objects = bpy.data.objects
    rig = objects["Armature"]
    owners = [rig, *bpy.data.shape_keys]
    cape = objects["K_Cape_R2_Seamed"]
    faces = [set(p.vertices) for p in cape.data.polygons]
    errors = []
    counts = {}
    sprint = []
    for track in rig.animation_data.nla_tracks:
        name = track.name
        select_clip(name, owners)
        start, end = map(round, rig.animation_data.action.frame_range)
        counts[name] = end - start + 1
        for frame in range(start, end + 1):
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            cloth = BVHTree.FromObject(cape, graph)
            model = cape.evaluated_get(graph)
            for other in OBSTACLES:
                obstacle = objects[other]
                # FromObject returns local coordinates. These meshes share
                # a common local frame and metre scale in the pinned GLB.
                if obstacle.evaluated_get(graph).matrix_world != model.matrix_world:
                    raise ValueError(f"Coordinate mismatch in {name} at {frame} for {other}")
                tree = BVHTree.FromObject(obstacle, graph)
                pairs = cloth.overlap(tree)
                if pairs:
                    errors.append([name, frame, other, len(pairs)])
                if other == "K_Boots" and name == "Sprint_Loop":
                    distance = min(tree.find_nearest(v.co)[3] for v in model.data.vertices)
                    sprint.append(round(distance * 1000, 2))
            if name in SELF_TEST:
                pairs = [(a, b) for a, b in cloth.overlap(cloth)
                         if a < b and faces[a].isdisjoint(faces[b])]
                if pairs:
                    errors.append([name, frame, "nonadjacent cape triangles", len(pairs)])
    total = sum(counts.values())
    result = dict(clips=len(counts), frames=total, contacts=errors,
                  self_test_frames=sum(counts[n] for n in SELF_TEST),
                  sprint_vertex_to_boot_mm=sprint)
    print(json.dumps(result))
    if errors or len(counts) != 53 or total != 1927 or len(sprint) != 17:
        raise RuntimeError("Unexpected coverage or cape contacts")


if __name__ == "__main__":
    check()
