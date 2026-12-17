# Kagari R33 · Portrait review

Open `godot_scratch/project.godot`, press **F5** and select **Face**.
Look for **Verified R33 · 7ca785b4**. The sandbox and Motion Studio both
assemble the same GLB, replacing a cached R32 automatically. Keep the
[viewer inputs](../../input/kagari_d_preview/README.md) together.

Open [compare.html](../../reports/kagari_r33/compare.html) in a browser
from the local checkout. Use **←** and **→** to step through 20 matched
views of R32 and R33. Zoom with the wheel and drag to pan across all panels.
The opacity slider layers the reference over R33. **Goal V1 gốc** opens
the full original design.

![Kagari R33 front and scar-side portraits](../../reports/kagari_r33/portrait.webp)

## Changes from [R32](https://github.com/rua-den/ash-asset-lab/commit/fde318cff5d9f6aa20f7391d5c73d457ddf65b01)

The changes follow the [face and hood study](../../docs/art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png).
They separate 18 fringe locks above the brows, reshape the hood opening,
move the piping and lining with the outer cloth, and settle the cowl folds
and stitches behind the clasp. The hood uses the full area of two new
1536 × 1536 twill maps. The rig, animation data, skin weights, triangle
indices and morph deltas are unchanged. The side locks, the thickness of
the hood edge and the folds next to the clasp still differ from the study.

## Blender 5.x

After F5, import `output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb` or
build the local inspection scene from the repository root.

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/kagari_r33/build_review.py
```

Open `output/kagari_r33/Kagari_R33.blend`. The builder refuses to overwrite
an existing review scene. Switch frames on the timeline and use Numpad 0.
Enable overlays and adjust **Camera Data → Background Images → Opacity**.
F12 renders the model without the reference layer.

| Frames | View | Goal images |
| --- | --- | --- |
| 1–2 | Front and scar-side three-quarter portraits | 2 |
| 3–4 | Reverse three-quarter and profile portraits | No matching close-ups |
| 5–12 | Standing turnaround | 8 |
| 13–20 | One Sprint_Loop pose from eight directions | 8 |

Both revisions use the same studio lighting and camera calibration. The
running studies show slightly different stride phases. Use the GLB for
playback. The four extra review actions in the scene drive the character poses
and shape keys for inspection.

## Verification

[GLB report](../../reports/kagari_r33/glb.json) ·
[Runtime, comparison and Blender checks](../../reports/kagari_r33/checks.json)

```sh
godot --headless --path godot_scratch -- --verify-sandbox
godot --headless --path godot_scratch res://kagari_motion_studio.tscn -- --verify=bundle
godot --headless --path godot_scratch --script ../scripts/kagari_r33/verify.gd
python -I scripts/validate_glb.py output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb --embedded-textures
```

## Optional sculpt replay

F5 needs only the checkout and Godot. To replay the sculpt, obtain the
verified R32 GLB from the parent checkpoint in a separate checkout. The
tested Linux environment used Python 3.13.5, bpy 5.3.1, NumPy 2.2.4,
SciPy 1.15.3 and Pillow 11.1.0. The packer checks both revisions and
reconstructs the result from its byte ranges before writing the new map.

```sh
python -I scripts/kagari_r33/sculpt.py output/Kagari_R32.glb output/kagari_r33/replay.glb
python -I scripts/kagari_r33/pack.py output/kagari_r33/replay.glb output/kagari_r33/parts
```
