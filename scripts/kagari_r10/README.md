# Kagari R10 • eye line, mantle and embroidered train

**F5** in `godot_scratch/project.godot` opens the existing 1920×1080 viewer.
No build, terminal, ZIP or Blender required. After F5 you can also import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb` in Blender. This is an
Asset Lab draft only, not a change to main B or to production ASH.

## [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/) comparison

[Face](../../reports/kagari_r10/head.jpg) · [¾](../../reports/kagari_r10/head3.jpg)
· [Front](../../reports/kagari_r10/front.jpg) · [Back](../../reports/kagari_r10/back.jpg)
· [Sprint](../../reports/kagari_r10/running.jpg) · [Godot](../../reports/kagari_r10/studio.jpg)

Left: [R9](https://github.com/rua-den/ash-asset-lab/commit/7ffe8442e34144977c9fd54be170a7c62493f769).
Center: R10. Right: owner's reference, not a render. Exact GLBs re-imported
in Blender 4.3.2 GUI with matching orthographic view, lighting (Standard,
textured Workbench, paint.sl), framing and pose. Idle 12% and Sprint 20%
do not have the same stance as the goal. No retouching.

![R9 above and R10 below: yoke, cowl and train](../../reports/kagari_r10/seams.jpg)

| Same rubric as R9: estimates, NOT measurements | R10 | Estimate |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 23 + 24 + 19 + 19 + 9 | 94% |
| ¾: same order | 23 + 23 + 19 + 19 + 9 | 93% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19 + 17 + 13.5 + 9 + 10.5 + 11.5 + 11.5 | 92% |

**Portrait ~91.5 → 93.5%, whole ~89 → 92%. Both below 97%.**
Remaining: the gaze is less open; side locks and hood lip hide the ear,
clasp relief is still radial, mantle stiff at the shoulder, leather lacks
gathers, wraps read too wide, and the cowl and moving train need more depth.

## What changed

Three Astra 6.3 Extra High sessions in separate visible Blender MCP GUIs.
The face specialist refit the nose and lips, iris, brow and scar, and
varied the [fringe](portrait.py). The cloth specialist embroidered the
thorn motif into the [weave](surface.py) and reshaped [one sprint target](train.py)
below the anchor rows. The orchestrator refit the [mantle](mantle.py),
back tab, neckline and collar, tuned the aged metal and fabrics and
integrated all three passes in the same live editor. A folded eyelid
variant and a higher-contact yoke were rejected before publication.

[Geometry](../../reports/kagari_r10/geometry.json) and
[rig](../../reports/kagari_r10/rig-lock.json): same 67,580 triangles, 22
meshes, 71 primitives, 65 joints, 53 clips, 13 shape keys. No new degenerate
or reversed rest triangles in the indexed comparison. Skin and UV
checks do not certify every animated pose. The 78,875,016-byte common
payload and original animation tracks stayed intact; refreshing 14 image
slots while preserving original shared data and updating the train target
raised the GLB from 95,361,000 to 100,446,908 B (+5.33%). No FPS claim.

## Evidence and authoring-only replay

- [Raw run](../../reports/kagari_r10/runtime.txt): Linux X11 / llvmpipe,
  Godot 4.8.0 sandbox lists 53 clips, Motion Studio 8/8 controls. Clean F5
  reconstruction is byte-identical. Not physical Windows testing.
- [Fresh import](../../reports/kagari_r10/reimport.json) and
  [additional checks](../../reports/kagari_r10/extra.json): 658 sampled
  poses, no guarded hair/hood, hair/eyes or train/lower accessory hits.
  Hair/linen overlap poses: 13 → 0. Existing intersections remain, including
  pouch/body (45), straps/body (46), gloves/pouch (5), metal/body (13).
  These are contact flags, not a claim that every contact is visible.
- 97 sprint samples: [R9](../../reports/kagari_r10/sprint-r9.json) versus
  [R10](../../reports/kagari_r10/sprint.json), nonadjacent self-contact
  and free cloth versus mantle, cowl, lap and hood both zero. Triangle
  pairs at the intentionally attached root: 412 → 149, not zero.
- [Legacy rig checker](../../reports/kagari_r10/legacy-r10.json) still
  flags three non-joint animation targets. The separate R7 channel audit
  verifies all 69 correspond to original morph-weight tracks, not missing bones.

For authoring, take the exact R9 GLB (SHA-256
`e613dfb6d65d47306a552d328f88998c4e753dd7e47c907e48e19969385caf0d`).
Through Blender MCP 2.6.7 in a fresh empty Blender 4.3.2 GUI, load
[replay.py](replay.py) and call `replay(source, folder, native)` with
absolute paths to that GLB, this script directory and a new native GLB.
Use a Python environment with NumPy for byte transfer and the rest audit:

```sh
python -I scripts/kagari_r10/transfer.py R9.glb native.glb R10.glb
python -I scripts/kagari_r10/geometry.py R9.glb R10.glb geometry.json
blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 4 -P scripts/kagari_r10/sprint.py -- R10.glb 6d8045c5cfb7900d9905ef937200f7a0f6d5eab6deb4003f0764f62355052070 sprint.json
```

Only the final read-only sprint check uses background Blender.
Fresh GUI replay and the viewer both produced the same SHA-256:
`6d8045c5cfb7900d9905ef937200f7a0f6d5eab6deb4003f0764f62355052070`.
