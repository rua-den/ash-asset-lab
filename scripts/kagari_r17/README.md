# Kagari R17 • portrait, folds and rubbed leather

**Open `godot_scratch/project.godot` and press F5.** No setup script,
build or extra download. The 1920×1080 controls and Motion Studio are
unchanged. To inspect the same model in Blender after F5, import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. This draft affects
Asset Lab only. Neither main B nor ASH production was changed.

## What changed

![Actual full-body GLBs in the same studio, followed by the owner's artwork](../../reports/kagari_r17/full.jpg)
![Portrait, front](../../reports/kagari_r17/soft.jpg)
![Portrait, 39 degrees](../../reports/kagari_r17/soft3.jpg)

Left: [R16](https://github.com/rua-den/ash-asset-lab/commit/420cac3063e0ab65fa3b051e503fdef12cbcdd16).
Center: this runtime GLB. Right: [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/),
the owner's artwork, **not a render**. Actual GLBs were re-imported
through Blender MCP. Each pair uses the same camera and light rig,
without denoising or retouching. The arms-down [inspection pose](studio.py)
is a diagnostic view, not a new animation. [Full-body lighting](full_studio.py)
uses six lights and 42 samples; [portrait](studio.py) uses five lights
and 90 samples. The artwork has a different pose and perspective.

- [Motion Studio in Godot](../../reports/kagari_r17/studio.jpg). Actual
  runtime Godot 4.8, Linux/X11, software GL. The viewer's static 4.7.2
  label is not an engine probe.
- Matched Workbench: [front](../../reports/kagari_r17/dress.jpg),
  [rear](../../reports/kagari_r17/train.jpg),
  [head](../../reports/kagari_r17/head.jpg),
  [¾](../../reports/kagari_r17/head3.jpg),
  [seams](../../reports/kagari_r17/seams.jpg),
  [idle](../../reports/kagari_r17/front.jpg),
  [back](../../reports/kagari_r17/back.jpg),
  [sprint](../../reports/kagari_r17/running.jpg).
- [Shoulder and cuff close-ups](../../reports/kagari_r17/arm.jpg)
  and [action frames](../../reports/kagari_r17/gestures.jpg), R16 above R17.
  Rising 23, diagonal 8, landing 5, sprint 16, lead punch 6. [Frame log](../../reports/kagari_r17/frames.txt).

## Second camera check

![Same inspection stance, hands relaxed](../../reports/kagari_r17/natural-relaxed.jpg)
![Same inspection stance, train visible](../../reports/kagari_r17/natural-back.jpg)
![Slightly lower camera on both](../../reports/kagari_r17/open.jpg)

The first comparison above is unchanged. These **additional** views
[rotate the existing joints](relaxed.py) on inspection copies for a
less rigid stance (46 samples) or lower the 36° portrait camera by
0.496 m at 3.8 m lateral distance (94 samples). No poses, lights or
camera changes are baked into the runtime. [Render log](../../reports/kagari_r17/natural.txt).

| Subjective, same rubric as R16 | R17 | Estimate |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 24 + 24.75 + 19.5 + 19.5 + 9.25 | 97% |
| ¾: same order | 24 + 24.5 + 19.5 + 19.5 + 9.25 | 96.75% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19.5 + 17.75 + 14.5 + 9.5 + 11.5 + 12.5 + 11.75 | 97% |

The boot surface is closer; the face stays near the prior estimate.
**These are approximate art-direction scores, not measured accuracy or
owner approval.** The lower nose is still angular at ¾, the eye is
more amber and the forearm thicker than in the artwork. The cuffs and
heel contour haven't physically moved. The rear cape reads brighter
in the six-light studio; use the paired neutral views as well.

## Authoring

Three Astra 6.3 Extra High sessions, each on a separate visible Blender
4.3.2 GUI through Blender MCP 2.6.7. Edits, integration, visual imports
and the final clean-scene replay used MCP. Background Blender was used
for read-only QA. No pixels of the reference are on the model.

1. [Portrait B](complexion.py): local roughness, oxide scar, softer nose
   relief and pigment. [A/B checks](../../reports/kagari_r17/face-lane.json)
   on the isolated native export include lash and mouth traces. Rejected
   a tiny sculpt because it deepened a ridge at the nostril in profile.
   The single additional packed image is 512², 9,440 PNG bytes, with
   4,091 active texels. Non-face roughness differs by less than 0.0000001.
   The hand region on both inherited maps is pixel-identical.
2. [Boot B](boots.py): muted the original broad white toe reflection,
   defined the toe welt and diagonal ankle gathers, then returned a
   little glancing light compared to trial A. [Studio study](../../reports/kagari_r17/boot-study.jpg)
   shows the three **isolated** versions. [Boot receipt](../../reports/kagari_r17/boots-lane.json).
   Only Blender UV tiles 0, 1, 2 and 9 changed. All other tiles, including
   those used by the belt, are identical across all three maps.
3. [Wool and metal](wool.py): a layered twill, less specular pins,
   darker brass recesses and a dye variation aligned to the actual
   cape cross sections. Rejected a noisier finish to stay within the
   existing four runtime suffix parts. No additional draw surfaces.

The lane digests identify separate trial exports, not the integrated
GLB. The [decoded integrated atlas check](../../reports/kagari_r17/atlas.json)
records the final hashes of all twelve replaced maps and one addition.

## Validation

- [MCP replay and graphical Godot](../../reports/kagari_r17/runtime.txt).
  Linux X11 llvmpipe, 53 imported clips and 8 motion-studio checks
  including camera, play/pause, speed, restart and bow scrubbing.
  Not physical Windows testing or an FPS benchmark.
- [Integrated geometry](../../reports/kagari_r17/geometry.json) and
  [indexed invariants](../../reports/kagari_r17/invariants.json):
  **zero changes** to positions, normals, UVs, indices, weights or
  morph targets. Same 69,542 triangles, 22 meshes, 71 primitives,
  65 joints, 53 clips and 13 morphs. The [legacy validator](../../reports/kagari_r17/legacy-r17.json)
  flags three inherited nonjoint targets. The channel audit explicitly
  verifies all 69 original weight tracks (53 cape, 8 mantle, 8 outfit).
- [Field comparison](../../reports/kagari_r17/parity.json) against
  the tests on R16. All sampled contacts are carried forward, not
  erased. This includes [mantle/body joins](../../reports/kagari_r17/yoke-counts.txt),
  [leather](../../reports/kagari_r17/leather-counts.txt),
  [trim](../../reports/kagari_r17/trim-counts.txt) and the 45 inherited
  [mouth pairs at rest](../../reports/kagari_r17/oral.json). The five
  [collar checks](../../reports/kagari_r17/dense.json) have zero intersections
  at 3,616 samples. [Sprint](../../reports/kagari_r17/sprint.json):
  97 phases, no nonadjacent or free cloth hits; 149 pairs at the attachment.
  These probes do not establish perfect cloth at every frame.

## Optional replay (not needed to press F5)

Use the [R16 source](https://github.com/rua-den/ash-asset-lab/commit/420cac3063e0ab65fa3b051e503fdef12cbcdd16)
GLB, SHA-256 `cbf58c0e72ea8d59dadc564836b61d65bd3b87cef4dd74fceba3561549f2ab5d`.
From a fresh empty interactive Blender 4.3.2 session with MCP running,
load [replay.py](replay.py) through MCP and call
`replay(source, folder, native)` with the R16 path, this directory,
and a new native GLB path. Then, in this directory (Python, NumPy and
Pillow for read-only probes):

```sh
python -I transfer.py R16.glb native.glb R17.glb
python -I geometry.py R16.glb R17.glb geometry.json
python -I invariants.py R16.glb R17.glb invariants.json
python -IB atlas.py R16.glb R17.glb atlas.json
python -I matrix_check.py
```

The transfer copies only the scoped Blender image and material
payloads; even the re-exported split normals are discarded in favor
of the original geometry. [Lock](../../reports/kagari_r17/rig-lock.json).
Fresh MCP replay and F5 reconstruction matched **102,407,360 B**
(+146,980 B vs R16), SHA-256
`9c0f8490a38afe7b57a5a5ebd1939faf0adb6fe5b7f106c9650b7c7504d7eb6f`.
