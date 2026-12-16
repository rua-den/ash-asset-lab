# Kagari R14 • gaze, hands and cape embroidery

**Open `godot_scratch/project.godot` and press F5.** Same 1920×1080
viewer, camera, clip controls and Motion Studio. No build, terminal or extra
download. After F5, Blender can import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. This is an Asset Lab
draft, not main B or ASH production.

## What to look at

![R13, R14 and owner Goal: exact GLBs in the same Cycles studio, front](../../reports/kagari_r14/soft.jpg)
![R13, R14 and owner Goal: same studio, three quarters](../../reports/kagari_r14/soft3.jpg)
![Front inspection, full body](../../reports/kagari_r14/dress.jpg)

Left: [R13](https://github.com/rua-den/ash-asset-lab/commit/84df01b3863bceabdcab2a8f1128ccc67a0a03cc).
Center: this GLB. Right: [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/),
the owner's artwork, not a render. MCP re-imports use matching Blender
Cycles five-light setups, 90 samples, no denoising or retouching. The
full-body comparison is a neutral diagnostic pose, not a new animation.

- [Actual Godot Motion Studio](../../reports/kagari_r14/studio.jpg). Runtime
  is 4.8 on Linux X11/llvmpipe; the viewer's static 4.7.2 label isn't a version probe.
- Same Workbench settings as R13 (1920×1080, Standard, textured, paint.sl):
  [rear](../../reports/kagari_r14/train.jpg), [portrait](../../reports/kagari_r14/head.jpg),
  [¾](../../reports/kagari_r14/head3.jpg), [seams](../../reports/kagari_r14/seams.jpg),
  [idle](../../reports/kagari_r14/front.jpg), [back](../../reports/kagari_r14/back.jpg),
  [sprint](../../reports/kagari_r14/running.jpg). The idle and sprint poses
  differ from the artwork.

| Same subjective rubric as R13 | R14 | Estimate |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 24 + 24.5 + 19.5 + 19.5 + 9 | 96.5% |
| ¾: same order | 23.5 + 24.5 + 19.5 + 19.5 + 9 | 96% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19.25 + 17.5 + 14.5 + 9.5 + 11 + 12 + 11.75 | 95.5% |

**Face ~96 → ~96–96.5%, whole ~95 → ~95.5%.** Subjective visual
estimates, not test accuracy or acceptance at 97%. The proportions and
gesture remain different from the illustration. The lower lids, nasal
plane, crease from hood to collar, rectangular cuffs and leather folds
above the ankle remain recognizable gaps. Reducing glare and tinting
skin does not change the inherited hand pose. The [fingers and nails
comparison](../../reports/kagari_r14/hands.jpg) shows R13 above R14.

## Source and verification

Three separate Astra 6.3 Extra High sessions, each in a visible Blender
4.3.2 GUI over Blender MCP 2.6.7. The art and integration steps ran via
MCP; background Blender is only used for read-only re-import tests.

- **Face specialist.** [Lift the lower fold and refit lashes](lids.py),
  [soften the albedo, iris and relief](pigment.py). A looked startled
  at 39°, so B was retained. Face shifts by at most 2.009 mm, brow or
  liner by at most 1.285 mm. The 118 lash/brow strand roots are re-seated
  against their hosts before export. This is a rest-pose operation,
  not a guarantee of adhesion in every moving frame.
- **Outfit specialist.** [Embroider the cape](spearwork.py) with an
  elongated spear, forked gold scrolls and raised threads. Restore
  darks between the folds and reduce frosting. Only the existing three
  exclusive texture slots and material change on this morphing mesh;
  no simulated change of drape or animation.
- **Orchestrator.** [Warm both hands](hands.py) using the skinned UV
  triangles, with joint creases, soft nail edges and a darker return
  where fingers emerge from leather. A too-dark trial was rejected.
  Comparing decoded 2048² color to the selected portrait-only export
  (`335fff908aab0685fd0705abd3c5b0c8a8d5735fc88439d2f61ae644185ea5a6`):
  105,513 changed pixels in x=691–1461, y=53–617; no change to alpha
  or the protected portrait region x=80–674, y=270–647.
- [Geometry](../../reports/kagari_r14/geometry.json): all indexed
  UVs and skin influences match to tolerance. No new degenerate
  triangles or turns past 90°. The thinnest liner triangle retains
  31% of its old area; inspect at close range. No head or face mesh
  repositioning below 1,548 mm.
- [Trim probe](trim.py), [per-frame comparison](compare_trim.py) and
  [counts](../../reports/kagari_r14/trim-counts.txt) on [R13](../../reports/kagari_r14/trim-r13.json)
  and [R14](../../reports/kagari_r14/trim.json): 658 samples, no worse
  sample in any of six pairs. Inner cowl/hair still has 1,527 triangle
  pairs across 21 poses, with both lip checks at zero. Inner cowl/face,
  bib/face and sleeve/body contacts remain in 3, 4 and 654 samples respectively. These counts include hidden
  triangles and do not measure visible defects.
- [Base sweep](../../reports/kagari_r14/reimport.json),
  [hair/linen](../../reports/kagari_r14/extra.json),
  [sprint](../../reports/kagari_r14/sprint.json). No guarded hair/eyes,
  hair/outer hood or hair/linen contacts. No free train intersections
  with upper layers or non-adjacent self-hits across 97 sprint samples.
  Attachment contacts persist. Satchel/body 41 poses, strap/body 46,
  metal/body 13, unchanged.
- [Rig](../../reports/kagari_r14/rig-lock.json) and
  [embedded GLB](../../reports/kagari_r14/embedded.json): 101,893,140 bytes
  (−590,908 vs R13), 69,542 triangles, 22 meshes, 71 primitives,
  65 joints, 53 clips and 13 morphs. The [legacy check](../../reports/kagari_r14/legacy-r14.json)
  still flags three non-joint morph targets; the separate R7 channel audit
  verifies all 69 non-joint channels against original weights.
- [Runtime](../../reports/kagari_r14/runtime.txt): 53 listed clips and 8/8
  Studio controls, sandbox checksum verified. No Windows, frame-rate,
  production integration or release claim.

## Optional authoring replay

Start on the exact R13 GLB, SHA-256
`911441bcf7725d4325e159767dd7fa5badb970ab9dce24ad0264183f4ac40b49`.
In a fresh, empty Blender 4.3.2 GUI via Blender MCP, load [replay.py](replay.py)
and call `replay(source, folder, native)` with absolute paths to that GLB,
this script folder and a new native GLB. Then, with NumPy available:

```sh
python -I scripts/kagari_r14/transfer.py R13.glb native.glb R14.glb
python -I scripts/kagari_r14/geometry.py R13.glb R14.glb geometry.json
```

[Transfer](transfer.py) keeps the first 78,875,016 BIN bytes immutable,
preserves all R13 animation accessors and morphs and remaps joint indices
by bone name. All six new image payloads replace existing slots.
For the [studio](studio.py) proof, import the result into a clean MCP GUI, mute
tracks and reset the neutral pose. With a `shots` folder in the working
directory call `studio('front', W=432, H=576, samples=90)` and
`studio('threeq', angle=-39, W=432, H=576, samples=90)`.
Use `inspection_pose()` separately on the same neutral pose.

Fresh GUI replay and F5 both matched SHA-256
`d83b752cd30070cc50edf8153fa97d22a40aabe29dd5f7d18fb325a54d973c95`.
