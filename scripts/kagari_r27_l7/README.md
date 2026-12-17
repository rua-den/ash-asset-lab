# Kagari R27-L7 • lower eyelid checkpoint
**Preview branch only.** Open `godot_scratch/project.godot` in **Godot 4.7.2**
and press **F5**. No CMD, ZIP, model picker or asset build. The unchanged
1920×1080 Motion Studio and its controls remain accessible.

- [R25 / L7 / original Goal V1.2 frontal face and both eyes](../../reports/kagari_r27_l7/front-and-eyes.jpg)
- [Same-camera front and both ¾ views](../../reports/kagari_r27_l7/front-and-threequarter.jpg) · [Independent art review](../../reports/kagari_r27_l7/independent-art.md)
- Prior draft: [R25 8fe3787](https://github.com/rua-den/ash-asset-lab/tree/8fe3787dcf70292c778a43b6061e5bd124c2d08a).
  The left/front on [Goal V1.2](../../docs/art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png) is the likeness reference; angled renders check naturalness.

Astra 6.3 Extra High authored the lower eyelid in **live Blender GUI via
Blender MCP**, with separate independent visual review. The raised inner
dip and eased outer third create a slightly softer lower curve; the center
moves only about 0.125 mm in the measured front geometry. Existing lower
lash roots follow their actual lower face hosts, with only a small set of
lower blade tips reshaped. No lower lashes were omitted. The upper arch,
lower-face volume, nose, lips and body are deliberately untouched in this
checkpoint. It is not a final portrait: whole-face visual estimates stay
in the same rough bands (~65% frontal likeness, ~70% three-quarter
naturalness, ~72% whole appearance). These are subjective comparisons,
not measurements; the earlier draft 91% estimate is not current.

## Exact runtime QA
- Reconstructed GLB SHA256:
  `b0207ed918d8ed4ac6f2166774b02012509501f9e194b0abc0a4f7348605c368`.
- [Authored lower scope](../../reports/kagari_r27_l7/live-author-receipt.json) and [transport scope](../../reports/kagari_r27_l7/scoped-transport.json).
  Same active face patch as L6; L7 adds only 20 tip vertex changes, one
  normal row and 24 lower-lash weight rows. Reuses the existing Head and
  neck_01 joints as measured at the real lower skin hosts. Globe/pupil,
  clothes, materials, UVs, body weights, all 65 bones, all 53 actions, all
  exact non-target streams and controller behavior are unchanged.
- [659 pose and aperture trace](../../reports/kagari_r27_l7/eye-motion.json) ·
  [lower durability](../../reports/kagari_r27_l7/lower-durability.json) ·
  [exact occlusion sample](../../reports/kagari_r27_l7/seat-occlusion.json):
  no new physical eye aperture gaps, new lash/globe contacts, face/lash
  self cuts or hair/hood contacts in sampled poses; selected prior
  distal-lash skin cuts no longer appear. One coarse optical-strip
  counter (Sprint frame 14) is retained in the raw log, not removed:
  [exact 408-ray attribution](../../reports/kagari_r27_l7/sprint14-attribution.json)
  confirms no formerly visible ray is lost; two lower rays now open
  while the same inherited lash still covers the sample between them. The [matched posed closeups](../../reports/kagari_r27_l7/sprint14-exact.jpg) show no new disconnected bright fleck or visible break.
- [Cold Full HD Godot 4.7.2 stable](../../reports/kagari_r27_l7/godot-4.7.2.txt), Linux/X11/llvmpipe: F5-equivalent with
  53 clips and eight Motion Studio interactions passed using this exact
  GLB. Not native Windows, a measured FPS result, or full dynamic
  silhouette approval.
