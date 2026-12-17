# Kagari R16 • rolling the shoulders and sharpening the gaze

**Open `godot_scratch/project.godot` and press F5.** No setup script,
build or extra download. The 1920×1080 controls and Motion Studio are
unchanged. To inspect the same model in Blender after F5, import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. This draft affects
Asset Lab only. Neither main B nor ASH production was changed.

## What changed

![Actual full-body GLBs in the same studio, followed by the owner's artwork](../../reports/kagari_r16/full.jpg)
![Portrait, front](../../reports/kagari_r16/soft.jpg)
![Portrait, 39 degrees](../../reports/kagari_r16/soft3.jpg)

Left: [R15](https://github.com/rua-den/ash-asset-lab/commit/9be3a653149b73971add9a8dd27401e982b9b8a2).
Center: this runtime GLB. Right: [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/),
the owner's artwork, **not a render**. Actual GLBs were re-imported
through Blender MCP. Each pair uses the same camera and light rig,
without denoising or retouching. The arms-down [inspection pose](studio.py)
is a diagnostic view, not a new animation. [Full-body lighting](full_studio.py)
uses six lights and 42 samples; [portrait](studio.py) uses five lights
and 90 samples. The artwork has a different pose and perspective.

- [Motion Studio in Godot](../../reports/kagari_r16/studio.jpg). Actual
  runtime Godot 4.8, Linux/X11, software GL. The viewer's static 4.7.2
  label is not an engine probe.
- Matched Workbench: [front](../../reports/kagari_r16/dress.jpg),
  [rear](../../reports/kagari_r16/train.jpg),
  [head](../../reports/kagari_r16/head.jpg),
  [¾](../../reports/kagari_r16/head3.jpg),
  [seams](../../reports/kagari_r16/seams.jpg),
  [idle](../../reports/kagari_r16/front.jpg),
  [back](../../reports/kagari_r16/back.jpg),
  [sprint](../../reports/kagari_r16/running.jpg).
- R15 above R16: [shoulders and wraps](../../reports/kagari_r16/arm.jpg)
  and [rising slash 23, diagonal 8, landing 5, sprint 16, lead punch 6](../../reports/kagari_r16/gestures.jpg).

| Same subjective rubric as R15 | R16 | Estimate |
|---|---|---:|
| Front: proportions 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 24 + 24.75 + 19.5 + 19.5 + 9.25 | 97% |
| ¾: same order | 24 + 24.5 + 19.5 + 19.5 + 9.25 | 96.75% |
| Whole: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 19.5 + 17.75 + 14.5 + 9.5 + 11.5 + 12.25 + 11.75 | 96.75% |

**Near the target, not an acceptance claim.** These are art-direction
estimates, not measured probabilities. The shoulder line now flares
over the arms and the lips look less parted. Compare the highlights
on the nose, the lighter skin, the depth of the hood at the side,
the thick forearm, the straight inspection fingers and the boot profile
with the drawing. There is still a gap at portrait distance.

## How this cut was made

Three Astra 6.3 Extra High sessions, isolated visible Blender 4.3.2 GUIs
via Blender MCP 2.6.7. All model edits, integration and authoring replay
were via MCP. Background validation only inspected existing files.

1. Face specialist C: [bridge and brows](expression.py), [matte lip seam,
   cheek scar and relief](pigment.py). Maximum displacement 0.556 mm on the
   face, 0.797 mm on the brows. [Only the portrait region](../../reports/kagari_r16/atlas.json)
   changed on the shared atlas: 30,336 color and 3,085 normal texels,
   hands untouched. We rejected A and B because a geometric lip fix
   introduced new contacts. C preserves the mouth geometry. The
   [isolated comparison](../../reports/kagari_r16/face-lane.json)
   is **not** the runtime file; the two 658-pose mouth-pair traces have
   [matching digests](../../reports/kagari_r16/face-lane.txt).
   [Integrated rest check](../../reports/kagari_r16/oral.json) and
   [integrated vertex scope](../../reports/kagari_r16/invariants.json).
2. Outfit specialist A: [oat linen and elbow shade](linen.py).
   Physical taper variants B and D increased internal contacts in
   motion; C was barely visible. No geometry changes to hands or wraps.
3. Orchestrator: [flare the mantle roll, lower the shoulder, quieten
   copper piping and tunic weave](drape.py). Same displacement for
   all keys; normals follow the sculpt. [No new degenerate triangles
   or orientation flips](../../reports/kagari_r16/geometry.json).

## Motion limits

- [658 poses, twelve pairings](../../reports/kagari_r16/yoke-counts.txt).
  No **new** contact poses. Contact poses for mantle/body go from 544 to
  431, hem/body 524 to 407 and mantle/wrap 486 to 406. Some existing
  contacts gain triangle pairs, including +17 at landing 5, +16 at
  diagonal 8 and +13 at rear punch 20. Rest hem/body goes from 18 to 20.
  This includes hidden joins. It is not a guarantee of zero clipping.
- [3,616 subframe samples](../../reports/kagari_r16/dense.json), no
  overlaps in the five tracked collar pairings. [Trim](../../reports/kagari_r16/trim-counts.txt)
  and [leather](../../reports/kagari_r16/leather-counts.txt) comparisons.
  [Sprint](../../reports/kagari_r16/sprint.json): 97 samples, no free
  or nonadjacent self contacts; 149 inherited attachment pairs.
- [Runtime and source hashes](../../reports/kagari_r16/runtime.txt):
  65 joints, 53 clips, 13 morph targets, 69,542 triangles, 22 meshes,
  71 primitives. Graphical Godot 4.8 Linux/X11 llvmpipe opened the
  sandbox and exercised eight clips and controls, not Windows or FPS QA.
  The [old validator](../../reports/kagari_r16/legacy-r16.json)
  still flags three nonjoint targets. R7 channel audit validates all
  69 weight channels as the original tracks (53 cape, 8 mantle, 8 outfit).

## Reproduce from R15 (optional; not required for F5)

Source SHA-256: `ecd6334f9c86834e480f7ea7a1f1417d22661a6ef53c4a2440bae45ca4bd9095`.
In an empty live Blender MCP GUI session run [replay.py](replay.py)
and call `replay(source, folder, native)` with paths to the R15 GLB,
this script directory, and a new native GLB. Preserve stdout. Then
from this folder run the transfer and read-only checks:

```sh
python -I transfer.py R15.glb native.glb R16.glb
python -I geometry.py R15.glb R16.glb geometry.json
python -I invariants.py R15.glb R16.glb invariants.json
```

Transfer reuses unchanged buffers and original rig/animation bytes.
A fresh MCP replay and Godot reconstruction both matched these bytes:
**102,260,380 B**, +14,304 B vs R15;
`cbf58c0e72ea8d59dadc564836b61d65bd3b87cef4dd74fceba3561549f2ab5d`.
