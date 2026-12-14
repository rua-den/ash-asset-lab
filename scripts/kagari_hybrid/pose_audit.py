"""Sample actual UAL poses and measure cape contacts in the saved candidate."""
import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "kagari")]

import bpy
import kg_anim as A
import numpy as np
from mathutils.bvhtree import BVHTree
from common import OUT, set_morph_track, write_json

CLIPS = ("Idle_Loop", "Walk_Loop", "Sprint_Loop", "Sword_Attack", "Roll",
         "Spell_Simple_Shoot", "Hit_Chest")


def triangles(obj):
    obj.data.calc_loop_triangles()
    return [tuple(t.vertices) for t in obj.data.loop_triangles]


def coordinates(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    points = [evaluated.matrix_world @ v.co for v in mesh.vertices]
    evaluated.to_mesh_clear()
    return points


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blend", type=Path, default=OUT / "kagari_hybrid_v1.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()))
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    body = bpy.data.objects["Kagari Tripo tailored outfit hood and boots"]
    cape = bpy.data.objects["Kagari separated Tripo drape"]
    A.pose(arm, "Idle_Loop", A.clip_range(arm, "Idle_Loop")[0])
    b_tri, c_tri = triangles(body), triangles(cape)
    c_neutral = coordinates(cape)
    eligible = [tuple(t) for t in c_tri if max(c_neutral[i].z for i in t) < 1.14]
    e = np.array([list(edge.vertices) for edge in body.data.edges])
    neutral = np.array(coordinates(body))
    baseline = np.linalg.norm(neutral[e[:, 0]] - neutral[e[:, 1]], axis=1)
    mask = baseline > 0.002
    results = {}
    for clip in CLIPS:
        start, end = A.clip_range(arm, clip)
        samples = []
        for frame in sorted(set(round(start + f * (end - start) / 8) for f in range(9))):
            set_morph_track(clip)
            A.pose(arm, clip, frame)
            b_points, c_points = (coordinates(obj) for obj in (body, cape))
            tree_body = BVHTree.FromPolygons(b_points, b_tri, all_triangles=True)
            tree_cape = BVHTree.FromPolygons(c_points, eligible, all_triangles=True)
            hits = tree_cape.overlap(tree_body)
            c_hits = len({i for i, _ in hits})
            raw = np.array(b_points)
            ratio = np.linalg.norm(raw[e[:, 0]] - raw[e[:, 1]], axis=1)[mask] / baseline[mask]
            if not np.isfinite(ratio).all():
                raise RuntimeError(f"Invalid mesh coordinates in {clip}/{frame}")
            samples.append({"frame": frame, "cape_triangles_touching_body": c_hits,
                            "body_edge_stretch_p99": float(np.quantile(ratio, 0.99)),
                            "body_edges_over_double_length": int(np.count_nonzero(ratio > 2.0)),
                            "ground_min_m": round(min(v.z for v in c_points), 4)})
        results[clip] = samples
    write_json(OUT / "pose_audit.json", {
        "method": "Blender evaluated surface BVH overlap, excluding cape shoulder seam (idle z >= 1.14 m). "
                  "Counts contact candidates including tangency, self intersections excluded.",
        "cape_triangles_checked": len(eligible),
        "body_edge_metric": "Change relative to idle frame 1, ignoring edges shorter than 2 mm.",
        "clips": results,
        "images_packed_on_reopen": {img.name: bool(img.packed_file)
                                     for img in bpy.data.images if img.users and img.type == "IMAGE"
                                     and img.source == "FILE"},
    })


if __name__ == "__main__":
    main()
