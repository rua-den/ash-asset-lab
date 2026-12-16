# Kagari R15 • a moving collar and fitted leather

**Open `godot_scratch/project.godot` and press F5.** No setup script,
build or extra download. The 1920×1080 controls and Motion Studio are
unchanged. To inspect the same model in Blender after F5, import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. This draft affects
Asset Lab only. Neither main B nor ASH production was changed.

## What changed

![Actual full-body GLBs in the same studio, followed by the owner's artwork](../../reports/kagari_r15/full.jpg)
![Portrait, front](../../reports/kagari_r15/soft.jpg)
![Portrait, 39 degrees](../../reports/kagari_r15/soft3.jpg)

Left: [R14](https://github.com/rua-den/ash-asset-lab/commit/98c4958aa1f9664f0687adebcff69c7621a03007).
Center: this runtime GLB. Right: [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/),
the owner's artwork, **not a render**. Actual GLBs were re-imported
through Blender MCP. Each pair uses the same camera and light rig,
without denoising or retouching. The arms-down [inspection pose](studio.py)
is a diagnostic view, not a new animation. [Full-body lighting](full_studio.py)
uses six lights and 42 samples; [portrait](studio.py) uses five lights
and 90 samples. The artwork has a different pose and perspective.

- [Motion Studio in Godot](../../reports/kagari_r15/studio.jpg). Actual
  runtime Godot 4.8, Linux/X11, software GL. The viewer's static 4.7.2
  label is not an engine probe.
- Matched Workbench: [front](../../reports/kagari_r15/dress.jpg),
  [rear](../../reports/kagari_r15/train.jpg),
  [head](../../reports/kagari_r15/head.jpg),
  [¾](../../reports/kagari_r15/head3.jpg),
  [seams](../../reports/kagari_r15/seams.jpg),
  [idle](../../reports/kagari_r15/front.jpg),
  [back](../../reports/kagari_r15/back.jpg),
  [sprint](../../reports/kagari_r15/running.jpg).
- R14 above R15: [five neck checks in motion](../../reports/kagari_r15/movement.jpg)
  and [boot, belt and satchel details](../../reports/kagari_r15/leather.jpg).

| Same subjective rubric as R14 | R15 | Estimate |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 24 + 24.5 + 19.5 + 19.5 + 9 | 96.5% |
| ¾: same order | 24 + 24.5 + 19.5 + 19.5 + 9 | 96.5% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19.25 + 17.5 + 14.5 + 9.5 + 11.5 + 12.25 + 11.75 | 96.25% |

**Face ~96.5%; whole ~96%. Not a 97% sign-off.** The rounding is
only for tracking the art direction. The mouth still looks softer and
more parted than the reference. The cuff is thick, the fingers are
straight in the inspection pose and the natural creasing at the ankle
is limited. The shoulders could hang lower, the boot front flatter
and the waist darker. No statistical likeness or acceptance claim.

## Why this cut

Three Astra 6.3 Extra High sessions, each using an isolated, visible
Blender 4.3.2 GUI via Blender MCP 2.6.7. All edits, integration and
authoring replay were via MCP. Background Blender only re-imported and
tested existing files.

1. Face: [shape](alar.py) the nostril sill and lower lid, re-seat
   the lower roots and [blend](finish.py) their pigment and relief.
   Max face shift 1.171 mm. Decoded color changes 43,768 texels, normal
   changes 2,346, all within the protected portrait mask. The R14 hand
   tint in the shared atlas survives.
2. Outfit: [work the leather](leather.py) and [fit the boots and
   buckle](shape.py). The tongue is laced, folds break up the ankle and
   the toe and heel taper. Buckle trial C increased contact in three
   Pistol_Aim_Down samples; D leaves its body-facing side fixed.
3. Orchestration: [reshape the hood and moving cowl](arc.py). A
   projected fold turned triangles over and worsened contact in a bow
   clip. The next round cleared turns but still caught hair in swimming.
   C grades the upper cowl and linen toward the **existing** Head joint
   (peak extra influence 0.80 and 0.78 respectively), preserving the
   relative mix of the other weights. All other skin influences agree
   within tolerance. Raised return, darker dyed mantle, linen and
   metal, and a more rounded hood. No new joints, clips, topology,
   texture slots or animation tracks.

## What the checks cover

- [Geometry](../../reports/kagari_r15/geometry.json): no new collapsed
  triangles or turns past 90°. The narrowest relative outer-hood area
  is 33.4% of its old area. This is a rest-shape check.
- [Neck probe](trim.py), [R14](../../reports/kagari_r15/trim-r14.json),
  [R15](../../reports/kagari_r15/trim.json) and [per-pair comparison](../../reports/kagari_r15/trim-counts.txt):
  of 658 samples, upper cowl/hair 21 → 0 poses, cowl/face 3 → 0,
  bib/face 4 → 0; both lip pairs stay clear. Sleeve/body stays
  654 poses / 38,641 triangle pairs, including hidden attachment surfaces.
- [Denser neck probe](subframes.py), 3,616 sampled poses per GLB:
  every integer frame of all 53 clips plus three phase landmarks, with
  quarter-frame sampling in selected motion clips. [R14](../../reports/kagari_r15/dense-r14.json)
  has 177 cowl/hair, 45 cowl/face and 21 bib/face samples;
  [R15](../../reports/kagari_r15/dense.json) has zero across the five
  checked pairs. Not an all-surface or all-time guarantee.
- [Leather probe](leather_check.py), [R14](../../reports/kagari_r15/leather-r14.json),
  [R15](../../reports/kagari_r15/leather.json) and [counts](../../reports/kagari_r15/leather-counts.txt):
  unchanged across all 16 pairs in 658 samples. No free cape contact
  with boots or satchel with gloves. Boot/body 188 poses, boot/skin 6,
  welt/body 145, boot/welt 658 and belt/body 106 include deliberately
  joined surfaces. Intersections alone do not identify visible defects.
- [Fresh import](../../reports/kagari_r15/reimport.json),
  [hair/linen](../../reports/kagari_r15/extra.json),
  [sprint](../../reports/kagari_r15/sprint.json). No guarded eye/hair,
  outer hood/hair or linen/hair contacts. No free train collision or
  non-adjacent self-intersection across 97 sprint samples. The 149
  attachment pairs are not counted as free cloth. Bag/body 41 poses,
  straps/body 46 and hardware/body 13 remain.
- [Rig](../../reports/kagari_r15/rig-lock.json) and
  [embedded GLB](../../reports/kagari_r15/embedded.json): 102,246,076 bytes
  (+352,936 vs R14), 69,542 triangles, 22 meshes, 71 primitives,
  65 joints, 53 clips and 13 morphs. The [legacy check](../../reports/kagari_r15/legacy-r15.json)
  still flags three non-joint targets. The R7 channel audit separately
  verifies the original 69 non-joint weight channels.
- [Godot and replay logs](../../reports/kagari_r15/runtime.txt):
  53 clips, 8/8 Studio controls and exact reconstructed SHA. No Windows,
  hardware FPS, production integration or release claim.

## Optional authoring replay

Start on the exact R14 GLB, SHA-256
`d83b752cd30070cc50edf8153fa97d22a40aabe29dd5f7d18fb325a54d973c95`.
In a fresh empty Blender 4.3.2 GUI via Blender MCP load [replay.py](replay.py)
and call `replay(source, folder, native)` with absolute paths to that GLB,
this script folder and a new native GLB. Then with NumPy available:

```sh
python -I scripts/kagari_r15/transfer.py R14.glb native.glb R15.glb
python -I scripts/kagari_r15/geometry.py R14.glb R15.glb geometry.json
```

[Transfer](transfer.py) keeps the first 78,875,016 BIN bytes, morphs
and animation accessors intact, checks corner correspondence on the
merged boot material and remaps joint indices by name. Fourteen image
payloads replace existing slots. [Portrait proof](../../reports/kagari_r15/proof.txt)
and [full body](../../reports/kagari_r15/full.txt) record both input hashes.
Fresh GUI replay and F5 both matched SHA-256
`ecd6334f9c86834e480f7ea7a1f1417d22661a6ef53c4a2440bae45ca4bd9095`.
