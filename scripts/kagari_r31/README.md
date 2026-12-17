# Kagari R31 · Eyes and lips

At [the R31 checkpoint](https://github.com/rua-den/ash-asset-lab/tree/e664a93855e2c83d1fc35f6c37134441c471bbf5), open `godot_scratch/project.godot`
and press **F5**. Select **Face** to inspect the model. The 1920×1080
sandbox and Motion Studio both load R31. The **Verified R31** label
shows the prefix `8a33c881`. Kagari B remains the accepted baseline on main.

For Blender, import the file assembled by F5 at
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. The exact runtime SHA-256 is
`8a33c8813ef0c7184da5f61983da4141376d7bcb67ddd04fc59f04e7c89eb0d4`.

[Eye and lip detail](../../reports/kagari_r31/eyes-lips.jpg) ·
[Front](../../reports/kagari_r31/face.jpg) ·
[Three-quarter](../../reports/kagari_r31/angle.jpg) ·
[Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png)

![R30, R31 and Goal from left to right](../../reports/kagari_r31/eyes-lips.jpg)

## Scope

The branch advances from [R28-V2](../kagari_r28_v2/README.md) through
the external R29 and R30 revisions, including their hair, clothing and
running cape changes. The last step from R30 adjusts the lid margins,
lashes, iris UVs, pupils, lip form and local material detail. The
[contours](../../reports/kagari_r31/contours.json) use a shared frontal
registration. The image-right eyelid guide is reflected to the other eye.
The [measurements](../../reports/kagari_r31/measurements.json) cover front
view line placement only. In the oblique view the outer lashes still look
darker and the lips more tightly closed than the reference. This is a draft.

## Checks

- [GLB validation](../../reports/kagari_r31/glb.json) reports 75,858 triangles,
  65 joints, 53 clips and embedded textures. The [R30 to R31 audit](../../reports/kagari_r31/rig-and-motion.json)
  records 563 sampled poses. Lash/globe triangle contacts increased from
  84 to 102. Skin/globe contacts vary with pose.
- The original joint-only validator flags both R28-V2 and R31 for the
  same three non-joint targets. They are valid morph-weight channels on
  K_Cape (53), K_Mantle (8) and K_Outfit (8). All 10,404 channels match
  R28-V2 by clip, target, path, interpolation, key times and values.
- [Godot 4.8 headless](../../reports/kagari_r31/godot-4.8.txt) verified the
  cold and upgraded cache, sandbox, Motion Studio import and playback at
  three time points per clip. A missing part prevented cache creation.
  Windows and Godot 4.7.2 were not tested for this checkpoint.

Run from the repository root with Godot on PATH.

```sh
godot --headless --path godot_scratch -- --verify-sandbox
godot --headless --path godot_scratch res://kagari_motion_studio.tscn -- --verify=bundle
godot --headless --path godot_scratch --script ../scripts/kagari_r31/verify.gd
python -I scripts/validate_glb.py output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb --embedded-textures
```

## Optional reproduction

F5 needs only the committed runtime inputs. To replay the final sculpt,
use the archived R30 GLB with Python 3.12 and the versions recorded in
[requirements.txt](requirements.txt). To regenerate the packed inputs,
use the R28-V2 cache from commit `0bf5385d20d4562b3b24ccf317a074b331b989ff`
and the exact R31 GLB. Both commands verify the input hashes.

```sh
python -I scripts/kagari_r31/sculpt.py output/Kagari-R30.glb output/kagari_r31/Kagari-R31.glb
python -I scripts/kagari_r31/pack.py output/Kagari-R28-V2.glb output/kagari_r31/Kagari-R31.glb output/kagari_r31/parts
```

The [range map](../../input/kagari_d_preview/kagari_r31.map) specifies
file, offset and byte count in output order. The loader reuses 15,466,272
bytes from existing inputs. It verifies the map and the final file before
promoting the temporary GLB. Keep the original Blender delivery outside Git.
