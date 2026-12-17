# Kagari R9 • portrait, fingerless gloves and tailoring

**Open `godot_scratch/project.godot` and press F5.** The existing 1920×1080
viewer, shortcuts, camera and controls are unchanged. No terminal, build,
ZIP or download. After F5, Blender can also import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb` (SHA-256
`e613dfb6d65d47306a552d328f88998c4e753dd7e47c907e48e19969385caf0d`).
Asset Lab draft only; no change to main B or production ASH.

## Against [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/)

[Face](../../reports/kagari_r9/head.jpg) · [¾](../../reports/kagari_r9/head3.jpg)
· [Front](../../reports/kagari_r9/front.jpg) · [Rear](../../reports/kagari_r9/back.jpg)
· [Sprint](../../reports/kagari_r9/running.jpg) · [Godot](../../reports/kagari_r9/studio.jpg)

Left: [published R8](https://github.com/rua-den/ash-asset-lab/commit/b96e1e1174ddd17da5be0fdfbd4f14befd5a817b).
Middle: this GLB. Right: owner artwork, a different pose and lighting.
Fresh runtime GLB imports in matching 1920×1080 orthographic Blender 4.3.2
viewports (Standard, solid textured, paint.sl). Rest portrait, −39°,
Idle_Loop at 12%, Sprint_Loop at 20%. No retouching.

![R8 above, R9 below. Slash, bow, idle glove and torso.](../../reports/kagari_r9/hands.jpg)

| Same visual rubric as [R8](../kagari_r8/README.md) | R9 | Estimate |
|---|---|---:|
| Front: shape 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 23 + 23 + 19 + 18 + 9 | 92% |
| ¾: same order | 23 + 23 + 19 + 18 + 8 | 91% |
| Head-to-toe: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 18.5 + 16 + 13 + 9 + 10.5 + 11.5 + 10.5 | 89% |

Visual estimates, not measured similarity. **Face 90 → 91.5%, full 84.5 → 89%;
both below 97%.** The eyes are still muted; nose base, scar, cloth grain,
rolled cowl, pointed mantle, clasp relief and rear crest are less distinct
than the goal. Cuffs read thicker than the concept. Sprint still pinches
under the shoulder; the existing clip has a different stride.

## Three Astra 6.3 Extra High sessions, one integration

Isolated Blender MCP GUIs on the exact R8 runtime GLB. [Portrait](face.py):
98 tapered tips from median 4.04 to 0.70 mm; brow, lid and lip/nose refit.
[Lower body](lower.py): calibrated sole/toe and buckle, worn leather and
metal atlas. [Upper body](upper.py): fitted, skinned fingerless glove shells,
articulated cuff lips, tapered linen rolls, bodice seams. No new external inputs.

- [Replay & runtime](../../reports/kagari_r9/runtime.txt): a second GUI replay
  produced byte-identical packaged bytes. Godot 4.8 Linux X11 software GL,
  53 clips loaded, sandbox and eight Motion Studio control checks passed.
  No Windows, hardware FPS or manual gameplay claim.
- [Rig](../../reports/kagari_r9/rig-lock.json) · [Embedded validation](../../reports/kagari_r9/embedded.json):
  65 joints, 53 unchanged clips, all 13 morphs preserved, 22 meshes,
  71 primitives. 67,580 triangles vs 64,988 (+4.0%, fitted gloves);
  95,361,000 bytes vs 93,766,152 (+1.7%, five textures plus geometry).
- [658 sampled poses](../../reports/kagari_r9/reimport.json): no sampled
  hair contacts with hood/eyes, no train contacts with boots, welts,
  pouch, straps or wraps. Known overlaps: 45 pouch/body, 46 straps/body,
  13 hardware/body. Pouch/glove **2 → 5** poses, not collision-free.
  [Three-angle follow-up](../../reports/kagari_r9/bag-gloves-R9g.json): walk and dance frames show grazing; the old pouch/hip intersection is still visible at Sitting_Enter 16.5.
  [Extra checks](../../reports/kagari_r9/extra.json): hair/inner linen
  13 poses (111 → 99 triangle pairs), no nonadjacent train self-pairs
  across 49 sprint samples. These tests do not cover all frames.
- [Legacy validator](../../reports/kagari_r9/legacy-r9.json) still exits
  nonzero as on R6–R8: three original morph nodes fail its joint-only
  rule. The separate channel check validates all 69 morph channels, the
  skeleton and clip data. The legacy failure has not been waived.

## Glove check

[View probe](glove-coverage-probe.py) for the wrist and central hand: 12
poses × both hands × four directions. Cases with any exposed guarded skin:
[88/96](../../reports/kagari_r9/glove-rays-R8g.json) →
[0/96](../../reports/kagari_r9/glove-rays-R9g.json). This omits deliberately
exposed fingertips and counts isolated rays, not every view or an area ratio.
[Contact probe](glove-probe-landmarks.py), rest + 8 landmarks + 162 samples:
[R8](../../reports/kagari_r9/glove-probe-R8g-landmarks.json) /
[R9](../../reports/kagari_r9/glove-probe-R9g-landmarks.json).
At 41% diagonal slash, right inner proxy flags 21 → 3; at 52% bow,
left 5 → 0. Raw triangle overlaps actually rise, 143 → 479 and
192 → 390 respectively, with the denser fitted shell and overlapping cuffs.
A raw pair is not necessarily visible clipping.

## Authoring replay, not needed for F5

Through [Blender MCP](https://github.com/ahujasid/mcp-for-blender/tree/4cae3ff6fd797c89a04a954a27f837d7dbcebc78)
`execute_blender_code` in an empty Blender 4.3.2 GUI, load [replay.py](replay.py)
and call `replay(R8_glb, scripts_kagari_r9_folder, new_native_glb)` with
absolute paths. [transfer.py](transfer.py) packages the native streams and
preserves the R8 animation buffer. Use the [R8 checks](../kagari_r8/README.md)
with R9 as candidate. For glove probes, use separate fresh GUI imports
(merge vertices off, normal shading), set GLV_VIS_FILE and GLV_LABEL for
rays, GLV_PROBE_FILE and GLV_PROBE_LABEL for contacts, then send the
respective probe over MCP. They restore the animation state.

    python -I scripts/kagari_r9/transfer.py R8.glb native.glb R9.glb
    python -I scripts/validate_glb.py --embedded-textures R9.glb
