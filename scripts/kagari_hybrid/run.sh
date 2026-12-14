#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."
out="$PWD/output/kagari_hybrid_v1"
blender_bin="${BLENDER_EXE:-blender}"
godot_bin="${GODOT_EXE:-godot}"
threads="${BLENDER_THREADS:-4}"
resolution="${KAGARI_RESOLUTION:-720}"
mkdir -p "$out" "$PWD/scratch"
scratch=$(mktemp -d "$PWD/scratch/kagari-hybrid.XXXXXX")

run_blender() {
    "$blender_bin" -b -t "$threads" --factory-startup --python-exit-code 1 -P "$@"
}
run_godot() {
    "$godot_bin" --path godot_scratch --audio-driver Dummy --rendering-method gl_compatibility \
        --resolution 960x720 -- "$@"
}

python -I scripts/kagari_hybrid/textures.py
run_blender scripts/kagari_hybrid/audit.py -- --resolution "$resolution"
for trial in repair adapt new; do
    run_blender scripts/kagari_hybrid/build.py -- --trial "$trial" --resolution 540
done
run_blender scripts/kagari_hybrid/build.py -- --resolution "$resolution"
run_blender scripts/kagari_hybrid/pose_audit.py
run_blender scripts/kagari_hybrid/normal_review.py

if [[ $# -eq 2 ]]; then
    existing_blend=$(realpath "$1")
    existing_glb=$(realpath "$2")
else
    existing_blend="$scratch/kagari_goal_v1.blend"
    existing_glb="$scratch/kagari_goal_v1.glb"
    run_blender scripts/kagari/kagari_goal_build.py -- \
        --female input/poc01/female/Superhero_Female_FullBody.gltf \
        --ual input/poc01/ual/UAL1_Standard.glb --out-dir "$scratch"
fi
run_blender scripts/kagari_hybrid/review.py -- --blend "$existing_blend" --resolution "$resolution"
run_godot --glb="$existing_glb" --out="$scratch/existing-godot"
mkdir -p "$out/godot"
cp "$scratch/existing-godot/godot_gameplay.png" "$out/godot/existing_godot_gameplay.png"
run_godot --hybrid --video-frames --glb="$out/kagari_hybrid_v1.glb" --out="$scratch/godot" \
    | tee "$scratch/godot.log"
cp "$scratch"/godot/godot_*.png "$out/godot/"
ffmpeg -y -framerate 24 -i "$scratch/godot/video/%05d.png" -c:v libx264 -crf 20 \
    -pix_fmt yuv420p -movflags +faststart "$out/animation_preview.mp4"
python -I scripts/validate_rig.py "$out/kagari_hybrid_v1.glb" \
    --original input/poc01/female/Superhero_Female_FullBody.gltf --allow-morph-weights --json "$out/validate_rig.json"
python -I scripts/kagari_hybrid/validate.py --godot-log "$scratch/godot.log" --existing-glb "$existing_glb"
python -I scripts/kagari_hybrid/board.py
