# Kagari D: right thigh strap + face B

**Asset Lab review candidate.** The jump ribbon is repaired in the tested views. The expression is closer to the owner study, not an accepted likeness. No changes to production ASH REQUIEM or any animation track.

## Evidence

- [Blender face: exact D, B, owner V1.2, front and three-quarter](../../reports/kagari_strap_face/face-goal-comparison.jpg).
- [Graphical Godot jump: exact D vs B at 0.354 s](../../reports/kagari_strap_face/jump-start-godot-comparison.jpg).
- Reference: [owner V1.2 archived inputs](https://github.com/rua-den/ash-asset-lab/tree/ffd2357a81db3c8fe90bd49c62dc85434593a640/docs/art/characters/kagari/reference-v1.2), `03_Details/01_Face_Hood_Clasp.png` and `01_Standing/02_Front_Three_Quarter.png`. The evidence uses the actual provided artwork; it is not a new character identity/scar specification.

## Diagnosis and targeted repair

The airborne ribbon was not the calf, boots, or a jump keyframe. It was the **upper right thigh loop** in `K_LeatherRig`: at the reported Jump_Start pose its edge 89/90 linked a 100% left-thigh vertex to a 100% right-thigh vertex. Edge length 43.16 mm in rest became 275.87 mm at Blender frame 9.5 (6.39×).

The upper strip and its two piping circuits (276 authoring vertices, including 24 with opposite leg weight) now share uniform 98.2% right thigh / 1.8% pelvis, following the unchanged upper buckle's small pelvis fraction. All lower ring vertices, brass, trouser geometry and boot/calf components are preserved. The whole upper band follows one coherent skin transform. It remains close to/contacting the trousers; BVH overlap pair counts can rise as the band stays tight to the right leg. This is not a no-intersection certification.

| Exact sampled clip | Half frames | Severe frames in D → B | Worst edge extension D → B |
|---|---:|---:|---:|
| Idle_Loop | 121 | 121 → 0 | 91.1 mm → <0.001 mm |
| Jump_Start | 65 | 65 → 0 | 232.7 mm → <0.001 mm |
| Jump_Loop | 121 | 121 → 0 | 152.0 mm → <0.001 mm |
| Jump_Land | 62 | 62 → 0 | 185.0 mm → <0.001 mm |
| Sprint_Loop | 33 | 31 → 0 | 180.2 mm → <0.001 mm |

Severe means >2× edge length **and** >20 mm extension. These 402 evaluated poses use the authored timeline at half-frame intervals in Blender 5.0.1. At the matched actual Godot jump still, the D ribbon projects across the crotch and B's band follows the original right thigh outline.

## Face read

- Adjusted eye aim slightly inward and up from D, restrained upper lid and outer lash profile, lower internal brow and near-eye/cheek contours. Kept the original eye catchlight; chestnut irises are less bright amber. Softened the raised lip contour and locally separated lip and cheek tone.
- B retains the alert lid opening that the rejected first pass A made too heavy. Maximum displacement in face skin 2.3 mm, eye geometry 0.73 mm; hair, hood, nose identity and facial rig unchanged. Face albedo changes are in its existing facial UV patch, not the rest of the skin atlas. Only two base-color textures changed.
- The original stylized face, hair, neckline and rendering still differ from the supplied illustration. No facial animation, new scar, global material relight, or match percentage was claimed.

## Exact artifacts and regression

- D GLB `adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d`; D BLEND `ffac7cbd33e5e8715934a3a2b7fd7f1f45ffa7414ce8705280d359becfb88968`.
- B GLB `02390cd3f06907a20a97243500e7b6e765580cf1cd71ec14a29e9275bb462730`; B BLEND `7a43cf63759daf29481d08bd3c717e8e0a1cf95c47e850836f6630a89a466704`.
- Unchanged D prop/motion manifest SHA-256 `70e4527568ad01ec83bc32de65899f928bc7a88dac89e738a9d34fa7414d165b`.
- All 53 clip descriptors and samples, the 65-joint rig/rest/inverse binds and other meshes are unchanged. Proven by a 74,897,360-byte exact D BIN prefix and allowlisted descriptor checks. B appends 1,421,896 bytes of mesh/skin/face textures. No animation is baked in the mesh delta. Fresh Blender GLB reimport confirmed 65 bones, 53 clips, all eight KGR clip durations and 41 active embedded images. Standalone GLB validator passed with embedded textures.
- Actual Godot 4.7.2 GL Compatibility, Linux X11/llvmpipe: same clips and clock; checked matching left/right thighs, right calf and Head transforms in both rendered scene instances before each screenshot; 161 raster motion samples plus five stills. Playback sampled source at 30 Hz and shown at 15 distinct frames/sec for 0.5×; no synthetic in-betweens. Separate jump clips are consecutive comparisons, not a stitched gameplay jump state machine. No physical Windows test.

## Reproduce

The exact frozen D assets and motion manifest are external inputs. This branch contains source plus two curated JPEGs, not model blobs. The tools do not change the historical F5 project or the currently pinned package.

```bash
p=scripts/kagari_strap_face
blender -b --python-exit-code 12 -P "$p/build.py" -- "$D_BLEND" "$out"
b="$out/KAGARI_STRAP_FACE.glb"
python "$p/finalize.py" "$D_GLB" "$out/native.glb" "$b"
sha="$(sha256sum "$b" | cut -d' ' -f1)"
python -I scripts/validate_glb.py --embedded-textures "$b" --json "$out/validate-glb.json"
blender -b --python-exit-code 12 -P scripts/kagari_goal_combat/reimport.py -- "$b" "$sha" "$out/reimport.json"
blender -b "$D_BLEND" --python-exit-code 12 -P "$p/strap_audit.py" -- "$out/before-audit.json"
blender -b "$out/KAGARI_STRAP_FACE.blend" --python-exit-code 12 -P "$p/strap_audit.py" -- "$out/after-audit.json"
blender -b "$D_BLEND" --python-exit-code 12 -P "$p/blender_views.py" -- "$out/blender-original"
blender -b "$out/KAGARI_STRAP_FACE.blend" --python-exit-code 12 -P "$p/blender_views.py" -- "$out/blender-refined"
python "$p/boards.py" "$out/blender-original" "$out/blender-refined" "$OWNER_FACE_SHEET" "$out"
godot --rendering-method gl_compatibility --audio-driver Dummy --path godot_scratch \
  --script "$PWD/$p/compare.gd" -- "$D_GLB" "$b" "$sha" "$out/godot-compare"
bash scripts/kagari_fit_v4/encode.sh "$out/godot-compare" "$out/jump-comparison.mp4" 15
```
