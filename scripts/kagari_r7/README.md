# Kagari R7 • Goal V1.2 head-to-toe fit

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
