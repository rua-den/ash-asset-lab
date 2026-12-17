# Kagari R32 · Goal review

Open `godot_scratch/project.godot` on `work/kagari-viewport-face-review` and
press **F5**. Select **Face** and look for **Verified R32 · f43ec698**.
The sandbox and Motion Studio use the same full-resolution GLB. A stale R31
cache is replaced automatically. Keep the entire checkout together.

![Kagari R32 in front and three-quarter views](../../reports/kagari_r32/portrait.webp)

The edit starts from [R31 at e664a938](https://github.com/rua-den/ash-asset-lab/tree/e664a93855e2c83d1fc35f6c37134441c471bbf5).
It changes the facial profile, eyelids and brows, skin and iris detail, fringe,
hood pins, clasp, woven fabrics and cape silhouette. Compare the bangs, hood
edge and collar folds with [Goal V1 and the V1.2 studies](../../docs/art/characters/kagari/reference-v1.2/README.md).
Those details still differ from the illustrations. This branch is for review.

## Blender 5.x

F5 writes `output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. Import that file
directly or run the following command from the repository root after F5 to
generate the complete camera setup. It uses Blender's bundled Python and NumPy.

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/kagari_r32/build_review.py
```

Open `output/kagari_r32/Kagari_R32.blend`. Move an existing scene aside before
rebuilding. The script preserves existing work by refusing to overwrite it.

| Timeline frames | Camera views | Goal overlays |
| --- | --- | --- |
| 1–2 | Front and scar-side three-quarter portraits | 2 |
| 3–4 | Opposite three-quarter portrait and profile | No matching close-ups |
| 5–12 | Standing turnaround | 8 |
| 13–20 | Same Sprint_Loop pose from eight angles | 8 |

Use Numpad 0 for camera view. Enable viewport overlays and adjust **Camera Data
→ Background Images → Opacity**. The 18 guides only appear in the viewport.
F12 renders the mesh under studio lights. The four review actions control pose
and shape keys for these views. Use the original GLB for game import.

## Verification

[GLB validation](../../reports/kagari_r32/glb.json) ·
[Runtime and Blender checks](../../reports/kagari_r32/checks.json)

```sh
godot --headless --path godot_scratch -- --verify-sandbox
godot --headless --path godot_scratch res://kagari_motion_studio.tscn -- --verify=bundle
godot --headless --path godot_scratch --script ../scripts/kagari_r32/verify.gd
python -I scripts/validate_glb.py output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb --embedded-textures
```

## Optional authoring replay

The viewer needs no Python setup. For the sculpt replay use the exact R31
GLB from the linked checkpoint in a separate checkout. The verified Linux
environment used Python 3.13.5 with bpy 5.3.1, NumPy 2.2.4, SciPy 1.15.3
and Pillow 11.1.0. The packer accepts only the exact full-resolution R32
checksum in the [bundle notes](../../input/kagari_d_preview/README.md).

```sh
python -I scripts/kagari_r32/sculpt.py output/Kagari_R31.glb output/kagari_r32/replay.glb
python -I scripts/kagari_r32/pack.py output/kagari_r32/replay.glb output/kagari_r32/parts
```
