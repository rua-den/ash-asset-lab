# Kagari R8 • portrait, turned neckline and sprint train

One Asset Lab review model. No production ASH change. B remains on main.
**Pull this draft, open `godot_scratch/project.godot`, press F5.**
No CMD, Blender build, release ZIP or network download. After playback,
Blender can also import `output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`.
SHA-256: `2a2f375ed474fb7547114efb7d6ba39af68933a6097b391f17af9ec754c3d876`.

## Review against [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/)

[Front face](../../reports/kagari_r8/head.jpg) · [¾ face](../../reports/kagari_r8/head3.jpg)
· [Standing](../../reports/kagari_r8/front.jpg) · [Rear](../../reports/kagari_r8/back.jpg)
· [Sprint](../../reports/kagari_r8/running.jpg) · [Action detail](../../reports/kagari_r8/action-detail.jpg)
· [Godot](../../reports/kagari_r8/studio.jpg)

Left: [published R7](https://github.com/rua-den/ash-asset-lab/commit/98932ea20d3b4c24e821d547f05fccad69b875d0).
Middle: R8. Right: owner artwork, not a render. Model views come from
fresh runtime GLB imports, matched Blender 4.3.2 1920×1080 orthographic
viewport (Standard, solid textured, paint.sl). Same crop within each pair.
Front and −39° rest portraits; idle at 12%; sprint at 20%. Action detail
shows the R8 neck/hand area during sprint, jump, bow and diagonal slash.
Reference poses and lighting differ. No retouching.

| Same visual rubric as [R7](../kagari_r7/README.md) | R8 | Estimate |
|---|---|---:|
| Front: shape 25, expression 25, hair 20, cowl/clasp 20, surface 10 | 23 + 23 + 18 + 18 + 9 | 91% |
| ¾: same order | 23 + 23 + 17 + 18 + 8 | 89% |
| Overall: face/hair 20, hood/shoulders 18, torso 15, arms 10, belt/pouch 12, legs/boots 13, long cape 12 | 18 + 16 + 12 + 8 + 9 + 11 + 10.5 | 84.5% |

**Face 87.5 → 90%; head-to-toe 83 → 84.5%. Neither reaches 97%.**
Subjective judgments, not image similarity measurements or technical pass
rates. Better amber gaze, brow/liner contact, cheek silhouette, fuller hair
behind the ears, more fabric relief and broader sprint silhouette. The
sprint sheet still narrows at the shoulder. The rear crest and folds, temple
ends, side lighting and nose/lip transition remain less refined than the art.
There is visible skin through the glove in a closed-hand action. Chest
seams, hand fit, satchel, boots and stance still need attention. No rig,
weapon, gameplay, clip timing, camera, F5 or UI behavior change.

## Three Astra 6.3 Extra High Blender MCP passes

Separate GUI sessions, common exact R7 input, no simultaneous scene writes.
The [face pass](face.py) reshapes facial forms and locks; the [train pass](cape.py)
reshapes only the existing V12_FastCurtain delta; the orchestration pass
refits [hood, linen, clasp and mantle](yoke.py), combines, checks and packages.
An extra cowl strip, coarse temple cards and early self-intersecting train
proposals were rejected. The initial assembled collar had hair against
inner linen in 637/658 samples, so its hidden rear lip was lowered and refit.
No new third-party inputs.

- [Runtime and replay logs](../../reports/kagari_r8/runtime.txt):
  Godot 4.8 Linux X11 software GL, 53-clip sandbox, eight Motion Studio
  controls actions, exact reconstructed bytes. The static 4.7.2 text in the
  studio is not the tested engine version. No Windows/GPU FPS conclusion.
- [Rig lock](../../reports/kagari_r8/rig-lock.json) · [Embedded validation](../../reports/kagari_r8/embedded.json):
  65 joints, 53 untouched clips, 13 morphs, 22 meshes, 71 primitives.
  64,988 triangles vs 61,976 (+4.86%, 1,242 hair and 1,770 collar/fastener);
  93,766,152 bytes vs 93,330,376 (+0.47%). Existing D/common prefix reused.
- [658-pose exact reimport](../../reports/kagari_r8/reimport.json): no sampled
  hair vs outer hood or eyeballs, or train vs boots, welts, pouch, straps,
  wraps. No change to known fitting overlaps: 45 pouch/body poses,
  46 straps/body, 2 glove/pouch, 13 hardware/body.
- [R7 additional probe](../../reports/kagari_r8/baseline-extra.json)
  / [R8 additional probe](../../reports/kagari_r8/extra.json):
  hair vs inner linen 635 → 13 poses (6,396 → 111 triangle pairs).
  Remaining contacts include the roll and two sprint frames. These are
  geometry intersections including hidden seams, not visible glitch counts.
  No nonadjacent train self-overlap at 49 evenly sampled sprint phases
  from 0 to 99.9%. The sprint target is 0.94 at sampled sprint frames and
  zero at the other 52 clips' sampled frames. Not an all-pairs proof.
- [Legacy R8 rig checker](../../reports/kagari_r8/legacy-r8.json) **still
  exits nonzero**, like [R7](../../reports/kagari_r7/legacy-r7.json) and R6:
  the joint-only rule also counts three original morph nodes. The separate
  preserved-channel check validates the same 69 weight tracks, their sample
  widths, exact nodes, skins, animations, original binary prefix, indices
  and normalized weights. This does not waive or rewrite the old result.

## Artist replay only

Use [Blender MCP](https://github.com/ahujasid/mcp-for-blender/tree/4cae3ff6fd797c89a04a954a27f837d7dbcebc78)
on a clean empty Blender 4.3.2 GUI. Through `execute_blender_code`, load
[replay.py](replay.py) and call `replay(R7_glb, scripts_kagari_r8_folder, new_native_glb)`
using absolute paths. A second fresh MCP replay produced identical packaged
bytes here. All model edits happen through the live sessions; the following
are only packaging or read-only checks, never needed to run F5.

    python -I scripts/kagari_r8/pack.py R7.glb native.glb R8.glb
    python -I scripts/validate_glb.py --embedded-textures R8.glb
    blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 4 -P scripts/kagari_r7/reimport.py -- R8.glb <SHA256> reimport.json
    blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 4 -P scripts/kagari_r8/extras.py -- R8.glb <SHA256> extra.json
    python -I scripts/validate_rig.py R8.glb --original input/poc01/female/Superhero_Female_FullBody.gltf --json r8-rig.json
    python -I scripts/kagari_r7/check_channels.py R6.glb R8.glb reports/kagari_r7/legacy-r6.json r8-rig.json
