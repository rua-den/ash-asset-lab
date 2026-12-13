"""Evaluate Kagari's technical candidate gates from fresh build/audit/rig JSON.

This is not visual approval or runtime approval. The clipping metric is a
nearest-normal heuristic, not a collision proof. No Blender dependency.
"""
import argparse
import json
import math
from pathlib import Path

OBJECTS = {"K_Cape", "K_Mantle", "K_Hood", "K_Outfit", "K_TunicPanels"}
CLIPS = 45
JOINTS = 65


def evaluate(build, audit, rig):
    failures = []

    def require(condition, message):
        if not condition:
            failures.append(message)

    def number(v, lo, hi):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and lo <= v <= hi

    require(build.get("errors") == [], "build errors or missing evidence")
    require(build.get("skeleton_unchanged_in_blender") is True, "Blender skeleton changed")
    counts = [build.get(k) for k in ("triangles_costume", "triangles_body_remaining", "triangles_eyes_brows")]
    triangles = sum(counts) if all(type(v) is int and v > 0 for v in counts) else None
    require(number(triangles, 1, 40000), "triangle budget exceeded or unknown")

    require(rig.get("valid") is True, "independent rig validation failed")
    sk = rig.get("skeleton", {})
    require(sk.get("original_joints") == JOINTS and sk.get("exported_joints") == JOINTS, "joint count changed")
    for key in ("missing", "extra", "parent_mismatch", "position_drift_over_tol"):
        require(sk.get(key) == [], "skeleton: " + key)
    anim = rig.get("animations", {})
    require(anim.get("clips") == CLIPS and anim.get("bad_targets") == 0
            and anim.get("targets_not_in_original_skeleton") == [], "animation regression")
    require(type(anim.get("channels")) is int and anim["channels"] > 0, "animation channels missing")

    weights = audit.get("weights", {})
    require(OBJECTS.issubset(weights), "missing required costume weight evidence")
    for name, row in weights.items():
        require(type(row.get("verts")) is int and row["verts"] > 0 and row.get("unweighted") == 0
                and number(row.get("max_influences"), 1, 4), "invalid weights: " + name)

    images = audit.get("images", [])
    require(bool(images), "missing texture evidence")
    for row in images:
        size = row.get("size", [])
        require(row.get("has_data") is True and len(size) == 2
                and all(number(v, 1, 2048) for v in size), "missing/oversized image: " + str(row.get("name")))

    clips = audit.get("clipping_pct_verts_inside_body_max_over_12_samples", {})
    samples = audit.get("clipping_sample_counts", {})
    worst_frames = audit.get("clipping_worst_frames", {})
    build_clips = build.get("clips")
    require(isinstance(build_clips, list) and len(build_clips) == CLIPS
            and len(set(build_clips)) == CLIPS and set(build_clips) == set(clips), "clipping clips differ from build")
    require(len(clips) == CLIPS and set(samples) == set(clips) == set(worst_frames), "incomplete clipping evidence")
    require(audit.get("clipping_tolerance_m") == 0.003 and audit.get("clipping_max_nearest_distance_m") == 0.12,
            "unexpected clipping metric configuration")
    worst = None
    for clip, row in clips.items():
        require(OBJECTS.issubset(row), "missing clipping objects: " + clip)
        require(type(samples.get(clip)) is int and 2 <= samples[clip] <= 12, "invalid sample count: " + clip)
        require(OBJECTS.issubset(worst_frames.get(clip, {})), "missing worst frames: " + clip)
        for obj in OBJECTS:
            require(number(row.get(obj), 0, 100), "invalid clipping value: " + clip + "/" + obj)
        v = row.get("K_TunicPanels")
        if number(v, 0, 100):
            worst = v if worst is None else max(worst, v)
            require(v <= 5.0, f"tunic penetration {clip}: {v}% > 5%")
    return {"technical_candidate_pass": not failures, "failures": failures,
            "triangles": triangles, "tunic_worst_pct": worst, "visual_approved": False,
            "runtime_approved": False, "gold_master_approved": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("build", "audit", "rig", "json"):
        p.add_argument("--" + key, required=True, type=Path)
    args = p.parse_args()
    try:
        report = evaluate(*(json.loads(getattr(args, k).read_text(encoding="utf-8"))
                            for k in ("build", "audit", "rig")))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        report = {"technical_candidate_pass": False, "failures": [f"invalid evidence: {exc}"],
                  "gold_master_approved": False}
    args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["technical_candidate_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
