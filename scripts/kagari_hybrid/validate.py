"""Independent interchange checks and a fail-closed review summary."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_glb import validate
from validate_rig import load, read_acc, world_positions

OUT = ROOT / "output/kagari_hybrid_v1"
REQUIRED = {"Idle_Loop", "Walk_Loop", "Sprint_Loop", "Sword_Attack", "Roll", "Spell_Simple_Shoot", "Hit_Chest"}


def read_json(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def channels(glb, binary):
    clips = {}
    for clip in glb["animations"]:
        name = clip["name"].removesuffix("_Armature")
        tracks = {}
        for channel in clip["channels"]:
            sampler = clip["samplers"][channel["sampler"]]
            target = channel["target"]
            if target["path"] == "weights":
                continue
            tracks[(glb["nodes"][target["node"]]["name"], target["path"])] = (
                read_acc(glb, binary, sampler["input"]), read_acc(glb, binary, sampler["output"]),
            )
        clips[name] = tracks
    return clips


def compare_animation(a, b):
    checked = 0
    key_mismatches = 0
    time_error = 0
    scalar_error = 0
    rotation_error = 0
    for name in sorted(a.keys() & b.keys()):
        left, right = a[name], b[name]
        key_mismatches += len(left.keys() ^ right.keys())
        for track in left.keys() & right.keys():
            ta, va = left[track]
            tb, vb = right[track]
            checked += 1
            if len(ta) != len(tb) or len(va) != len(vb):
                key_mismatches += 1
                continue
            time_error = max(time_error, max(abs(t[0] - u[0]) for t, u in zip(ta, tb)))
            if track[1] == "rotation":
                for q, r in zip(va, vb):
                    dot = abs(sum(x * y for x, y in zip(q, r))) / (math.hypot(*q) * math.hypot(*r))
                    rotation_error = max(rotation_error, 2 * math.acos(min(1, dot)))
            else:
                scalar_error = max(scalar_error, max(math.dist(x, y) for x, y in zip(va, vb)))
    return {"compared_clips": len(a.keys() & b.keys()), "unmatched_clips": sorted(a.keys() ^ b.keys()),
            "channels": checked, "channel_or_key_count_mismatches": key_mismatches,
            "max_rotation_error_rad": rotation_error, "max_translation_or_scale_error": scalar_error,
            "max_key_time_delta_seconds": time_error}


def hand_rest(candidate, prior):
    values = []
    for glb in (candidate, prior):
        _, world = world_positions(glb)
        values.append({node["name"]: world(index) for index, node in enumerate(glb["nodes"])
                       if node.get("name") in {"hand_l", "hand_r"}})
    a, b = values
    return {hand: max(abs(a[hand][i][j] - b[hand][i][j]) for i in range(4) for j in range(4))
            for hand in a.keys() & b.keys()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--godot-log", required=True, type=Path)
    parser.add_argument("--existing-glb", type=Path)
    args = parser.parse_args()
    path = OUT / "kagari_hybrid_v1.glb"
    errors, asset = validate(str(path), embedded_textures=True)
    write_json("validate_glb.json", {"ok": not errors, "errors": errors, **asset})
    glb, binary = load(path)
    runtime = {"target_rtx_a1000_mobile": "pending"}
    for line in args.godot_log.read_text(encoding="utf-8").splitlines():
        for marker, key in (("GODOT_INFO ", "import"), ("GODOT_RESULT ", "measurement")):
            if line.startswith(marker):
                runtime[key] = json.loads(line[len(marker):])
    observed = runtime.get("import", {})
    runtime["glb_hash_matches"] = observed.get("glb_sha256") == hashlib.sha256(path.read_bytes()).hexdigest()
    runtime["target_clip_playback_pass"] = REQUIRED <= observed.get("playback_checks", {}).keys()
    runtime["capture_pass"] = (OUT / "godot/godot_gameplay.png").is_file() and "measurement" in runtime
    write_json("godot_validation.json", runtime)

    blend_rig = read_json("rig_validation.json")
    independent = read_json("validate_rig.json")
    pose = read_json("pose_audit.json")
    if args.existing_glb:
        reference, ref_bin = load(args.existing_glb)
        animation = compare_animation(channels(glb, binary), channels(reference, ref_bin))
        animation["full_hand_rest_transform_max_component_delta"] = hand_rest(glb, reference)
        write_json("animation_validation.json", animation)

    blockers = []
    if errors or not 0 < asset.get("triangles", 0) <= 40_000:
        blockers.append("GLB integrity, linked images or triangle budget")
    if (not independent.get("valid") or blend_rig["before"] != blend_rig["after"]
            or asset.get("animations") != 45 or asset.get("joints") != 65
            or {x["clip"] for x in independent["animations"].get("validated_morph_channels", [])}
            != {"Roll", "Roll_RM"}):
        blockers.append("Quaternius skeleton, skin weights, clips or cape corrective channels")
    if args.existing_glb and (animation["unmatched_clips"] or animation["channel_or_key_count_mismatches"]
                             or animation["max_key_time_delta_seconds"] > 1e-4
                             or animation["max_rotation_error_rad"] > 1e-4
                             or animation["max_translation_or_scale_error"] > 1e-4
                             or len(animation["full_hand_rest_transform_max_component_delta"]) != 2
                             or max(animation["full_hand_rest_transform_max_component_delta"].values()) > 1e-4):
        blockers.append("Bone animation or hand rest transform changed against the prior candidate")
    if not (runtime["glb_hash_matches"] and runtime["target_clip_playback_pass"] and runtime["capture_pass"]):
        blockers.append("Godot import, capture or tested animation playback")
    if not all(pose["images_packed_on_reopen"].values()):
        blockers.append("At least one image is not packed in the editable Blender asset")

    write_json("quality_gate.json", {
        "technical_candidate_pass": not blockers,
        "technical_blockers": blockers,
        "triangles": asset.get("triangles"),
        "preferred_triangle_range_met": 30_000 <= asset.get("triangles", 0) <= 35_000,
        "production_approved": False,
        "visual_approval": "pending project owner review",
        "pose_clearance": "open, inspect sampled cape contacts and dynamic evidence",
        "weapon_alignment": "hand bone transforms audited, production socket/weapon mesh absent",
        "target_hardware_validation": "pending",
        "commercial_use_eligibility": "unverified",
    })
    if blockers:
        raise SystemExit(" / ".join(blockers))


if __name__ == "__main__":
    main()
