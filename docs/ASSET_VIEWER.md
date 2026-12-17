# Asset Lab interactive viewer

> F5 opens [Kagari R34](../scripts/kagari_r34/README.md). Select [R34 Motion v1.0](KAGARI_R34_MOTION.md) for nine attacks. Esc returns to the sandbox.

Open `godot_scratch/project.godot` in Godot 4.7.2 and press **F5**. The
original viewer opens at **1920×1080** with **Kagari R34**, the only active
baseline. No CMD, ZIP, Blender build or old candidate is required. Use a
separate game window if the embedded editor panel shrinks the image.

The checked-in [runtime parts](../input/kagari_d_preview/README.md) assemble
one verified GLB in the local cache. **D only** is the legacy viewer label for
the single active model. **Shadows** start off. Use **1–8** for the additional
motion previews (**8** is Bow). **Motion studio** opens the alternate timeline
with scrubbing and scratch weapon props; **1–8** select, **Space** pauses,
**S** changes speed, **R** replays and **C** changes camera. F5 returns to the
interactive viewer. Historical comparison controls require an explicitly
supplied old asset and are not part of starting a new edit.
See the [handoff](KAGARI_CODEX_HANDOFF.md) for Blender and Git history.

## Controls
- WASD or arrow keys: walk around the stage; Shift: sprint.
- Space: sandbox jump using the existing Jump_Start, Jump_Loop and Jump_Land clips.
- R: roll; F: attack. These are animation previews, not combat implementations.
- Left mouse drag: orbit; wheel: zoom.
- Full, Face and Iso: camera presets.
- Select any imported clip in the dropdown or use quick buttons; Free move resumes locomotion.
- Pause and animation speed affect the preview only. FPS, mesh triangles, named materials, bone count and clip count are live/loaded metrics.

The movement and jump displacement are viewer-only. There is no game combat, physics collision, weapon equip or production root-motion implementation. Model geometry, materials, skeleton and authored animation keys are not edited or exported. In-memory clip looping is for inspection only.

## Preview FPS
In the D sandbox, the same Sprint clip and camera at 1920×1080 measured frame-time p50 **54–62 ms** with shadows on and **27–30 ms** off; p95 **74–81 ms** on and **36–44 ms** off. Each setting ran twice, 36 frames after a 12-frame warm-up per run, on Godot 4.7.2 Linux/X11 with llvmpipe (software rendering). This is a comparison within the new viewer, not an RTX or Windows measurement. Timing is available via `-- --verify-sandbox --bench-sandbox` on a graphical backend.

## Existing automated harness

CLI invocations with `--glb=...` and `--out=...` still enter the original validator; use `--profile=v2` for the frozen material profile. Additional walk, cast and hit screenshots are ported from the Hybrid experiment; its asset, morph-specific checks and rejected face are not merged. The Goal V1 branch is already in main. The V3 and polish branches contain rejected/superseded appearance work and are not merged. No changes to ASH REQUIEM.

## Verification

On Windows, open the historical `main.tscn` (F6) with the original V2 file. Confirm the checksum label, 65 bones and 45 clips; test WASD, Shift, Space, R, F, camera presets, all-clip dropdown, pause and speed. Also run the automated V2 harness with its original arguments. Runtime verification of this viewer is pending on a Godot-equipped machine.

## A/B historical comparison

In the historical viewer, Compare displays V1 (left) and V2 (right) at identical orthographic scale, camera direction, lighting and synchronized clip starts. Use V1 only / V2 only for individual inspection. Movement, pause and speed apply to both. FPS is the combined scene, not a per-model benchmark.

Build V1 from exactly commit `378a09947a344c5405485cb4878f6a25956b2af0` with `.\\scripts\\kagari\\build_kagari_v1.ps1`. This creates a detached temporary worktree and leaves current main and V2 untouched. It validates 29,475 triangles, 25 primitives, 65 bones, 45 animations and writes a local receipt. V1 loads only from `output/kagari_v1_378a099/kagari_v1.glb` or Open V1; 31,890-triangle later V1 builds are rejected. The original V1 GLB is not tracked; a historical-source rebuild is not proof of byte-identical delivery. V1 uses 11 distinct material names (12 GLB entries) as recorded at the pinned commit. V2 remains the frozen baseline until the owner decides otherwise.

## Preview handoff checklist

For future shared preview revisions, keep the exact model and its manifest available from the same repo checkout, wire the active revision to project F5, and run a fresh-checkout Godot smoke without launching a CMD or supplying asset paths. Do not route the historical F6 comparator to a new asset implicitly.
