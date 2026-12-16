# Kagari R7 • Goal V1.2 head-to-toe fit
**Current draft: R7, not final.** [R6 source](https://github.com/rua-den/ash-asset-lab/commit/bc9233797bcdf7542e6fa5cc3593cec49050a503)
→ three independently authored Blender MCP contributions → one runtime model.
Open `godot_scratch/project.godot` and press **F5**. No CMD, authoring tools
or manual downloads. To inspect in Blender after F5, import
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb` (compatibility filename).
SHA-256: `453f1558ddc01cd5b746fa4011a867ff93f7b45d6dfe141a5f9ba84b8f425672`.

### Visual comparison: R6 vs actual R7 GLB vs Goal V1.2

[Front face](../../reports/kagari_r7/head.jpg) · [¾ face](../../reports/kagari_r7/head3.jpg)
· [Front silhouette](../../reports/kagari_r7/front.jpg) · [Back](../../reports/kagari_r7/back.jpg)
· [Sprint](../../reports/kagari_r7/running.jpg) · [Godot](../../reports/kagari_r7/studio.jpg)

Same 1920×1080 Blender 4.3.2 orthographic viewport and unretouched crop per
model pair, Standard transform, textured solid Workbench with paint.sl.
Face: rest front and −39°. Standing: Idle_Loop 12%; sprint: Sprint_Loop 20%.
Owner artwork differs in perspective, pose and light. Subjective estimates
from the team, in the rubric order below (not percentages of test cases):

| Candidate | Breakdown | Visual estimate |
|---|---|---:|
| R7 face, front | 23 + 22 + 18 + 17 + 9 | 89% |
| R7 face, ¾ | 22 + 22 + 17 + 17 + 8 | 86% |
| R7 overall | 18 + 15 + 12 + 8 + 9 + 11 + 10 | 83% |

**Face 87.5%, overall 83%. Neither reaches 97%.** The head has seated
eyelash roots, reshaped lids, eyebrows, nose, lip corners, cheek planes and
layered temple locks. Strand groups, inner eyelids, upper-lip shelf and the
far inner hood remain more angular than the painting. The collar now has
three folded rolls, a linen throat, overlap, turned shoulder seam, engraved
clasp and rear tab, but the rolls are too regular and need more organic fall.
The correct-side satchel, thigh straps, wrist wraps, knee pleats, boot welts,
woven train and thorn-cross back embroidery are now in one file. The side
sprint still reads as a narrow curling ribbon rather than the wide sail in
the design. The stance/fists are from the preserved clips, not the neutral
art pose. No changes to combat logic, camera controls, bow or clip timings.

### Evidence and tradeoffs

- [Runtime](../../reports/kagari_r7/runtime.txt): Godot **4.8** Linux X11,
  software OpenGL, 53-clip sandbox and eight Motion Studio actions; the
  studio header still has its pre-existing static 4.7.2 label. F5 rebuilt
  exactly the tested bytes. No physical Windows, FPS or animation sign-off.
- [Lock](../../reports/kagari_r7/rig-lock.json) and [embedded asset check](../../reports/kagari_r7/embedded.json):
  22 meshes, 65 joints, 53 clips, 13 morph targets. 61,976 triangles vs
  57,107 (+8.5%, mainly hair, backing and folds); 93,330,376 bytes vs
  91,330,812 (+2.19%, with new packed surfaces). No FPS inference.
- [R7 reimport](../../reports/kagari_r7/reimport.json): same 658 pose samples as R6.
  No sampled hair vs outer hood/eyes or train vs boots, welts, pouch, straps,
  wraps. Strap/body poses 652→46, hardware/body 658→13, pouch/body 56→45,
  glove/pouch 4→2. The first integration regressed to 186 pouch/body poses;
  its laterally offset bag was rejected and the mounting changed. A first
  train test clipped boots in three poses and was rejected. Residual fitting
  overlaps include hip flexion and walking. Not an all-garment collision pass.
- [R6 legacy report](../../reports/kagari_r7/legacy-r6.json) / [R7 legacy report](../../reports/kagari_r7/legacy-r7.json):
  both FAIL the same joint-only rule. The independent channel check below
  confirms the 69 original weight channels on the three morph meshes.

### Artist replay

Use a new empty Blender 4.3.2 GUI with the [Blender MCP add-on](https://github.com/ahujasid/mcp-for-blender/tree/4cae3ff6fd797c89a04a954a27f837d7dbcebc78).
The module [replay.py](replay.py) exposes a convenience function for
`execute_blender_code`: load the function into the clean session and call
`replay(absolute_R6_glb, absolute_scripts_kagari_r7_folder, new_native_glb_path)`.
Apply [face](face.py), [outfit](outfit.py), [yoke and train](yoke.py) once,
in that order. The reviewed file was made through those three MCP payloads
and a native static GLB export, not headless model editing. Use the lock
and checks below; export naming/compression can vary across installations.
No new third-party asset or external image generator is used.


Authoring and test tools for the review branch. This is an Asset Lab draft;
Kagari B on main and production ASH remain untouched. No release/merge gate.

## Plan and review protocol

- Start from the exact runtime GLB of [R6](../kagari_face_viewport/R6.md).
  Lock its 65 joints, 53 clips, 9 train, 2 mantle and 2 sleeve morph targets.
  Base D and the common 3,977,656-byte overlay remain byte-identical; the
  disposable suffix changes instead of storing a second runtime model.
- Three Astra 6.3 Extra High agents, each in its own live Blender MCP GUI
  session. Face: four head/skin meshes. Outfit: 14 torso/limb/gear meshes.
  Orchestrator: four hood/cowl/mantle meshes, integration, regression and
  publishing. No shared writable Blender scene. Reapply each isolated pass in
  one clean GUI through MCP; no headless modelling or 2D overpainting.
- Inspect exact runtime reimports under the same camera, studio and crop,
  against [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/).
  Face score is a visual estimate, not a metric: proportions 25, eyes and
  expression 25, hair 20, hood/collar/clasp 20, surface 10. Separate
  head-to-toe rubric: face/hair 20; hood, cowl and mantle 18; torso 15;
  arms 10; belt/pouch 12; legs and boots 13; long cape 12.
- R6 starting estimate: front 81, ¾ 79 = 80 face; 16+10+10+7+6+9+8 =
  66 overall. Check front/three-quarter/profile/back, running, jump and
  arm-raising poses. 97% is the target for both, not a technical test result.
- Review collisions and motion at every checkpoint. Keep one pull-and-F5
  runtime, the 1920×1080 controls and Motion Studio. A Linux/X11 run does not
  verify Windows GPU performance or human motion acceptance.

## Reimport evidence

[Exact R6 baseline](../../reports/kagari_r7/baseline-R6.json) covers 658
samples in Blender 4.3.2: three fractions of all 53 clips plus each integer
Blender frame of 16 selected movement, action and idle clips. Contact counts
are triangle-pair overlaps including hidden seams, not observed visual defects.
The script fails when hair intersects the outer hood or eyes in a sample.
Other contacts are reported, not silently discarded or classified as passes.
Use the same version and scene frame rate before comparing samples.

Run these developer checks only after making a native export via the live
Blender MCP session. Playing the bundle does not require these steps.

    python -I scripts/kagari_r7/lock.py R6.glb native.glb review.glb
    python -I scripts/validate_glb.py --embedded-textures review.glb
    blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 4 -P scripts/kagari_r7/reimport.py -- review.glb <SHA256> reimport.json

The legacy joint-only validator returns nonzero on R6: it treats the mesh
targets of shape-key weight channels as invalid bones. Keep the raw result;
do not change the checker, discard errors or classify its exit as green.
For both GLBs, run its original command with the same Quaternius source:

    python -I scripts/validate_rig.py R6.glb --original input/poc01/female/Superhero_Female_FullBody.gltf --json r6-rig.json
    python -I scripts/validate_rig.py review.glb --original input/poc01/female/Superhero_Female_FullBody.gltf --json review-rig.json
    python -I scripts/kagari_r7/check_channels.py R6.glb review.glb r6-rig.json review-rig.json

The additional check requires precisely the same three weight-target nodes,
same skeleton and channel report, normalized in-range skinning, and exact
original animation structure and binary prefix. It checks the cardinality of
each non-skeletal channel against its target mesh. It is separate from the
legacy validator.
