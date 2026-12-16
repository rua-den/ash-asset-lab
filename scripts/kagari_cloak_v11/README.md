# Kagari V1.1 — long cloak only

Isolated Asset Lab review candidate. Do not install over any existing variant,
auto-swap a skin, or use this branch as approval to integrate into ASH REQUIEM.

- Protected visual lock: [Goal A](../../docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png).
- [Study B, standing](../../docs/art/characters/kagari/Kagari%20cloak%20side%20and%20rear%20study-1.png)
  and [Study C, running](../../docs/art/characters/kagari/Kagari%20Running%20Cloak%20Reference-2.png)
  are owner art at exact `df671f8796c99946a3eafd266e8d7d08f705215f`.
- Model baseline: delivered R2 from `f9411fb269` (R2 source branch), exact Blender and
  GLB digests are checked by the build. Reference commit added art, not a model.
- No assets/binaries committed. Supply the **archived R2 delivery files**, not newly
  generated Blender serialization (the bytes may differ between versions).
- The work uses Blender **5.0.1** (`a3db93c5b259`), Python 3, FFmpeg, and Godot
  **4.7.2**. Render samples used Cycles for stills and Workbench studio light for
  video, with gray neutral background, ortho, no DoF/blur or generated imagery.

## Reproduce

From Asset Lab root, with `BASE` and `OUT` absolute directories, `OUT` absent
for build, and a locally installed `blender` 5.x:

```bash
S=scripts/kagari_cloak_v11
blender -b --factory-startup --python-exit-code 2 -P "$S/fit.py" -- \
  --baseline "$BASE/Kagari_R2.blend" --glb-lock "$BASE/Kagari_R2.glb" --out "$OUT"
python -I "$S/graft.py" "$BASE/Kagari_R2.glb" "$OUT/native_blender5.glb" "$OUT/KAGARI_CLOAK_V1_1.glb"
python -I scripts/validate_glb.py "$OUT/KAGARI_CLOAK_V1_1.glb" --embedded-textures --json "$OUT/glb.json"
SHA="$(sha256sum "$OUT/KAGARI_CLOAK_V1_1.glb" | cut -d' ' -f1)"
blender -b --factory-startup --python-exit-code 2 -P "$S/reimport.py" -- \
  "$OUT/KAGARI_CLOAK_V1_1.glb" "$SHA" "$OUT/reimport.json"
godot --headless --path godot_scratch --script "$PWD/$S/roundtrip.gd" -- \
  "$SHA" "$OUT/KAGARI_CLOAK_V1_1.glb" "$OUT/godot.json"

blender -b "$BASE/Kagari_R2.blend" --python-exit-code 2 -P "$S/audit.py" -- "$OUT/baseline-audit.json"
blender -b "$OUT/KAGARI_CLOAK_V1_1.blend" --python-exit-code 2 -P "$S/audit.py" -- "$OUT/candidate-audit.json"
python -I "$S/qa.py" "$OUT/baseline-audit.json" "$OUT/candidate-audit.json" "$OUT/qa.json"

P="$OUT/proof"
blender -b --python-exit-code 2 -P "$S/render.py" -- \
  --blend "$OUT/KAGARI_CLOAK_V1_1.blend" --out "$P/stills" --frames 7 10
blender -b --python-exit-code 2 -P "$S/render.py" -- \
  --blend "$BASE/Kagari_R2.blend" --out "$P/comparison" --views 03_standing_rear_45,05_running_side --frames 7 10
python "$S/proof.py" "$P" board
blender -b --python-exit-code 2 -P "$S/movie.py" -- \
  --blend "$OUT/KAGARI_CLOAK_V1_1.blend" --out "$P/loop-frames" --mode loop --workbench
blender -b --python-exit-code 2 -P "$S/movie.py" -- \
  --blend "$OUT/KAGARI_CLOAK_V1_1.blend" --out "$P/transition-frames" --mode transition --workbench
python "$S/proof.py" "$P" video
blender -b --python-exit-code 2 -P "$S/movie.py" -- \
  --blend "$OUT/KAGARI_CLOAK_V1_1.blend" --out "$P/transition-check" --mode transition --audit-only
```

Video uses 92 samples of one periodic authored Jog phase. The real-time preview
uses one in four, the slow preview uses all phases at the same output rate; both
replay ten full cycles. The 91-frame Blender transition is a controlled crossfade,
not a new gameplay action. In contrast, the Godot probe separately imports the
exact GLB and genuinely advances the timeline across 10 consecutive boundaries
per speed (1×/0.25×) and clip (Jog/Sprint). That native runtime test is headless,
not a Godot render or proof of physical input/playability on Windows.

QA queries evaluated triangles, not a visual guess; two-sided cloak geometry
under the original mantle/collar is intentional overlap at the attachment and
is counted separately. Generic root-motion variants, one-off activities, and
jump/punch clips are included; physically absent turn/dash clips cannot be
tested. Approximate side reference art cannot be put into an identical 3-D pose;
the two Blender columns alone use exact same pose, scale, lighting and camera.

See [VALIDATION.md](VALIDATION.md) for the verdict and remaining risks.
