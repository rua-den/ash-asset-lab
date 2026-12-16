#!/usr/bin/env bash
# Run on a desktop/display with genuine OpenGL. No Linux or Windows hardware claim.
set -euo pipefail
if (( $# < 3 )); then echo "Usage: run_preview.sh GLB MOTION_JSON OUT [pilot]" >&2; exit 2; fi
glb="$(realpath "$1")"
motion="$(realpath "$2")"
out="$(realpath -m "$3")"
mkdir "$out"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
sha="$(sha256sum "$glb" | cut -d ' ' -f1)"
D=scripts/kagari_goal_combat
"${GODOT_BIN:-godot}" --rendering-method gl_compatibility --resolution 900x520 --disable-vsync \
  --audio-driver Dummy --path godot_scratch --script "$PWD/$D/motion_view.gd" -- "$glb" "$sha" "$motion" "$out/frames" "${@:4}" \
  > "$out/godot.log" 2>&1 || { tail -80 "$out/godot.log" >&2; exit 1; }
grep '^KGR_GODOT_RENDER_OK ' "$out/godot.log"
if (( $# == 3 )); then
  python "$D/presentation.py" motion "$out/frames" "$motion" "$out"
fi
