# Asset Lab interactive viewer

Pull the Asset Lab checkout, open `godot_scratch/project.godot` in Godot 4.7.2, and press **F5**. It opens the current **Kagari D** preview at **1920×1080** directly, with no CMD, ZIP or Blender build. For the historical V1/V2 comparison, open `godot_scratch/main.tscn` in the editor and press **F6**. Both are local inspection sandboxes, not ASH REQUIEM combat.

The V2 slot auto-loads only `output/kagari_v2/kagari_v2.glb`; the V1 slot uses its separate historical path below. It never auto-loads the historical Goal V1 path. Open V2 also rejects files outside the frozen V2 topology/material contract (39,643 triangles, 18 named materials, 65 bones, 45 clips). Known SHA-256 values identify the original and verified rebuild; a matching contract with a different SHA is explicitly unverified, not visual approval.

Prefer the original verified delivery. If it is stored elsewhere, select it via Open V2 or copy it to the dedicated V2 path. If unavailable, run ` .\scripts\kagari\build_kagari_v2.ps1` from the repo root. This builds into a new local directory, validates the GLB/rig and copies only the passing candidate to the viewer path. It refuses to overwrite an existing dedicated V2 GLB. Preserve the original delivery separately. The frozen V2 export is not tracked in Git.

## Kagari D: default F5 preview

For the exact shoulder/leg test candidate:

1. Pull the Asset Lab checkout. The model parts and manifest are bundled in [`input/kagari_d_preview/`](../input/kagari_d_preview/README.md); no separate ZIP or Blender build is needed. On first launch Godot joins the parts to the exact GLB in ignored `output/kagari_d_preview/`; the viewer checks the GLB and manifest SHA-256 before playback.
2. Press **F5** from the Godot editor. If the editor embeds the game in a smaller panel, open it in a separate game window to see the Full HD view at native size. The old CMD remains a compatibility shortcut, not a requirement.
3. Pick any of the eight clips from the dropdown or press **1–8**. **Space** plays/pauses, **S** switches 1×/0.5×, **R** replays, and **C** cycles camera views. The slider scrubs and pauses. Pick **08 Bow fire** to see the same preview bow, string, arrow and release as the proof scene.

No additional install beyond Godot 4.7.2 or network access is needed once the two files are local. For Linux, use this from the repo root on a graphical desktop:
```bash
godot --rendering-method gl_compatibility --resolution 1280x720 --audio-driver Dummy \
  --path "$PWD/godot_scratch" --script "$PWD/scripts/kagari_d_preview/preview.gd"
```

The GLB is **built from Asset Lab source**: the Blender build and graft recipe for exact D is in [Kagari D validation](../scripts/kagari_fit_v4/README.md). The exact historical K inputs needed to regenerate D remain external. The launcher joins the bundled bytes; it does not rebuild the model. The bow and sword are scratch-scene visual props, not objects in the GLB. D is a local-test preview only: bow timing/pose still needs an art pass, shoulder contact is unresolved, and nothing is installed in ASH REQUIEM. The Windows editor path has not been physically tested.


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

On Windows, open the historical `main.tscn` (F6) with the original V2 file. Confirm the checksum label, 65 bones and 45 clips; test WASD, Shift, Space, R, F, camera presets, all-clip dropdown, pause and speed. Also run the automated V2 harness with its original arguments. Runtime verification of this viewer is pending on a Godot-equipped machine.

## A/B historical comparison

Default Compare displays V1 (left) and V2 (right) at identical orthographic scale, camera direction, lighting and synchronized clip starts. Use V1 only / V2 only for individual inspection. Movement, pause and speed apply to both. FPS is the combined scene, not a per-model benchmark.

Build V1 from exactly commit `378a09947a344c5405485cb4878f6a25956b2af0` with `.\\scripts\\kagari\\build_kagari_v1.ps1`. This creates a detached temporary worktree and leaves current main and V2 untouched. It validates 29,475 triangles, 25 primitives, 65 bones, 45 animations and writes a local receipt. V1 loads only from `output/kagari_v1_378a099/kagari_v1.glb` or Open V1; 31,890-triangle later V1 builds are rejected. The original V1 GLB is not tracked; a historical-source rebuild is not proof of byte-identical delivery. V1 uses 11 distinct material names (12 GLB entries) as recorded at the pinned commit. V2 remains the frozen baseline until the owner decides otherwise.

## Preview handoff checklist

For future shared preview revisions, keep the exact model and its manifest available from the same repo checkout, wire the active revision to project F5, and run a fresh-checkout Godot smoke without launching a CMD or supplying asset paths. Do not route the historical F6 comparator to a new asset implicitly.
