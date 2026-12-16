# Kagari R18 • chestnut gaze and nasal sculpt

Open `godot_scratch/project.godot` and press **F5**. No setup,
build, command script or external payload. Motion Studio and its
1920×1080 controls are unchanged. After F5, Blender can import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`.
This is a review draft, not a main or production game change.

## From R6 to R18

![Initial and current exact imports, followed by Goal V1.2](../../reports/kagari_r18/journey-full.jpg)
![Same comparison at portrait distance](../../reports/kagari_r18/journey-soft.jpg)
![Three quarters, lower camera](../../reports/kagari_r18/journey-open.jpg)

Left: [initial R6](https://github.com/rua-den/ash-asset-lab/commit/bc9233797bcdf7542e6fa5cc3593cec49050a503).
Middle: the GLB reconstructed in this checkout. Right: the owner's
[Goal V1.2 artwork](../../docs/art/characters/kagari/reference-v1.2/),
not a render. See also [39°](../../reports/kagari_r18/journey-soft3.jpg)
and [exact import/render log](../../reports/kagari_r18/journey.txt).

The two GLBs were loaded via live Blender MCP at the same camera,
focal framing, lights and settings for each pair. The full-body proof
uses [a temporary symmetrical inspection stance](relaxed.py).
It changes only bone rotations on scratch copies, **not the animations**.
[Full-body studio](full_studio.py): six lights and 46 samples.
[Portrait](studio.py): five lights and 90 samples for 0° and 39°;
94 samples with a lower camera at 36°. No denoising or paint-over.
The artwork has its own perspective, pose, proportions and lighting.

| Approximate art-direction rating, same rubric as R17 | Components | Score |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 24 + 24.75 + 19.5 + 19.5 + 9.25 | 97% |
| ¾: same order | 24.25 + 24.5 + 19.5 + 19.5 + 9.25 | 97% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19.5 + 17.75 + 14.5 + 9.5 + 11.5 + 12.5 + 11.75 | 97% |

**Not a measured 97% match and not owner signoff.** The quarter
point on the oblique view is a judgment about the softer lower nose.
No new whole-body credit for that small change. The alar edge still
reads sharper, lower lashes sparser, and skin lighter than in the
drawing. The cape is brighter at the back, wraps heavier, hands
lower and the thigh straps lower. See the [position check](landmarks.md)
for actual residuals, including misses bigger than 3% of stature.

## R17 vs R18 only

![Close comparison at the lower angle](../../reports/kagari_r18/open.jpg)

Left in the following comparisons is the [R17 checkpoint](https://github.com/rua-den/ash-asset-lab/commit/eafda66f8c761fb9ed44735f9b45ff9e2b3a1933).
The changes are subtle at the gameplay distance:

- [Portrait 0°](../../reports/kagari_r18/soft.jpg),
  [39°](../../reports/kagari_r18/soft3.jpg),
  [full](../../reports/kagari_r18/natural-relaxed.jpg),
  [rear](../../reports/kagari_r18/natural-back.jpg),
  [arms down](../../reports/kagari_r18/full.jpg).
- Neutral Workbench: [face](../../reports/kagari_r18/head.jpg),
  [¾](../../reports/kagari_r18/head3.jpg),
  [body](../../reports/kagari_r18/dress.jpg),
  [cape](../../reports/kagari_r18/train.jpg),
  [idle](../../reports/kagari_r18/front.jpg),
  [back](../../reports/kagari_r18/back.jpg),
  [sprint](../../reports/kagari_r18/running.jpg).
- R17 above R18: [motion close-ups](../../reports/kagari_r18/gestures.jpg),
  [cuffs](../../reports/kagari_r18/arm.jpg),
  [collar](../../reports/kagari_r18/seams.jpg).
  [Frame log](../../reports/kagari_r18/frames.txt): rising slash 23,
  diagonal 8, landing 5, sprint 16 and lead punch 6.
- [Godot Motion Studio](../../reports/kagari_r18/studio.jpg) uses a
  different renderer from the Blender studies. [Linux/X11 test and
  hashes](../../reports/kagari_r18/runtime.txt). Godot 4.8, software
  OpenGL, 53 clips and eight control checks; the viewer's static
  4.7.2 label is not a version probe. Not physical Windows or FPS evidence.

## What actually changed

Astra 6.3 Extra High face artist and orchestrator used separate live
Blender 4.3.2 GUI sessions through Blender MCP (server 2.6.7, add-on
2.9). Modeling, visual inspection, integration and the fresh replay
used MCP. Background Blender was for read-only checks.

1. [Portrait recipe B](portrait.py) rounds the lower nasal contour,
   reduces the ridges above the lip and changes the amber ring to
   chestnut. A made the iris too dark. See the [isolated artist
   study](../../reports/kagari_r18/bridge.jpg) and [rehearsal](../../reports/kagari_r18/artist.json).
   No reference art was placed on the model.
2. [The artist's data matches the integrated asset](../../reports/kagari_r18/lane-lock.json):
   673 affected position and normal rows with zero difference across
   the two exports, and identical bytes for the three changed maps.
   [Maximum displacement](../../reports/kagari_r18/geometry.json)
   2.0212 mm vs R17, no inverted or newly degenerate triangles.
   [Unchanged indexed regions](../../reports/kagari_r18/invariants.json).
3. [Texture check](../../reports/kagari_r18/atlas.json): 1,409 iris
   texels in an annulus, 30,002 portrait color and 3,970 normal texels.
   The shared hand region and the R17 roughness map are unchanged.
4. [Rig lock](../../reports/kagari_r18/rig-lock.json): unchanged
   65 joints, 53 clips, 13 morph targets, 22 meshes, 71 primitives,
   54 materials and 69,542 triangles vs R17. Against R6, this is
   +12,435 triangles, +21 primitives and +11,075,820 GLB bytes.
   Do not infer identical FPS from stable R17 counts.

## Slash contact: strict parity is not met

[Two views, −40°](../../reports/kagari_r18/wrap-40.jpg)
[and +50°](../../reports/kagari_r18/wrap50.jpg).
Top row is R17, bottom row is R18. The first five columns are
`KGR_Slash_Rising_V1` frames 16–20, the last is
`KGR_Slash_Diag_LR_V1` frame 8. The wrapped forearm passes
across the face in both versions. No obvious **new** pop or
silhouette break is visible in these specific comparisons, but
the overlap itself remains. This is not a collision-free verdict.

The [strict comparison](matrix_check.py) **exits nonzero**.
Six numeric fields changed in the yoke test, all in poses which
already registered `wrap:skin` contact. Of 658 sampled poses,
the same 133 register this contact; the sum of pair counts changes
from 11,355 to 11,338. The largest increase is 703 → 713 in
rising slash frame 20. Pair counts do not measure penetration
depth or visibility. Six other tables match in every field apart
from the asset digest. The [diagnostic report](../../reports/kagari_r18/parity.json)
uses `--report-only` to print the same full differences, **not** to
certify strict parity. The animation and weights have not been edited.

[Capture log](../../reports/kagari_r18/wrap-frames.txt). To repeat
the Workbench close-ups, import each runtime file in its own empty
Blender session via MCP, create a local `shots/` folder, set a
distinct `prefix` for each, and run [view.py](view.py), then
[wrap_study.py](wrap_study.py) in that shared namespace.

## Bounded checks

- [Separate cold imports of both runtime files](../../reports/kagari_r18/r18-exact-runtime-portrait.txt)
  and [trace hashes](../../reports/kagari_r18/r18-exact-runtime-portrait.json).
  All 1,632 monitored nose triangles have zero new self-intersections
  at 658 sampled poses. Oral traces are also identical, **not empty**:
  45 rest pairs and 65,999 sampled pair occurrences. The 118 lash-root
  traces are unchanged with the same maximum distance of 3.537 mm.
  Aperture proxies at 0°/±39° also match. [Six diagnostic callbacks](traces/)
  run in a temporary working directory, first on a neutral imported
  scene named `R17e_frozen`, then on `R18b_runtime`. Use the same
  working directory to preserve the reference indices. Run the
  `*_exact.py` callbacks before `*_motion.py` for each import.
- [Motion matrix](../../reports/kagari_r18/parity.json) compares
  every saved field except the candidate digest.
  [Yoke](../../reports/kagari_r18/yoke-counts.txt),
  [trim](../../reports/kagari_r18/trim-counts.txt) and
  [leather](../../reports/kagari_r18/leather-counts.txt)
  contain inherited contacts. [Five collar pairings](../../reports/kagari_r18/dense.json):
  zero across 3,616 samples. [Sprint](../../reports/kagari_r18/sprint.json):
  97 phases, no nonadjacent or free cloth hits, 149 attachment pairs.
  These tests do not rule out all visible clipping.
- The [legacy rig audit](../../reports/kagari_r18/legacy-r18.json)
  flags three non-joint targets. The separate channel audit confirms
  the original 69 weight tracks: cape 53, mantle 8 and outfit 8.

## Optional replay, not part of the F5 path

Use the R17 GLB with SHA-256
`9c0f8490a38afe7b57a5a5ebd1939faf0adb6fe5b7f106c9650b7c7504d7eb6f`.
Start a clean empty interactive Blender 4.3.2 session via MCP. Load
[replay.py](replay.py) through MCP, then call `replay(source, folder, native)`
with that source, this folder and a new output filename. In this
directory, run the following packaging and read-only checks with
Python, NumPy and Pillow:

```sh
python -I transfer.py R17.glb native.glb R18.glb
python -I geometry.py R17.glb R18.glb geometry.json
python -I invariants.py R17.glb R18.glb invariants.json
python -IB atlas.py R17.glb R18.glb atlas.json
python -I matrix_check.py --report-only
```

The transfer copies only the scoped Blender data and retains original
binds, joint numbering, animation and all other streams. Fresh
replay and Godot reconstruction were compared byte for byte:
**102,406,632 bytes**, 728 bytes smaller than R17, SHA-256
`ffe9cdd81094b77028d682f0830402d69a82cc49924fed79c874b3da4eb1f28f`.
