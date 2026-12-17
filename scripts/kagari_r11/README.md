# Kagari R11 • expression, hood and hip satchel

**Open `godot_scratch/project.godot` and press F5.** Same 1920×1080
viewer, camera, clip controls and Motion Studio. No build, terminal or extra
download. After F5, import `output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`
in Blender if desired. This is an Asset Lab draft, not main B or ASH production.

## Visual review

![R10, R11 and Goal: front, same Blender Cycles studio](../../reports/kagari_r11/soft.jpg)
![R10, R11 and Goal: three quarters, same Blender Cycles studio](../../reports/kagari_r11/soft3.jpg)

Left: [R10](https://github.com/rua-den/ash-asset-lab/commit/3cc78063b67f0516a809285368ea3f56c80ecf93).
Center: this GLB. Right: owner's [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/)
artwork, not a render. Both models were re-imported into matching Blender
MCP sessions. The Cycles boards use the same camera, exposure, five lights,
90 samples and no denoising or retouching. **Not Godot screenshots.**
[Actual Godot Motion Studio](../../reports/kagari_r11/studio.jpg).

- Neutral arms-down comparison, not an animation change:
  [front](../../reports/kagari_r11/dress.jpg), [back](../../reports/kagari_r11/train.jpg).
- Same orthographic Workbench settings as R10 (Standard, textured,
  paint.sl, 1920×1080): [portrait](../../reports/kagari_r11/head.jpg),
  [¾](../../reports/kagari_r11/head3.jpg), [seams](../../reports/kagari_r11/seams.jpg),
  [idle](../../reports/kagari_r11/front.jpg), [rear](../../reports/kagari_r11/back.jpg),
  [sprint](../../reports/kagari_r11/running.jpg). The idle and sprint poses
  differ from the artwork.

| Same rubric as [R10](../kagari_r10/README.md), subjective | R11 | Estimate |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 24 + 24 + 19 + 19 + 9 | 95% |
| ¾: same order | 23 + 24 + 19 + 19 + 9 | 94% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19 + 17.5 + 13.5 + 9 + 11 + 11.5 + 11.5 | 93% |

**Face ~93.5 → 94.5%, whole ~92 → 93%. Neither is a measured match or a
97% sign-off.** The ear is still hidden. The hair at the jaw needs finer
waves, the cowl needs softer folds and the lower hood flares too far at
¾. The scarf is still too narrow where it meets the chin. Skin highlights,
the shoulder edge, leather tab, exposed elbow, boot gathers, rear crest
position and stride remain distinct from the drawings.

## Authorship and checks

Three Astra 6.3 Extra High sessions, each on an isolated, visible Blender
4.3.2 GUI via Blender MCP 2.6.7. Starting point: the exact R10 GLB.
- [Portrait](portrait.py) and [iris](gaze.py): opened the lids and reattached
  118 lash/brow roots. The left temple cards no longer form one solid mass.
  Kept the scar and skin maps. No ear was pulled through the hood.
- [Finishing](finishing.py): changed the hood opening, collar roll, compass
  points and fasteners. The old side pins floated above the outer shell.
  [Nearest surface check](../../reports/kagari_r11/proof.txt): the minimum
  signed offsets in mm went from +4.74/+2.33 to −2.02/−2.88. The rear of
  each stud now enters the cloth. An earlier shape with hair/linen contacts
  on Roll and one reversed lining triangle was rejected.
- [Satchel](pouch.py): flattened the flap and transferred at most 0.136
  weight between the two existing pelvis and thigh influences, preserving
  all sixteen upper anchors. Chose the balanced fit over a lower seated
  count that worsened other clips. [Original](../../reports/kagari_r10/reimport.json)
  vs [candidate](../../reports/kagari_r11/reimport.json), 658 sampled poses:
  hand/pouch 5→0, body/pouch 45→41 (4,298→3,532 triangle pairs), no new
  sampled contact frames. Sitting_Enter 16.5 body 107→63, hand 4→0.
  Some already-contacting side kick and roll frames have more pairs.
  Hip occlusion persists. Straps/body 46, metal/body 13 unchanged.
- [Additional probes](../../reports/kagari_r11/extra.json) and
  [97 sprint samples](../../reports/kagari_r11/sprint.json): no guarded
  hair/eyes, hair/outer hood or hair/linen hits; no train self-hits or free
  cloth hits against the upper layers. Root attachment contacts remain.
  Sampled contacts are not a count of visible glitches.
- [Indexed geometry](../../reports/kagari_r11/geometry.json): some areas
  shrink locally (minimum 0.214× on the bag, 0.337× on the lining); no
  newly degenerate rest triangles or turns over 90°. [Rig receipt](../../reports/kagari_r11/rig-lock.json):
  67,580 triangles, 22 meshes, 71 primitives, 65 joints, 53 clips and 13
  morphs. +1,216 B vs R10. All animation and shape tracks unchanged.
  [Legacy rig check](../../reports/kagari_r11/legacy-r11.json) still flags
  three non-joint mesh targets; the read-only R7 audit separately verifies
  all 69 as original morph weight channels.
- [Runtime log](../../reports/kagari_r11/runtime.txt): graphical Linux X11
  llvmpipe sandbox, all 53 clips listed, 8/8 Motion Studio controls. No
  Windows, frame-rate, or release claim.

## Optional authoring replay

Start on the exact R10 GLB, SHA-256
`6d8045c5cfb7900d9905ef937200f7a0f6d5eab6deb4003f0764f62355052070`.
In a clean empty Blender 4.3.2 GUI via Blender MCP, load [replay.py](replay.py)
and call `replay(source, folder, native)` with absolute paths to that GLB,
this script folder, and a new native GLB. Then, with NumPy available:

```sh
python -I scripts/kagari_r11/transfer.py R10.glb native.glb R11.glb
python -I scripts/kagari_r11/geometry.py R10.glb R11.glb geometry.json
```

[Transfer](transfer.py) verifies identical index order and UVs and restores
the original four leather groups that Blender exports as one shared
material. The R7/R8 read-only probes and R10 sprint check are unchanged.
For the studio comparison import the result in an empty GUI, mute tracks
and reset to neutral pose. Use [studio.py](studio.py) via MCP, with a
`shots` folder in the working directory: `studio('front', W=432, H=576,
samples=90)`, then `studio('threeq', angle=-39, W=432, H=576, samples=90)`.
Use `inspection_pose()` separately on the same neutral pose for the
arms-down view. [Pin probe](pins.py) operates on the neutral rest mesh.

Fresh GUI replay and F5 both matched SHA-256
`5750b411f96544867e67dd8160956877ec57727d15d8491ee0237bcd9b071577`.
