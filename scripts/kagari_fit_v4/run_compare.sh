#!/usr/bin/env bash
set -euo pipefail
# Caller may already have an authorized display (native or virtual).
# Godot itself rejects dummy headless and records renderer, adapter and display.
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
lab=$(cd -- "$here/../.." && pwd)
exec "${GODOT:-godot}" --rendering-method gl_compatibility --resolution 900x520 \
 --disable-vsync --audio-driver Dummy --path "$lab/godot_scratch" --script "$here/compare.gd" -- "$@"
