#!/usr/bin/env bash
# Existing real desktop/display; Linux software GL is supported. No headless dummy.
set -euo pipefail
if (( $# != 4 )); then
 echo "Usage: render_motion.sh EXACT_R1.glb VERIFIED_R2.glb R2_SHA256 NEW_DIR" >&2
 exit 2
fi
a=$(realpath -- "$1")
b=$(realpath -- "$2")
sha=$3
out=$(realpath -m -- "$4")
mkdir -- "$out"
mkdir -- "$out/frames"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
"${GODOT_BIN:-godot}" --rendering-method gl_compatibility --resolution 865x500 --disable-vsync \
    --audio-driver Dummy --path godot_scratch --script "$PWD/scripts/kagari_r2/compare.gd" -- \
    "$a" "$b" "$sha" "$out/frames" > "$out/godot-motion.log" 2>&1 || { tail -25 "$out/godot-motion.log" >&2; exit 1; }
grep '^R2_GODOT_MOTION_OK ' "$out/godot-motion.log"
f="$out/Kagari_R2_Godot_Cape_Comparison.mp4"
ffmpeg -hide_banner -v error -nostdin -threads 4 -framerate 30 -start_number 0 \
 -i "$out/frames/frame_%04d.png" -frames:v 257 -c:v libx264 -threads 4 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart -an "$f"
ffprobe -v error -show_format -show_streams -of json "$f" > "$out/probe.json"
python -I - "$out" <<'PY'
import json,sys
from pathlib import Path
root=Path(sys.argv[1]);d=json.loads((root/'probe.json').read_text())
video,=d['streams']
assert (video['codec_name'],video['width'],video['height'],video['r_frame_rate'],video['nb_frames'])==('h264',1920,1080,'30/1','257')
assert int(d['format']['size'])<20*1024*1024
PY
