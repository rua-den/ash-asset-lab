#!/usr/bin/env bash
# From a clean checkout with only this folder added, run with the path of a NEW output folder.
set -euo pipefail
out=$(realpath -m -- "${1:?Usage: rebuild.sh NEW_OUTPUT_FOLDER}")
mkdir -- "$out"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
k=scripts/kagari
r=scripts/kagari_r1
b=("${BLENDER_EXE:-blender}" -t 6 -b --factory-startup --python-exit-code 1)
godot="${GODOT_BIN:-godot}"
female=input/poc01/female/Superhero_Female_FullBody.gltf
v="$out/v2/kagari_v2"
g="$out/Kagari_R1"
"${b[@]}" -P "$k/kagari_goal_build.py" -- --female "$female" --ual input/poc01/ual/UAL1_Standard.glb --out-dir "$out/v2" --name kagari_v2
python -I - "$v.glb" <<'PY'
import hashlib,pathlib,sys
assert hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()=='c18967b22448582d8ae4e778b65d90d69e00cbf5c58c3e7b30d390ea782dceb2', 'Different V2 baseline. Use Blender 4.3.2 with the pinned source and do not overwrite any prior build.'
PY
"${b[@]}" -P "$r/build.py" -- --v2 "$v.blend" --out "$out"
python -I scripts/validate_glb.py "$g.glb" --embedded-textures --json "$out/validate_glb.json"
python -I scripts/validate_rig.py "$g.glb" --original "$female" --json "$out/rig.json"
python -I reports/kagari_v2_movement_evidence/compare_glb_motion.py "$v.glb" "$g.glb" > "$out/motion.json"
python -I "$k/test_quality_gate.py"
"${b[@]}" -P "$k/kagari_goal_audit.py" -- --blend "$g.blend" --out-dir "$out" --skip-sheet true --dense-clips Roll,Roll_RM,Crouch_Fwd_Loop,Crouch_Idle_Loop,Sitting_Enter,Sitting_Exit,Sitting_Idle_Loop,Jog_Fwd_Loop,Sprint_Loop,Sword_Attack,Swim_Fwd_Loop
python -I "$k/quality_gate.py" --build "${g}_build_metrics.json" --audit "$out/kagari_goal_v1_audit.json" --rig "$out/rig.json" --json "$out/quality.json"
"$godot" --headless --path godot_scratch --script "$PWD/$r/verify_godot.gd" -- "$v.glb" "$out/godot_v2.json"
"$godot" --headless --path godot_scratch --script "$PWD/$r/verify_godot.gd" -- "$g.glb" "$out/godot.json"
"$godot" --headless --path godot_scratch --script "$PWD/$r/viewer_check.gd" -- "$v.glb" "$g.glb"
"${b[@]}" -P "$r/present.py" -- --input "$g.blend" --out "$out/studio/Kagari_R1.blend"
"${b[@]}" "$out/studio/Kagari_R1.blend" -P "$r/check_packed.py" -- "$out"
python -I "$r/check_pair.py" "$out"
for f in "$v" "$g"; do
  "${b[@]}" -P "$r/studio.py" -- --blend "$f.blend" --out "${f}_proof" --res 1140 --samples 28 --views front,face,back,threeq,side,frontface,attack,roll,iso
done
