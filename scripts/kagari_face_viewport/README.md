# Kagari — face framing in a live Blender MCP viewport

> **Current draft:** [R17 studio wool, portrait and antique leather](../kagari_r17/README.md) is the F5 model. [R6](R6.md) and older checkpoints below are historical.
Draft Asset Lab review only. **B is still the sole baseline on main.**
This continues the authoring checkpoint of [#9 at 50a8eaf](https://github.com/rua-den/ash-asset-lab/commit/50a8eafd14a8328e35b33cdf0a678043e79850f8).
Neither the accepted B package on main nor production ASH REQUIEM is changed.

- [Front: B / new GLB / Goal V1.2](../../reports/kagari_face_viewport/compare-front.jpg)
- [Three-quarter: B / new GLB / Goal V1.2](../../reports/kagari_face_viewport/compare-threeq.jpg)
- Full GUI: [B front](../../reports/kagari_face_viewport/B-front.jpg), [B 39°](../../reports/kagari_face_viewport/B-threeq.jpg), [new front](../../reports/kagari_face_viewport/final-front.jpg), [new 39°](../../reports/kagari_face_viewport/final-threeq.jpg)

## Review locally

Pull the draft branch, open `godot_scratch/project.godot` and press **F5**.
The 1920×1080 viewer reconstructs one file on demand:
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. No manual build or CMD.
For Blender use **File → Import → glTF 2.0** on that file.
SHA-256: `c2e1ea5b1b2e0e83353824686a61bcf7448557af7e3c3c7bda4969c02f4392c6`.
The editable Blender checkpoint is local only per the storage policy.

## What changed

- Retained B's head joint and existing hair crown. Replaced the front and
  side spikes with swept overlapping locks; a single longer central lock,
  cheek framing and a denser tapered nape replace the visible temples.
- Reworked the existing hood opening, brow projection, crown and interior
  read. Three isolated material variants keep the original texture maps
  without recoloring the shared cloak, trousers, collar or shoulders.
- Softened the jaw, lips and nose, rebalanced the iris and brows, opened
  the upper lid and reduced the flatness of the facial albedo. Synchronized
  41 duplicate groups on the lower face: draft #9 had split coincident UV
  vertices by up to 1.56 mm, visible as a pale line under the chin.
- An early revision pinched the opening into a W and two triangle pairs
  showed hair poking through the outer shell. Both were revised before
  freezing. The final GLB still reads as a game model. Side locks and lid
  edges remain more geometric than the illustration; the collar, clasp,
  seam finish and folds are not matched. No numerical likeness verdict.

## Provenance and evidence

Blender 5.0.1 GUI, Linux/X11. The [owner's original Goal](../../docs/art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png)
was open in the adjacent Blender Image Editor. Connected via local stdio MCP
to the [upstream server and matching add-on](https://github.com/ahujasid/mcp-for-blender/tree/4cae3ff6fd797c89a04a954a27f837d7dbcebc78).
Session sequence: initialize, tools/list, get_scene_info, execute_blender_code
for edits, and look (viewport/material) for inspection. No cloud model,
external asset provider or 2D replacement of viewport imagery.

The two boards compare actual GLB imports, not just the authoring file.
B and the new GLB are both in rest pose with tracks muted, ortho view
distance 0.415, center (0, −0.024, 1.64), azimuth 0° / −39°, Standard
transform, forest studio light rotation 0.17. Within a row the two viewport
captures have identical crops. Goal is a scaled crop of the original image;
it has a different pose, perspective and lighting.

- [Exact B lock](../../reports/kagari_face_viewport/exact-b-lock.json):
  B's complete binary chunk, nodes, skin and 53 animation streams are
  preserved. Original hood indices, UVs and weights are unchanged. No
  replacement of the jump strap, collar or boots. Compared decoded RGB of
  the body albedo against B: changed pixel bounds (0, 101, 760, 716)
  (left/top inclusive, right/bottom exclusive), inside the face window.
- [Fresh Blender reimport](../../reports/kagari_face_viewport/reimport.json):
  65 bones, 53 clips, 41 embedded images. At rest and 159 sampled poses
  (0, 50 and 99% of each clip), no triangle overlaps between the hair
  and the outer hood or eyeballs. Not a full motion or collar-clearance
  certification.
- [Runtime checks](../../reports/kagari_face_viewport/runtime.txt):
  GLB validator, Godot 4.7.2 Linux/X11 software OpenGL cold F5 path and
  Motion Studio controls. No claim of physical Windows or GPU performance.

## Authoring sequence

Start in Blender with a fresh import of [exact B](../../docs/KAGARI_CODEX_HANDOFF.md);
mute all NLA tracks and clear the active action. Apply `refine.py`'s
`apply()` to recreate the earlier draft. Keep an unmodified second import
of B in a scene named `B` (import it after the working copy so unnumbered
object names are the working copy). Run `frame.py` in the work scene via
MCP, inspect both angles and save a local .blend. The live edits cache
the pre-frame data until the scene is reloaded; do not apply them to a
finished GLB. Repack the two facial base-color images, then export the
active scene as GLB with skins and no animation bake.

Use the scripts below with the exact B and new native export. Rebuilt
outputs can differ by Blender version and image encoding; only the package
in this branch is pinned.

```text
python -I scripts/kagari_face_viewport/finalize_frame.py B.glb native.glb review.glb
python -I scripts/validate_glb.py --embedded-textures review.glb
blender -b --factory-startup --disable-autoexec --python-exit-code 4 -P scripts/kagari_face_viewport/verify_frame.py -- review.glb <sha256> reimport.json
godot --path godot_scratch -- --verify-sandbox
godot --path godot_scratch res://kagari_motion_studio.tscn -- --verify=controls
```
