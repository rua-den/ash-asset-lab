# Kagari R12 • portrait, collar and leatherwork

**Open `godot_scratch/project.godot` and press F5.** Same 1920×1080
viewer, camera, clip controls and Motion Studio. No build, terminal or extra
download. After F5, Blender can import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. This is an Asset Lab
draft, not main B or ASH production.

## What to look at

![R11, R12 and owner Goal: exact GLBs in the same Cycles studio, front](../../reports/kagari_r12/soft.jpg)
![R11, R12 and owner Goal: same studio, three quarters](../../reports/kagari_r12/soft3.jpg)
![Front inspection, full body](../../reports/kagari_r12/dress.jpg)

Left: [R11](https://github.com/rua-den/ash-asset-lab/commit/4d012ee3cd2de9ec1a521a8e59843fba603c3630).
Center: this GLB. Right: [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/),
the owner's artwork, not a render. MCP re-imports use matching Blender
Cycles five-light setups, 90 samples, no denoising or retouching. The
full-body comparison is a neutral diagnostic pose, not a new animation.

- [Actual Godot Motion Studio](../../reports/kagari_r12/studio.jpg). Runtime
  is 4.8 on Linux X11/llvmpipe; the viewer's static 4.7.2 label isn't a version probe.
- Same Workbench settings as R11 (1920×1080, Standard, textured, paint.sl):
  [rear](../../reports/kagari_r12/train.jpg), [portrait](../../reports/kagari_r12/head.jpg),
  [¾](../../reports/kagari_r12/head3.jpg), [seams](../../reports/kagari_r12/seams.jpg),
  [idle](../../reports/kagari_r12/front.jpg), [back](../../reports/kagari_r12/back.jpg),
  [sprint](../../reports/kagari_r12/running.jpg). The idle and sprint poses
  differ from the artwork.

| Same subjective rubric as R11 | R12 | Estimate |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 24 + 24 + 19 + 19.5 + 9 | 95.5% |
| ¾: same order | 23 + 24 + 19 + 19.5 + 9 | 94.5% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19 + 17.5 + 14 + 9.5 + 11 + 12 + 11.5 | 94.5% |

**Face ~94.5 → 95%, whole ~93 → 94.5%. Neither is a measured match
or a 97% sign-off.** The specialist judged the isolated portrait 95% front
and 94% at ¾ before collar integration. The eyes are still narrower, the
jaw more angular, the ear concealed and the hair less feathered than the
Goal. The hood return flares at ¾ and the cloth has more sheen. Shoulder
height, finger spacing, rear crest and stride still differ.

## Source and checks

Three Astra 6.3 Extra High sessions, each on a separate visible Blender
4.3.2 GUI via Blender MCP 2.6.7. Art edits and integration were performed
via MCP. The read-only packaged-GLB probes use Blender in background mode.

- Face: [shape](portrait.py), [eyes and pigment](gaze.py), [bridge](bridge.py),
  [skin](finish_skin.py). Dark amber irises, a rounder nasal transition, a
  clearer healed scar and lower-lid shading. An unstable geometric eyelid
  trial was discarded. No eyebrow, hair or eyeball sculpt in the final.
- Outfit: [Cordovan A](cordovan.py) uses a new 1,073,008-byte shared set for
  the boots, welts and belt only. The old atlas stays on the satchel. A
  sculpt trial was rejected because it increased existing intersections.
- [Orchestrator](finishing.py): rolled collar lip and stitches, a broader
  turned linen opening, riveted tab through the overlap and continuous
  forearm winding. The elbow break is a material and normal transition,
  not exposed body geometry. A first sleeve reshape caused dark bleed and
  two triangle turns; the final preserves all sleeve positions.
- [Geometry](../../reports/kagari_r12/geometry.json) compares indexed
  triangle corners and weights, with the new seam faces checked separately:
  732 added, none newly degenerate, no old triangles turned past 90°;
  original joint influences preserved to float tolerance. The new
  folded lip follows the existing head on tucked rolls. [Trim probe](trim.py)
  covers 658 poses; [R11](../../reports/kagari_r12/trim-r11.json) versus
  [R12](../../reports/kagari_r12/trim.json). The new lip started at 4 hair
  and 2 jaw contacts by pose in Roll and now has zero. The earlier
  cowl still makes contact with hair in 21 poses and jaw in 3; linen/jaw
  drops from 5 to 4. Existing sleeve/body contacts persist in 654 poses.
  The inner black sleeve remains visible at portions of the wrist and arm.
  Triangle intersections include concealed edges, not counts of visible defects.
  [Close inspection](../../reports/kagari_r12/flex.jpg): R11 above R12,
  sprint on both sides, jog and landing; the black neckline is still visible.
- [Base sweep](../../reports/kagari_r12/reimport.json),
  [hair/linen](../../reports/kagari_r12/extra.json),
  [sprint](../../reports/kagari_r12/sprint.json). No guarded hair/eyes,
  hair/outer hood or hair/linen contacts. No free train intersections
  with upper layers or non-adjacent self-hits across 97 sprint samples.
  Attachment contacts persist. Satchel/body 41 poses, strap/body 46,
  metal/body 13, unchanged.
- [Rig](../../reports/kagari_r12/rig-lock.json) and
  [embedded GLB](../../reports/kagari_r12/embedded.json): 101,870,268 bytes
  (+1,422,144 vs R11), 68,312 triangles, 22 meshes, 71 primitives,
  65 joints, 53 clips and 13 morphs. The [legacy check](../../reports/kagari_r12/legacy-r12.json)
  still flags three non-joint morph targets; the separate R7 channel audit
  verifies all 69 non-joint channels against original weights.
- [Runtime](../../reports/kagari_r12/runtime.txt): 53 listed clips and 8/8
  Studio controls, sandbox checksum verified. No Windows, frame-rate,
  production integration or release claim.

## Optional authoring replay

Start on the exact R11 GLB, SHA-256
`5750b411f96544867e67dd8160956877ec57727d15d8491ee0237bcd9b071577`.
In a fresh, empty Blender 4.3.2 GUI via Blender MCP, load [replay.py](replay.py)
and call `replay(source, folder, native)` with absolute paths to that GLB,
this script folder and a new native GLB. Then, with NumPy available:

```sh
python -I scripts/kagari_r12/transfer.py R11.glb native.glb R12.glb
python -I scripts/kagari_r12/geometry.py R11.glb R12.glb geometry.json
```

[Transfer](transfer.py) keeps the first 78,875,016 BIN bytes immutable,
preserves all R11 animation accessors and morphs and retains the existing
primitive split even where Blender combines material groups. For the
[studio](studio.py) proof, import the result into a clean MCP GUI, mute
tracks and reset the neutral pose. With a `shots` folder in the working
directory call `studio('front', W=432, H=576, samples=90)` and
`studio('threeq', angle=-39, W=432, H=576, samples=90)`.
Use `inspection_pose()` separately on the same neutral pose.

Fresh GUI replay and F5 both matched SHA-256
`83b8cc7003ae4a39c23543dc946f62440d13827a6aa478f6209884e66290a614`.
