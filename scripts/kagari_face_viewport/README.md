# Kagari viewport face review

Review-only iteration on exact Kagari B. Use this branch for comparison;
`main` remains the single accepted B baseline. No ASH REQUIEM change.

- [B front](../../reports/kagari_face_viewport/B-front.jpg)
- [Review front](../../reports/kagari_face_viewport/final-front.jpg)
- [Review three-quarter](../../reports/kagari_face_viewport/final-threeq.jpg)

These are native Blender 5.0.1 Linux viewport screen captures, with the
original two-angle Goal image open next to the model. Goal lighting and
materials are not the same as the preview environment; the pictures are not
a per-pixel score. Applied and tuned the existing E geometry/texture tools
through the live Blender session, after looking at B and the first pass.
The result tones down bright eye whites without copying reference iris
pixels, adjusts lower face/lips, lids and brows, and fills the front fringe.
The hair-card silhouette, hood opening/collar construction and the skin's
surface detail still differ substantially; no 95% likeness claim.

## Local review

On this branch open `godot_scratch/project.godot` and press **F5** as usual.
The single local review GLB is `output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`.
Open that file through Blender's glTF importer for further review. Original
B authoring and runtime are not replaced on main. No CMD or manual build for
the preview.

Exact review GLB SHA-256:
`aae80ada287013645b4d5d136643244fee8569dc7d0b1717f941facbd60722a1`.
The editable Blender scene was saved locally but is not checked into Git.

## Checks

- [Graft receipt](../../reports/kagari_face_viewport/exact-b-lock.json):
  exact 65-joint rig and 53 clip streams; all below-head body geometry/UV/skin
  matches the base as checked by the graft finalizer. Costume and strap
  primitives are not replaced. The shared texture is pixel-identical
  outside its facial edit window. GLB validator reported no errors.
- Fresh Blender GLB reimport checked 65 bones and 53 NLA tracks.
- Godot 4.7.2 Linux/X11, software GL: cold launch of default sandbox
  loaded the pinned GLB, verified the 53-clip inventory and exercised the viewer controls; motion studio exercised
  its eight clips, pause/replay/camera and bow scrub. The studio loader now
  uses the same verified single-bundle API instead of removed D-only
  constants. No physical Windows or full hair-intersection motion audit.

To author again, import exact B with animations muted while reviewing the
rest pose. Run `refine.py`’s `apply()` **inside the open Blender session**;
view front and around 39° before accepting. Save and repack the two edited
images as PNG, export a native GLB with skins and without baked animations,
then run `scripts/kagari_face_e/finalize.py B.glb native.glb review.glb`
to preserve original animation bytes. Only the exact checked-in package
is promised byte-identical to this review.
