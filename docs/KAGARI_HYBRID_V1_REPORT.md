# Kagari Hybrid V1

**Status** Experimental Blender and Godot candidate for owner review. The rig and interchange checks passed. The pose-clearance, production weapon fit, target-hardware and commercial-use gates are open.

Source branch `experiment/kagari-tripo` at `7cae9bf4514d2741121e6dc2adac7bbd3e03a552`. The approved [goal board](art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png) governs likeness, palette and costume. It appears above the rendered comparisons in the [review board](../output/kagari_hybrid_v1/comparison_board.png).

## Source audit

Blender 4.3.2 imported the original FBX as one mesh at 0.15 m tall. The mesh had 17,038 vertices, 16,986 quads, 43 triangles and 34,015 triangles after triangulation. It used one material, one UV layer, split custom normals and four 4096×4096 JPEG maps. The base-color map imported as sRGB and the three data maps as Non-Color. The audit found 83 boundary edges, one additional non-manifold edge and no zero-area faces or manifold winding mismatches.

One connected component held 16,949 vertices. Four tiny components accounted for the other 89. The hood, hair, face, sleeves, hands, mantle, cape, tunic and boots were largely joined. The eyes and lip definition came primarily from the atlas across a shallow modeled face, with no separately articulated eyeballs. A direct loose-parts separation could only recover the small fragments. The packed source working copy preserves the import at its original size. The baseline images stage it at 1.73 m under the shared review lights. The source file hashes and linked texture slots are recorded in the [mesh audit](../output/kagari_hybrid_v1/mesh_audit.json).

## Face, costume and rig

Three approaches were rendered in Blender from the same close-up cameras. A reworked the Tripo surface and replaced the painted eyes with geometry, but its flat mouth and shallow orbital region persisted. B fitted the existing Quaternius face, eyelids and two eyeballs into a new hood aperture. C rebuilt the conformed head with a local voxel surface reconstruction. It softened the lips and eyelid contours and needed new facial UV work. B gave the clearest mouth and eye shape at both angles and was selected. See the [face trials](../output/kagari_hybrid_v1/face_trials.png).

The fitted face has a tapered jaw, adjusted chin and lip projection, thinned brows and a head-to-neck skinning transition. The new hair cap and swept clumps provide actual bang and side-lock geometry. The shape still reads as stylized, especially around the eyelids and hairline. The hood opening uses interpolated cut edges and a turned return strip. A fitted charcoal neck binding covers the lower aperture transition.

The mesh retains the Tripo mantle, drape, tunic, belt, boot folds and ivory forearm wraps. A cut along the cape and sleeve join allows the drape to follow the torso independently of the arms. The cape side folds were moved aft for clearance. Quaternius hands with the original finger influences replace the fused Tripo fingertips. The original boots received localized sole and ankle changes. Atlas regrading retains fabric folds, stitching and wear. The revised 2K albedo, roughness, metallic and tangent normal maps reduce plastic sheen. A positive-Y versus inverted-Y render was inconclusive at the retained normal intensity, so the FBX tangent convention was preserved. The asset uses one outfit atlas across the cape and body. See the [material audit](../output/kagari_hybrid_v1/material_audit.json).

Anatomical landmarks and normalized regional weights fit the A-shaped outfit to the original Quaternius rest skeleton. The Blender skeleton fingerprint matched before and after. The build locally decimates the donor brows and hand copies. The outfit was not globally remeshed or decimated. The existing UAL clips drive the rig. One garment morph folds the cape for `Roll` and `Roll_RM`. It uses those existing clip timelines and adds no bone animation.

## Verification

