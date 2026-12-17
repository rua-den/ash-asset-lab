# Kagari R13 • wool, temple curls and sleeve bindings

**Open `godot_scratch/project.godot` and press F5.** Same 1920×1080
viewer, camera, clip controls and Motion Studio. No build, terminal or extra
download. After F5, Blender can import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. This is an Asset Lab
draft, not main B or ASH production.

## What to look at

![R12, R13 and owner Goal: exact GLBs in the same Cycles studio, front](../../reports/kagari_r13/soft.jpg)
![R12, R13 and owner Goal: same studio, three quarters](../../reports/kagari_r13/soft3.jpg)
![Front inspection, full body](../../reports/kagari_r13/dress.jpg)

Left: [R12](https://github.com/rua-den/ash-asset-lab/commit/70e7f513843054f8655862e8cec73f1f5b1323f9).
Center: this GLB. Right: [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/),
the owner's artwork, not a render. MCP re-imports use matching Blender
Cycles five-light setups, 90 samples, no denoising or retouching. The
full-body comparison is a neutral diagnostic pose, not a new animation.

- [Actual Godot Motion Studio](../../reports/kagari_r13/studio.jpg). Runtime
  is 4.8 on Linux X11/llvmpipe; the viewer's static 4.7.2 label isn't a version probe.
- Same Workbench settings as R12 (1920×1080, Standard, textured, paint.sl):
  [rear](../../reports/kagari_r13/train.jpg), [portrait](../../reports/kagari_r13/head.jpg),
  [¾](../../reports/kagari_r13/head3.jpg), [seams](../../reports/kagari_r13/seams.jpg),
  [idle](../../reports/kagari_r13/front.jpg), [back](../../reports/kagari_r13/back.jpg),
  [sprint](../../reports/kagari_r13/running.jpg). The idle and sprint poses
  differ from the artwork.

| Same subjective rubric as R12 | R13 | Estimate |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 24 + 24 + 19.5 + 19.5 + 9 | 96% |
| ¾: same order | 23.5 + 24 + 19.5 + 19.5 + 9 | 95.5% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19 + 17.5 + 14.5 + 9.5 + 11 + 12 + 11.5 | 95% |

**Face ~95 → ~96%, whole ~94.5 → ~95%.** These are subjective estimates
of resemblance, not test accuracy or acceptance at 97%. The face
specialist scored the isolated portrait 95.5% front and 95% at ¾ before
the hood pass. Eyes and nostrils still read sharper than the Goal; the
hood hides the ear. Its peak and the collar front still sit differently.
Hand posture, the bright fingers, rear emblem, boot folds and stride
remain visibly different. Sprint uses the existing clip, not a traced
pose. The [workbench closeups](../../reports/kagari_r13/binding.jpg) use
the exact imports in the same arm-down pose, R12 on top, R13 below.

## Source and verification

Three separate Astra 6.3 Extra High sessions, each in a visible Blender
4.3.2 GUI over Blender MCP 2.6.7. The art and integration steps ran via
MCP; background Blender is only used for read-only re-import tests.

- **Face specialist.** [Temple sweep](curls.py) evaluates 81 locks.
  [Cheek](cheek.py) softens the jaw by at most 1.622 mm. [Feathers](feathers.py)
  adds 13 separate flowing ribbons (+702 triangles) guarded against 19
  evaluated Roll poses. [Brows](brows.py) adds fine hairs while preserving
  the lash band. We rejected an earlier trial with additional buried
  collar contacts. No change to the globe, camera, or expression rig.
- **Outfit specialist.** [Bindings](bindings.py) darkens the linen turn
  into the glove, narrows the elbow inset and separates the placket,
  textile stitching and leather finishes. The inner seam reads better,
  but this is not a geometric fix to the hidden sleeve/body overlap.
- **Orchestrator.** [Finishing](finishing.py) rolls the flared lower
  hood inward, refines the peak and redyes its wool. Four woven normal
  maps add surface relief to hood, collar and shoulder layers. We
  rejected a suspended temple pin and recessed both new bronze backings
  into the outer shell (+528 triangles). The [matched studio log](../../reports/kagari_r13/proof.txt)
  includes signed nearest-surface distances in mm.
- [Geometry](../../reports/kagari_r13/geometry.json): all old indexed
  UVs and influences match to tolerance, no new degenerate triangles
  or old faces turned past 90°. New vertices on the studs and locks are
  rigid Head. A few hair triangles become quite narrow, as low as 19%
  of their prior area. This is not a guarantee against temporal aliasing.
- [Trim probe](trim.py), [per-frame comparison](compare_trim.py) and
  [counts](../../reports/kagari_r13/trim-counts.txt) on [R12](../../reports/kagari_r13/trim-r12.json)
  and [R13](../../reports/kagari_r13/trim.json): 658 samples, no worse
  sample in any of six pairs. Inner cowl/hair falls from 1,669 to 1,527
  triangle pairs across the same 21 poses. Both new lip checks stay
  zero. Current inner cowl/face, bib/face and sleeve/body contacts remain
  in 3, 4 and 654 samples respectively. These counts include hidden
  triangles and do not measure visible defects.
- [Base sweep](../../reports/kagari_r13/reimport.json),
  [hair/linen](../../reports/kagari_r13/extra.json),
  [sprint](../../reports/kagari_r13/sprint.json). No guarded hair/eyes,
  hair/outer hood or hair/linen contacts. No free train intersections
  with upper layers or non-adjacent self-hits across 97 sprint samples.
  Attachment contacts persist. Satchel/body 41 poses, strap/body 46,
  metal/body 13, unchanged.
- [Rig](../../reports/kagari_r13/rig-lock.json) and
  [embedded GLB](../../reports/kagari_r13/embedded.json): 102,484,048 bytes
  (+613,780 vs R12), 69,542 triangles, 22 meshes, 71 primitives,
  65 joints, 53 clips and 13 morphs. The [legacy check](../../reports/kagari_r13/legacy-r13.json)
  still flags three non-joint morph targets; the separate R7 channel audit
  verifies all 69 non-joint channels against original weights.
- [Runtime](../../reports/kagari_r13/runtime.txt): 53 listed clips and 8/8
  Studio controls, sandbox checksum verified. No Windows, frame-rate,
  production integration or release claim.

## Optional authoring replay

Start on the exact R12 GLB, SHA-256
`83b8cc7003ae4a39c23543dc946f62440d13827a6aa478f6209884e66290a614`.
In a fresh, empty Blender 4.3.2 GUI via Blender MCP, load [replay.py](replay.py)
and call `replay(source, folder, native)` with absolute paths to that GLB,
this script folder and a new native GLB. Then, with NumPy available:

```sh
python -I scripts/kagari_r13/transfer.py R12.glb native.glb R13.glb
python -I scripts/kagari_r13/geometry.py R12.glb R13.glb geometry.json
```

[Transfer](transfer.py) keeps the first 78,875,016 BIN bytes immutable,
preserves all R12 animation accessors and morphs and remaps joint indices
by bone name. Shared leather and pin materials are split in the material
table, not by adding draw primitives. For the
[studio](studio.py) proof, import the result into a clean MCP GUI, mute
tracks and reset the neutral pose. With a `shots` folder in the working
directory call `studio('front', W=432, H=576, samples=90)` and
`studio('threeq', angle=-39, W=432, H=576, samples=90)`.
Use `inspection_pose()` separately on the same neutral pose.

Fresh GUI replay and F5 both matched SHA-256
`911441bcf7725d4325e159767dd7fa5badb970ab9dce24ad0264183f4ac40b49`.
