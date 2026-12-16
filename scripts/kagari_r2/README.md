# Kagari R2 • cape and motion revision

This is a separate Blender/Godot Asset Lab candidate. Do not replace historical V1,
frozen V2, R1, or any production ASH skin. The pinned visual goal remains
[`KAGARI_VISUAL_GOAL_V1.png`](../../docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png).
The goal is closer, not a likeness claim.

## What changed

- Recut the crimson back into a deeper, scalloped mid-calf silhouette with curved vertical
  folds, returns at the sides, and a fuller rear sweep. The stitched edge and embroidery
  move on the actual cloth UVs. Reduced the dye only in the long cape island; preserved
  the face, hood palette, shoulder mount and original actor.
- Replaced the two near-coincident sheets with a single two-sided fabric. The doubled
  lining flashed small pinholes while folding; it is not part of R2. Kept the hem in
  the baked cloth weave rather than adding coplanar fabric layers.
- Baked six cloth-only shape keys into 11 existing clips, with neutral cloth tracks in
  the other 34 so a clip change can't inherit the last shape accidentally. The attached
  end stays put and increasing lag and flare are visible toward the hem. Imported GLB
  carries the motion itself; the Godot test scene supplies only animation clock, preview
  sword and display. This is authored motion, not cloth physics. A hard animation cut
  isn't a simulated stop; the comparison uses a 0.40 s crossfade on both sides.
- Tightened and shifted the hip pouch slightly. Deep-body penetration dropped on the
  walk sample, but contact against the moving cloth forearm wraps remains.

## Reproduce and inspect

Blender 4.3.2 and Godot 4.7.2. Generate R1 with the pinned R1 scripts if it isn't
already available as the original delivered BLEND plus GLB. R1's verified GLB SHA-256 is
`13da4c7b1bc19dd43f7951839823542c0da5591e367c05c3ab1971dd7eb52c45`.
Run from the Lab root:

```bash
blender -b --factory-startup --python-exit-code 1 -P scripts/kagari_r2/build.py -- \
  --r1-blend /path/Kagari_R1.blend --r1-glb /path/Kagari_R1.glb --out /path/new_R2
python -I scripts/kagari_r2/verify_streams.py /path/Kagari_R1.glb /path/new_R2/Kagari_R2.glb /path/new_R2
python -I scripts/validate_glb.py /path/new_R2/Kagari_R2.glb --embedded-textures
python -I scripts/validate_rig.py /path/new_R2/joint_view.glb --original input/poc01/female/Superhero_Female_FullBody.gltf
blender -b /path/Kagari_R1.blend --python-exit-code 1 -P scripts/kagari_r2/audit_cloth.py -- /path/r1-cloth.json
blender -b /path/new_R2/Kagari_R2.blend --python-exit-code 1 -P scripts/kagari_r2/audit_cloth.py -- /path/r2-cloth.json
blender -b --python-exit-code 1 -P scripts/kagari_r2/present.py -- /path/new_R2/Kagari_R2.blend /path/new_R2/Kagari_R2_Studio.blend
bash scripts/kagari_r2/render_motion.sh /path/Kagari_R1.glb /path/new_R2/Kagari_R2.glb R2_SHA256 /path/new_video
python -I scripts/kagari_r2/summarize.py /path/r1-cloth.json /path/r2-cloth.json \
  /path/new_video/frames/godot-motion.json /path/new_R2/motion_streams.json /path/new_R2/QA.json
```

The R2 Blender 4.3.2 delivery GLB SHA-256 is
`e288dc4c63bf32c91237f89f156eef7350faf00fcfa30fa0386d67236e4addb6`.
Bind/weights checks use a joint-only view made *after* asserting exact skeleton, inverse
binds, body clip data and correct GLB morph target names; that intermediate is not
the gameplay export. The existing joint-only validator intentionally rejects raw mesh
morph tracks as non-joint targets, so it cannot validate the combined animation by itself.
No body stream was changed. Output is 38,971 triangles, 65 joints and 45 clips;
all 8,775 original joint streams are byte-identical. Authored cape weights are new,
not part of those 8,775 streams. No new outside assets or services; see
[R1 provenance](../kagari_r1/README.md#source-and-provenance).

Open the prepared studio file to render with F12. Space plays Idle_Loop. Mute both
current NLA tracks and unmute the same desired name on the armature and K_Cape shape
keys to inspect a different clip. Import the GLB as a separate asset in Godot, not in
the frozen V2 slot. Video requires a real renderer; Godot's dummy headless renderer
can't capture. The asset lab comparison ran on Linux Mesa llvmpipe, not Windows or
production ASH combat; 30 FPS is the video frame rate rather than a benchmark.

## Evidence

- 570 paired Blender half-frame samples per model across eight clips plus a separate
  real Godot playback. Cape/boot BVH contact frames: sprint 20/33 → 0/33; jog
  44/45 → 11/45; slash 42/73 → 7/73; ordinary walk 45/65 → 0/65; idle remains
  0/121. A remaining heel/cloth overlap at jog is not ruled out. The nearest-body
  proxy and BVH checks are not measurements of screen coverage.
- Fixed hem vertex set in pelvis-relative coordinates: sagittal motion across one
  sprint cycle increased from <1 mm to 111.48 mm, and jog to 88.16 mm. Godot
  sprint/jog cape weights match at clip ends. Original thigh origin endpoint gap
  remains about 7.7 mm (sprint) or 33.3 mm (jog); these are inherited body clips.
- In Godot the same 0.40 s blend is applied at the run-to-idle transition in both panes.
  Card order: rear 3/4 sprint, 0.60× jog for seam inspection, sprint → idle, slash.
  The slash has the same scratch prop on both sides and no combat logic.
- Remaining: jog/occasional slash contact, forearm wrap/pouch contacts, unchanged
  roll dynamics, no live cloth simulation, and the stylized face/drape still
  differ from the painted goal. No ASH integration, production, Windows/GPU or
  user appearance approval implied.