| Check | Measured result |
| --- | --- |
| GLB budget | 39,858 triangles, 8 skinned primitives, 6 materials, one skin, 7 embedded images at up to 2048 px. Passes the hard limit and exceeds the preferred 30–35k range. |
| Quaternius rest rig | 65 joints, unchanged hierarchy, maximum joint position error 0.0000012 m versus the original glTF. The full left and right hand rest matrices match the existing candidate. |
| Skin weights | Zero unweighted vertices. At most four influences per vertex in the editable Blender asset and exported GLB. |
| Animation parity | 45 clips and 8,775 bone channels match the existing candidate. Key times, translation and scale match exactly. Maximum rotation difference is 0.000000042 rad. Two separate roll-specific morph channels validated. |
| Godot playback | The isolated Godot 4.7.2 scene loaded all 45 clips. Five samples per required clip confirmed bone motion for idle, walk, sprint, sword attack, roll, spell and hit. The head rest joint measured 1.5496 m on world Y. The roll fold reached a Godot blend-shape weight of 1.0. |
| Local performance | Mesa llvmpipe, Compatibility, 960 × 720. 216 frames across idle, jog and crouch. Mean 20.34 ms (49.15 FPS), p50 19.39 ms, p95 27.59 ms. Godot reported VSync mode 0 and the software driver reported that it cannot change VSync mode. |
| Cape clearance | Up to 184 contacting sampled cape triangles in attack and 241 in roll, out of 12,099 checked. The lowest sampled roll hem point improved from −0.468 m before the corrective to −0.195 m. The widened fold reduced the worst roll contact count from 487 in the first corrective trial to 241. |
| Video | 208 viewport frames from the imported Godot scene, 24 FPS, 960 × 720, 8.67 seconds. |

See the [independent GLB check](../output/kagari_hybrid_v1/validate_glb.json),
[rig check](../output/kagari_hybrid_v1/validate_rig.json),
[animation parity check](../output/kagari_hybrid_v1/animation_validation.json),
[Godot measurements](../output/kagari_hybrid_v1/godot_validation.json)
and [quality gate](../output/kagari_hybrid_v1/quality_gate.json).

The first fused build stretched the cape and sleeves across moving limbs. The cape split and donor hands removed much of that pull. The review renders still show rough transitions at the mantle and sleeve joins during attack and residual cape contact during roll. The outfit needs further seam and clearance work. The pose audit samples nine frames per clip and uses Blender surface BVH overlaps below the shoulder attachment. This counts contact candidates, including tangency, and excludes self-intersections. Clearance still requires frame-by-frame visual review. See [pose audit](../output/kagari_hybrid_v1/pose_audit.json).

The matched-angle review includes front, three-quarter, side, back, face, hood and hair, isometric, attack, and roll, plus an actual Godot isometric gameplay-camera image. The Tripo source was unrigged, so it has no source attack, roll or Godot playback cell. The concept sits above the comparison as an authored reference with its own lighting and poses. The existing candidate and hybrid use the same UAL frames and matched Blender lighting and cameras. The video is rendered directly from Godot's isolated scene. See the [comparison board](../output/kagari_hybrid_v1/comparison_board.png) and [animation preview](../output/kagari_hybrid_v1/animation_preview.mp4).

The lab rig has hand bones but no production socket offset or weapon mesh. The unchanged hand rest matrices and sampled hand poses establish the available attachment compatibility. The in-game grip needs a test with the production socket and weapon. The target NVIDIA RTX A1000 Mobile was unavailable. The recorded software-renderer timing is a local benchmark only.

## Reproduce

Use Blender 4.3 or compatible, Python with NumPy and Pillow, Godot 4 with a rendering display, and FFmpeg. From the repository root, run:

```sh
scripts/kagari_hybrid/run.sh
```

The runner optionally accepts the existing procedural candidate's `.blend` and GLB as its two arguments. With no arguments, it builds the procedural comparison from the checked-in Lab inputs in a scratch directory. The experiment imports the existing Tripo FBX without making a Studio request. It saves an editable and packed `kagari_hybrid_v1.blend`, `tripo_source_working.blend`, `kagari_hybrid_v1.glb`, and regenerated maps under `output/kagari_hybrid_v1/`. The binary Blender projects, GLB and derived maps follow the repository's generated-file conventions. Lightweight evidence and audit records are tracked.

## Provenance and rights

The Tripo Studio FBX and all maps were supplied on the experiment branch in the matched folder `input/female warrior 3d model/`. The archive identifier is `e7fe64b5-5787-435e-96db-c3b51b0bf863`. The experiment notes describe a goal crop and proposed Smart Mesh Nexus v2 settings. The repository has no generation receipt that confirms the actual settings, plan or entitlement associated with this export. Commercial-use eligibility is unverified. No new Tripo generation was requested. The Quaternius body, texture inputs and Universal Animation Library 1 Standard have documented CC0 provenance. See the [source register](ASSET_SOURCES.md) and [experiment notes](KAGARI_TRIPO_EXPERIMENT.md).
