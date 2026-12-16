# Kagari front garment material study

Independent Asset Lab candidate. [Goal V1](../../docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png)
is the visual reference. Base is the external V1.1 BLEND/GLB from
fbb60ee72aa50a4201fd947f7e1f6b0feb9fc8f0. No attempt to change motion or integrate
into ASH. Keep this branch/variant separate; [receipt](VALIDATION.md).

The builder assigns local materials to the yoke, hood/collar cloth and fitted
outfit cuts instead of changing materials shared with the long cape, skin, boot,
belt, hardware or props. The re-dyed outer cloth applies to the scoped garments
as pieces; it is not a photographic mask limited to a front camera. Knots, clasps,
studs, wraps and the original long-cape appearance are locked. Original piping
and crossing-cord geometry only samples different material. No geometry or body
F-curves are regenerated.

## Reproduce from the baseline delivery

Use Blender 5.0.1+, Godot 4, and Python 3/Pillow. The source asset SHA-256 checks
require the archived delivered V1.1 binaries, not an arbitrary rebuild. Run from
the Asset Lab root. Use absolute, distinct paths for BASE and OUT. OUT may not
already exist; no frozen asset slot is overwritten.

```bash
S=scripts/kagari_front_match
blender -b --factory-startup --python-exit-code 2 -P "$S/build.py" -- \
  --baseline "$BASE/KAGARI_CLOAK_V1_1.blend" --glb-lock "$BASE/KAGARI_CLOAK_V1_1.glb" --out "$OUT"

python -I "$S/graft.py" "$BASE/KAGARI_CLOAK_V1_1.glb" \
  "$OUT/native_materials_only.glb" "$OUT/KAGARI_FRONT_MATCH.glb"
python -I scripts/validate_glb.py "$OUT/KAGARI_FRONT_MATCH.glb" --embedded-textures --json "$OUT/glb.json"
blender -b --factory-startup --python-exit-code 2 -P "$S/check_blend.py" -- \
  "$BASE/KAGARI_CLOAK_V1_1.blend" "$OUT/KAGARI_FRONT_MATCH.blend" "$OUT/blend-lock.json"

SHA="$(sha256sum "$OUT/KAGARI_FRONT_MATCH.glb" | cut -d' ' -f1)"
godot --headless --path godot_scratch --script "$PWD/$S/check_front_import.gd" -- "$OUT/KAGARI_FRONT_MATCH.glb" "$SHA"
godot --headless --path godot_scratch --script "$PWD/scripts/kagari_cloak_v11/roundtrip.gd" -- \
  "$SHA" "$OUT/KAGARI_FRONT_MATCH.glb" "$OUT/godot.json"

blender -b --python-exit-code 2 -P scripts/kagari_cloak_v11/render.py -- \
  --blend "$BASE/KAGARI_CLOAK_V1_1.blend" --out "$OUT/before" --views 01_standing_front --samples 25
blender -b --python-exit-code 2 -P scripts/kagari_cloak_v11/render.py -- \
  --blend "$OUT/KAGARI_FRONT_MATCH.blend" --out "$OUT/after" --views 01_standing_front --samples 25
python "$S/comparison.py" docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png \
  "$OUT/before/01_standing_front.png" "$OUT/after/01_standing_front.png" "$OUT/KAGARI_FRONT_MATCH_BEFORE_AFTER.png"
```

The GLB exporter reuses the full V1.1 animation/geometry streams by construction:
existing payload bytes and index orders are kept, except that the two subsets
of the shared filigree primitive route to their respective materials. Studio
renders are not Godot screenshots, and the original concept art is shown
under its own lighting. Do not confuse close visual direction with match approval.
