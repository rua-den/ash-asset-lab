#!/usr/bin/env bash
# Build and validate in a new directory so stale artifacts cannot satisfy a check.
set -euo pipefail
if (( $# < 1 || $# > 2 )); then
    echo "Usage: $0 NEW_OUTPUT_DIRECTORY [BEFORE_RENDER_DIRECTORY]" >&2
    exit 2
fi
out="$(realpath -m -- "$1")"
before=()
if (( $# == 2 )); then
    before=(--before-dir "$(realpath -- "$2")" --before-prefix kagari_goal_v1)
fi
dense_clips=(--dense-clips Roll,Roll_RM,Crouch_Fwd_Loop,Crouch_Idle_Loop,Sitting_Enter,Sitting_Exit,Sitting_Idle_Loop,Jog_Fwd_Loop,Sprint_Loop,Sword_Attack,Swim_Fwd_Loop)
mkdir -- "$out"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
blender=("${BLENDER_EXE:-blender}" -b --factory-startup -t "${KAGARI_THREADS:-4}" --python-exit-code 1)
scripts=scripts/kagari
female=input/poc01/female/Superhero_Female_FullBody.gltf
name=kagari_goal_v1
asset="$out/$name"
views=(front side back threeq face detail iso sword roll)

"${blender[@]}" -P "$scripts/kagari_goal_build.py" -- \
    --female "$female" --ual input/poc01/ual/UAL1_Standard.glb --out-dir "$out" --name "$name"
test -s "$asset.blend"
test -s "$asset.glb"
python -I scripts/validate_glb.py "$asset.glb" --embedded-textures --json "$out/validate_glb.json"
python -I scripts/validate_rig.py "$asset.glb" --original "$female" --json "${asset}_rig.json"

"${blender[@]}" -P "$scripts/kagari_goal_render.py" -- \
    --blend "$asset.blend" --out-dir "$out" --prefix "$name" \
    --res "${KAGARI_RENDER_RES:-1024}" --samples "${KAGARI_RENDER_SAMPLES:-32}"
for view in "${views[@]}"; do
    test -s "${asset}_$view.png"
done
"${blender[@]}" -P "$scripts/kagari_goal_audit.py" -- --blend "$asset.blend" --out-dir "$out" "${before[@]}" "${dense_clips[@]}"
test -s "${asset}_before_after.png"
python -I "$scripts/quality_gate.py" --build "${asset}_build_metrics.json" \
    --audit "${asset}_audit.json" --rig "${asset}_rig.json" --json "${asset}_quality_gate.json"
test -s "${asset}_quality_gate.json"
