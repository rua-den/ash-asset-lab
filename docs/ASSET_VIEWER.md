# Asset Lab interactive viewer

Open `godot_scratch/project.godot` in Godot 4.7.2 and press F5 with no custom run arguments. The scene is a local inspection sandbox, not ASH REQUIEM combat.

The viewer loads the first existing GLB in:
- `output/kagari_v2/kagari_v2.glb`
- `output/kagari_v2/kagari_goal_v1.glb`
- `output/kagari_goal_v1/kagari_goal_v1.glb`

Prefer the original verified V2 delivery (SHA-256 in the movement handoff). If it is stored elsewhere, select it via Open GLB. The viewer identifies the known original/rebuild checksums and clearly labels other files as unverified, including older models. No GLB is tracked in Git. If no local file exists, run ` .\\scripts\\kagari\\run_all.ps1` from the repository root with Blender installed, or copy the original V2 delivery to the first path. Preserve the original delivery separately before rebuilding.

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
