# Asset Lab interactive viewer

Open `godot_scratch/project.godot` in Godot 4.7.2 and press F5 with no custom run arguments. The scene is a local inspection sandbox, not ASH REQUIEM combat.

The viewer auto-loads only `output/kagari_v2/kagari_v2.glb`. It never auto-loads the historical Goal V1 path. Open GLB also rejects files outside the frozen V2 topology/material contract (39,643 triangles, 18 named materials, 65 bones, 45 clips). Known SHA-256 values identify the original and verified rebuild; a matching contract with a different SHA is explicitly unverified, not visual approval.

Prefer the original verified delivery. If it is stored elsewhere, select it via Open GLB or copy it to the dedicated V2 path. If unavailable, run ` .\scripts\kagari\build_kagari_v2.ps1` from the repo root. This builds into a new local directory, validates the GLB/rig and copies only the passing candidate to the viewer path. It refuses to overwrite an existing dedicated V2 GLB. Preserve the original delivery separately. No GLB is tracked in Git.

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
