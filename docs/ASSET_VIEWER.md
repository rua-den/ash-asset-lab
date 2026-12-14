# Asset Lab interactive viewer

Open `godot_scratch/project.godot` in Godot 4.7.2 and press F5 with no custom run arguments. The scene is a local inspection sandbox, not ASH REQUIEM combat.

The V2 slot auto-loads only `output/kagari_v2/kagari_v2.glb`; the V1 slot uses its separate historical path below. It never auto-loads the historical Goal V1 path. Open V2 also rejects files outside the frozen V2 topology/material contract (39,643 triangles, 18 named materials, 65 bones, 45 clips). Known SHA-256 values identify the original and verified rebuild; a matching contract with a different SHA is explicitly unverified, not visual approval.

Prefer the original verified delivery. If it is stored elsewhere, select it via Open V2 or copy it to the dedicated V2 path. If unavailable, run ` .\scripts\kagari\build_kagari_v2.ps1` from the repo root. This builds into a new local directory, validates the GLB/rig and copies only the passing candidate to the viewer path. It refuses to overwrite an existing dedicated V2 GLB. Preserve the original delivery separately. No GLB is tracked in Git.

## Controls
- WASD or arrow keys: walk around the stage; Shift: sprint.
- Space: sandbox jump using the existing Jump_Start, Jump_Loop and Jump_Land clips.
- R: roll; F: attack. These are animation previews, not combat implementations.
- Left mouse drag: orbit; wheel: zoom.
- Full, Face and Iso: camera presets.
- Select any imported clip in the dropdown or use quick buttons; Free move resumes locomotion.
- Pause and animation speed affect the preview only. FPS, mesh triangles, named materials, bone count and clip count are live/loaded metrics.

The movement and jump displacement are viewer-only. There is no game combat, physics collision, weapon equip or production root-motion implementation. Model geometry, materials, skeleton and authored animation keys are not edited or exported. In-memory clip looping is for inspection only.

## Existing automated harness

CLI invocations with `--glb=...` and `--out=...` still enter the original validator; use `--profile=v2` for the frozen material profile. Additional walk, cast and hit screenshots are ported from the Hybrid experiment; its asset, morph-specific checks and rejected face are not merged. The Goal V1 branch is already in main. The V3 and polish branches contain rejected/superseded appearance work and are not merged. No changes to ASH REQUIEM.

## Verification

On Windows, run the viewer with the original V2 file. Confirm the checksum label, 65 bones and 45 clips; test WASD, Shift, Space, R, F, camera presets, all-clip dropdown, pause and speed. Also run the automated V2 harness with its original arguments. Runtime verification of this viewer is pending on a Godot-equipped machine.

## A/B historical comparison

Default Compare displays V1 (left) and V2 (right) at identical orthographic scale, camera direction, lighting and synchronized clip starts. Use V1 only / V2 only for individual inspection. Movement, pause and speed apply to both. FPS is the combined scene, not a per-model benchmark.

Build V1 from exactly commit `378a09947a344c5405485cb4878f6a25956b2af0` with `.\\scripts\\kagari\\build_kagari_v1.ps1`. This creates a detached temporary worktree and leaves current main and V2 untouched. It validates 29,475 triangles, 25 primitives, 65 bones, 45 animations and writes a local receipt. V1 loads only from `output/kagari_v1_378a099/kagari_v1.glb` or Open V1; 31,890-triangle later V1 builds are rejected. The original V1 GLB is not tracked; a historical-source rebuild is not proof of byte-identical delivery. V1 uses 11 distinct material names (12 GLB entries) as recorded at the pinned commit. V2 remains the frozen baseline until the owner decides otherwise.
