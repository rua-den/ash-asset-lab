# Kagari R34 • Cape profiles

Open [compare.html](../../reports/kagari_r34/compare.html) from the local
checkout. It starts at **07**. Use the opacity slider to overlay Goal V1.2,
the wheel to zoom and drag to pan. Each row below uses the same camera,
pose and lighting for R33 and R34.

| Side | Standing | Sprint | Source column |
| --- | --- | --- | --- |
| [Scar side](../../reports/kagari_r34/profiles.webp) | 07 | 15 | Left |
| [Other side](../../reports/kagari_r34/reverse.webp) | 11 | 19 | Right |

![R33, R34 and Goal. Standing above, sprint below.](../../reports/kagari_r34/profiles.webp)

## Test in Godot

Open `godot_scratch/project.godot` and press **F5**. The viewer assembles
the [pinned GLB](../../input/kagari_d_preview/README.md) from the checkout
and replaces a stale cache automatically. Use **-90°** or **+90°** for
level orthographic views relative to the character, then **Sprint** and
**Pause** to check heel clearance. **Full** returns to perspective.
The live idle clip plants one foot behind the other. The inspection
scene uses a separate arms-down pose for the standing sheet.

## What changed since [R33](https://github.com/rua-den/ash-asset-lab/commit/ae625e615fed5716cd6a032d43a12fe3ee9f2dd0)

Only the long cape mesh changed. Its standing folds hang closer to the
calf, with a rolled hem beside the boot cuff. A separate stride corrective
makes room for the rear leg. The sprint folds fan out behind the elbow
and fall toward the trailing thigh. The sleeve has extra clearance in
`PickUp_Table`. Each cape animation sample retains the original nine
weights and gains one value for `R34_StrideRoom`. The skeleton, bone
animation, face, hood, short mantle, outfit, skinning and textures are
unchanged.

The [standing](../../docs/art/characters/kagari/reference-v1.2/01_Standing/03_Profiles.png)
and [running](../../docs/art/characters/kagari/reference-v1.2/02_Running/03_Profiles.png)
studies have independent poses. Both running profiles use frame 8 of
`Sprint_Loop`. The arm swing, foot contact, upper mantle silhouette and
individual fabric folds still differ from the illustrations. The four
profile cameras have new framing. The other 16 retain the prior framing.

## Blender 5.x

After F5, run this command from the repository root.

```sh
blender --background --factory-startup --python-exit-code 1 --python scripts/kagari_r34/build_review.py
```

Open `output/kagari_r34/Kagari_R34.blend`. The builder starts on frame 7
and refuses to overwrite an existing scene. The timeline has 20 cameras
and 18 packed guides. Frames 3 and 4 have no equivalent portrait artwork.
Adjust **Camera Data → Background Images → Opacity** to compare the
silhouettes. F12 renders only the model. The original clips remain in
the NLA. Use `output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb` for playback.

## Checks

[GLB validation](../../reports/kagari_r34/glb.json) ·
[Blender and Godot checks](../../reports/kagari_r34/checks.json)

```sh
godot --headless --path godot_scratch -- --verify-sandbox
godot --headless --path godot_scratch res://kagari_motion_studio.tscn -- --verify=bundle
godot --headless --path godot_scratch --script ../scripts/kagari_r34/verify.gd
python -I scripts/validate_glb.py output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb --embedded-textures
blender --background --factory-startup --python-exit-code 1 --python scripts/kagari_r34/check_cape.py
```

The Blender test checks 1,927 integer frames at 24 fps against boots,
boot welts, gloves and outfit. It also checks nonadjacent cape triangles
across 195 frames of A_TPose, idle, walk, forward jog and sprint. This
leaves subframes, crossfades and other mesh pairs untested.

To reproduce the edit, assemble the R33 GLB in a separate checkout of
the parent revision and copy it to `output/Kagari_R33.glb` here.
Use Python with bpy 5.3.1 and NumPy. These optional steps leave the
viewer inputs untouched.

```sh
python -I scripts/kagari_r34/drape.py output/Kagari_R33.glb output/kagari_r34/replay.glb
python -I scripts/kagari_r34/pack.py output/kagari_r34/replay.glb output/kagari_r34/parts
```
