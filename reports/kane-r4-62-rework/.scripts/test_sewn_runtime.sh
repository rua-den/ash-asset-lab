#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"; DIR="$root/work/${1:-sewn-new}"; SRC="$root/work/${2:-sewn-runtime-scratch}"
godot=/opt/godot/4.8/Godot_v4.8-stable_linux.x86_64
mkdir -p "$DIR/lab" "$DIR/portable"
for mode in lab portable; do
  target="$DIR/$mode"
  (cd work/orbit-new/"$mode" && tar --exclude=.godot -cf - .) | (cd "$target" && tar -xf -)
  if [ "$mode" = lab ]; then cp "$SRC"/Kane-Rework.{gltf,bin} "$target/KaneR4/"
  else cp "$SRC"/Kane-Rework.glb "$target/KaneR4/"; fi
  python - "$target/KaneR4/kane.gd" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text();a='    helmet.visible = worn\n';assert s.count(a)==1
b='    # The taller outer Oath fold clears exposed hair; use the exact original cuff with Vesper.\n    var outer_fold := rig.get_node_or_null("Kane_OathRaised") as MeshInstance3D\n    if outer_fold != null:\n        outer_fold.visible = not worn\n'
p.write_text(s.replace(a,a+b))
PY
  cp studio/sewn_fold_godot_probe.gd "$SRC"/raised-fold-{witness,byte-guard}.json "$target/QA/"
  export XDG_CACHE_HOME="$DIR/cache" XDG_DATA_HOME="$DIR/data" XDG_CONFIG_HOME="$DIR/config"
  timeout 160 "$godot" --headless --editor --path "$target" --import >"$DIR/$mode-import.log" 2>&1
  timeout 45 "$godot" --headless --path "$target" -s res://QA/sewn_fold_godot_probe.gd >"$DIR/$mode-cloth.log" 2>&1
  timeout 45 "$godot" --headless --path "$target" -s res://QA/test.gd >"$DIR/$mode-test.log" 2>&1
  timeout 45 "$godot" --headless --path "$target" -s res://QA/orbit_vertex_probe.gd >"$DIR/$mode-glint.log" 2>&1
  cat "$DIR/$mode-cloth.log" "$DIR/$mode-test.log" "$DIR/$mode-glint.log"
done
