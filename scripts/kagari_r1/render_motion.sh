#!/usr/bin/env bash
# Render a private clip on an existing desktop or authenticated virtual display.
# A real Godot renderer is required. Do not add --headless (dummy renderer).
set -euo pipefail
if (( $# != 3 )); then
  echo "Usage: render_motion.sh VERIFIED_V2.glb KAGARI_R1.glb NEW_OUTPUT_DIR" >&2
  exit 2
fi
v2=$(realpath -- "$1")
r1=$(realpath -- "$2")
out=$(realpath -m -- "$3")
mkdir -- "$out"
mkdir -- "$out/frames"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
"${GODOT_BIN:-godot}" --rendering-method gl_compatibility --resolution 865x500 --disable-vsync \
    --audio-driver Dummy --path godot_scratch --script "$PWD/scripts/kagari_r1/motion_compare.gd" -- \
    "$v2" "$r1" "$out/frames" > "$out/godot-motion.log" 2>&1 || { tail -25 "$out/godot-motion.log" >&2; exit 1; }
grep '^MOTION_COMPARE_OK ' "$out/godot-motion.log"
ffmpeg -hide_banner -v error -nostdin -threads 4 -framerate 30 -start_number 0 \
    -i "$out/frames/frame_%04d.png" -frames:v 238 -c:v libx264 -threads 4 -preset medium \
    -crf 18 -pix_fmt yuv420p -movflags +faststart -an "$out/Kagari_Godot_Before_After.mp4"
ffprobe -v error -show_format -show_streams -of json "$out/Kagari_Godot_Before_After.mp4" > "$out/probe.json"
python -I - "$out" <<'PY'
import hashlib,json,pathlib,sys
out=pathlib.Path(sys.argv[1])
p=json.loads((out/'probe.json').read_text())
v,=p['streams']
file=out/'Kagari_Godot_Before_After.mp4'
assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_frames'])==('h264',1920,1080,'30/1','238')
assert file.stat().st_size<20*1024*1024
print(hashlib.sha256(file.read_bytes()).hexdigest(),file.name)
PY
