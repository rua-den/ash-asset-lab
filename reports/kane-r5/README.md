# Kane R5 FitG, isolated asset lab handoff

**Playable technical PASS; art is not a declaration of Goal likeness.**
Import `input/kane/r5/Kane-Godot/project.godot` with Godot 4.8 and press F5. No external download or CMD. `Kane.tscn` loads local `res://KaneR4/Kane-R5.gltf`. The committed multi-buffer glTF has byte-identical decoded views and textures to the self-contained authored GLB (SHA-256 `e607498f5dfe73eab9b87e10fb7fc8f30b2a055d11ec173cce9bd5c22c74868d`). This is a standalone preview, not an edit or merge in the production game. Original lab F5 sources, owner baselines and E5C are left unchanged.

Download and open [Kane-R5-Compare.html](Kane-R5-Compare.html) offline. It includes the six original Goal images and corresponding real Blender A2/R5 fixed-camera renders; use side-by-side or the Goal opacity slider. [Face](Kane-R5-Face-Views.jpg) and [body](Kane-R5-Body-Views.jpg) are quick comparison contact sheets. Portrait/illustration poses naturally differ and body painted props are not used for facial proxy measures.

## New modeling relative to CollarE

Actual Blender 5.0.1 GUI MCP geometry edits. SurfaceF changed jaw/neck, cheek and eyes using a continuous field on the mesh/morphs. Sculpted rear/side hair and individually tapered 66 actual nape locks, retaining A2 weights and right silver forelock. Refit shoulder arch and off-center scarf layers. FitG preserved that progress, revised facial regions where CollarE measured better, and aligned all three original metal/stone/brooch backing pieces rigidly rather than changing half a fastener. Retains existing topology (180,666 triangles, 21 primitives, six skinned meshes) and 2,048² face/hair textures. No gallery lighting or controls changed.

Measured held-out landmarks vs Goal at the original aligned source views:
- Mouth: A2 43.12 → FitG 7.69 px front; A2 45.71 → FitG 3.86 px profile.
- Nose tip: A2 61.97 → FitG 12.59 px front; A2 61.21 → FitG 10.31 px profile.
- Some measures do not improve: the front lower chin proxy changed from 16.97 to 20.37 px. Profile lowest chin mesh point is not a contour match to the illustrated chin mark. No likeness percentage or exact anatomical criterion claimed.

The rear locks still have a more regular shape than Goal, facial expression and jaw-neck contour are not exact, hard metal/armor edges remain, and fabric folding has not reached the drape in the drawing. Do not use this as art acceptance or physical Windows FPS proof.

Independent Godot 4.8 Linux check: 65 joints, names, parent indices, rest and inverse bind matrices exact. All 45 durations and loop modes identical. At start/mid/exact held end and near-wrap, 180 samples covering 360 root + hand world transforms, including rotation, scale and raw basis, zero maximum delta across fields. Stock QA scripts unchanged (2,121 canonical sampled poses, 572 helmet toggles). Native morph snapshots at 0 / 0.5 / 1 and helmet-hide verification. Dual stock and exact source-aware checks distinguish the old original label "KANE R4 PASS" from the current R5 model loaded. Platform performance not measured.

Inputs: original exact Asset Lab R5 kit `ea6e705bf99059d8a6868e6a5a2b2263b58894bd`, complete A2 glTF with all dependencies (the mentioned original editable R4 file is not tracked in this ref), and six Kane R3 Goal paintings from that kit. Input/art attribution and rig/animation/texture licenses are preserved at `input/kane/r5/Kane-Godot/KaneR4/Licenses`. Do not add generated `output/`, full renders, video or Blender backups to Git.
