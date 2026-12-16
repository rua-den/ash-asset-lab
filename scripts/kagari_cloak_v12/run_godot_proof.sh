#!/usr/bin/env bash
# Run on an actual graphical display; in Linux software rendering is legitimate
# visual proof but must not be represented as a benchmark of a physical GPU.
set -euo pipefail
(( $# == 4 ))
d=$(realpath -- "$1")
c=$(realpath -- "$2")
sha=$3
out=$(realpath -m -- "$4")
mkdir -- "$out"
mkdir -- "$out/frames"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
godot --display-driver x11 --rendering-method gl_compatibility --resolution 865x500 --disable-vsync \
  --audio-driver Dummy --path godot_scratch --script "$PWD/scripts/kagari_cloak_v12/godot_proof.gd" -- \
  "$d" "$c" "$sha" "$out/frames" >"$out/godot-visual.log" 2>&1 || { tail -28 "$out/godot-visual.log"; exit 1; }
ffmpeg -hide_banner -loglevel error -nostdin -framerate 30 -i "$out/frames/frame_%04d.png" \
  -c:v libx264 -threads 4 -preset fast -crf 20 -pix_fmt yuv420p -movflags +faststart "$out/KAGARI_CLOAK_V1_2_GODOT.mp4"
ffmpeg -hide_banner -loglevel error -xerror -i "$out/KAGARI_CLOAK_V1_2_GODOT.mp4" -f null -
tail -5 "$out/godot-visual.log"
