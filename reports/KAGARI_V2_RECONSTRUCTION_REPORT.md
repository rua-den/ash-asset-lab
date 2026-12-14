# Kagari V2 reconstruction report

**Status — technical candidate. Visual gate F remains open.** The side pouch still intersects the thigh in extreme animation samples. Close-up facial proportions and garment folds also need owner review against the GOAL. Owner visual approval is required before the model is locked.

## Reference measurement

![GOAL, CURRENT AFTER, and V2 at equal visible height](kagari_v2_evidence/goal-current-v2.jpg)

The GOAL is the supplied turnaround and the CURRENT AFTER is the refinement from `f7bb82b`. Before editing, I captured the CURRENT in a relaxed pose with open hands. The CURRENT and V2 use the same orthographic camera, framing, neutral lighting and presentation pose. For the board, I scaled the visible crown-to-sole height to 580 px and aligned the ankle midpoint. The GOAL still contains its original perspective, pose and light. Its landmarks and outline were traced by hand. Blender landmarks come from the projected rig and surface proxies, with the chin estimated from the head joint.

| Front image measurement, % of visible height | GOAL | CURRENT AFTER | V2 |
| --- | ---: | ---: | ---: |
| Hood crown to chin | 13.48 | 13.62 | 13.35 |
| Foot center separation | 20.65 | 15.80 | 15.85 |
| Ankle separation | 19.35 | 14.66 | 14.71 |

These measurements depend on the selected crop and the reference pose. The apparent head size also depends on the hood opening and dome volume. I narrowed the head locally and rebuilt the hood profile. The rig and rest scale were preserved. The comparison stance still reads narrower than the GOAL. Shoulder, elbow, wrist, waist, hips, knees, ankles and feet are recorded in the overlay data.

[Pre-edit overlay](kagari_v2_evidence/baseline_reference_overlay.jpg) · [Pre-edit landmarks](kagari_v2_evidence/baseline_reference_landmarks.json) · [Three-way landmark overlay](kagari_v2_evidence/reference_overlay.jpg) · [Silhouettes](kagari_v2_evidence/reference_silhouettes.png) · [Landmark data](kagari_v2_evidence/reference_landmarks.json)

## Visual review gates

Editable checkpoints A through E and their Blender contact views are in the delivery folder under `checkpoints/`. Gate F includes the editable runtime source and `checkpoints/kagari_v2_01_pieces.blend`, which preserves the full-detail pieces before runtime reduction and concealed-body optimization.

| Gate | Work and comparison to GOAL | Decision |
| --- | --- | --- |
| A · Anatomy | Subdivided the facial patch locally and shaped the orbits, lid planes, brow, nasal bridge and wings, cheeks, lips, jaw and chin. Narrowed the head envelope by approximately 3.1% with a tapered neck transition. Checked the softened shoulder, hip and ankle transitions in the neutral pose. | Kept the recognizable base, brighter skin treatment and gaze. Close-ups still read more stylized through the eyes and planar face than the GOAL. |
| B · Hood and upper cloth | Rebuilt the segmented fringe and skull-following textile loops, cut the opening back at the temples and added a lined edge. Replaced the two wing-shaped flaps with layered asymmetrical chest cloth, a separate high collar, aged clasps and a rear yoke. | The first pass exposed hair at the crown and a floated chest lap. B2 corrected both in neutral views. Sampled hair/hood contacts and shoulder overlap remain in the rig audit. |
| C · Torso and utility | Built defined chest, waist, side and center leather surfaces. Shaped the front seam and crossing panel edges in geometry. Replaced the diagonal strap with garment construction and added the rectangular belt frame, holes, ends, utility pouch and two thigh straps. | Moved the buckle forward to expose the center. The GOAL has tighter garment tailoring. The pouch fit fails the extreme-pose clearance check. |
| D · Hands, wraps, pants and boots | Kept open finger anatomy and skinning, added a separate fitted fingerless glove and exposed tips. Replaced uniform bands with overlapping thin bias-cut wraps. Added pant seams, hip and knee folds, kneepads, and layered boot toes, shaft, cuff, outsole and heel. | Shortened the inseam near the upper thigh to remove a visible fit problem. The knee panels read at midrange. Small boot and glove details depend on close view. |
| E · Cape and PBR | Shaped asymmetric downward folds, shoulder tension, darker lining and bound hem. Baked scan-based leather, wool-like weave, linen and brass material families with stitched normal detail. | Reduced the visible fabric repeat on pants and bright boot panel in the final export. The cape retains skinned folds and spreads too rigidly on a roll. |
| F · Rig, export and runtime | Reduced selected garment loops for LOD0 and normalized transferred weights. Compared GLB animation samples, measured body and cloth contact, and loaded the V2 asset in Godot's scratch harness and the ASH Training arena. | Rig, material and mesh contracts pass. Accessory clipping and production GPU profiling remain open. |

[Turnaround](kagari_v2_evidence/v2-turnaround.jpg) · [Face front and profile](kagari_v2_evidence/v2-face.jpg) · [Construction close-ups](kagari_v2_evidence/v2-construction.jpg) · [Deformation renders](kagari_v2_evidence/v2-deformation.jpg)

## Materials and license

Baked UV texture outputs use scanned albedo, roughness, metalness and normals where available. Linen and cape relief derives from the scanned color weave. The bake tints separate leather panels, adds stitching relief, and packs occlusion, roughness and metallic values into the GLB material textures. Roughness and metalness channels on tarnished brass survived import. The base skin and eyes remain from the licensed character base, with a brighter tinted skin bake. The hair uses the Lab's existing dark albedo and the rebuilt fringe geometry.

| Input | Usage | License and attribution |
| --- | --- | --- |
| Leather037, Fabric054, Metal032 | Leather, textile and brass source scans | CC0 1.0, ambientCG / Lennart Demes |
| Rough Linen | Wrap albedo and roughness | CC0 1.0, Poly Haven / Rico Cilliers and colormass |
| Superhero Female and Universal Animation Library | Skin, eyes, base anatomy, rig and animations | CC0 1.0, Quaternius. Existing repository provenance applies. |

The separate texture archive contains the exact embedded GLB images, the 512 px scan inputs, a glTF material-slot manifest and the source attribution. [Texture preview](kagari_v2_evidence/pbr-preview.jpg) · [Scan license manifest](../input/kagari_v2_pbr/LICENSE.txt) · [Asset sources](../docs/ASSET_SOURCES.md)

## Asset budget and deformation

| Metric | CURRENT AFTER | V2 runtime LOD0 |
| --- | ---: | ---: |
| Triangles | 38,202 | 39,643 |
| Exported vertices | 26,862 | 28,654 |
| Authored GLB material entries / primitives | 18 / 27 | 23 / 41 |
| Distinct imported material names | 14 | 18 |
| Embedded images | 11 | 27 |
| Largest embedded image | 2,048 × 2,048 | 2,048 × 2,048 |
| Estimated RGBA8 textures with mipmaps | 53.00 MiB | 74.33 MiB |
| GLB bytes | 12,653,748 | 16,109,796 |
| Rest joints / clips / channels | 65 / 45 / 8,775 | 65 / 45 / 8,775 |

V2 remains below the 40,000-triangle cap. The full-detail authoring build was approximately 45,754 Blender triangles. The texture estimate assumes one uncompressed RGBA8 allocation per embedded image and a full mip chain. It is an estimate of texture footprint, independent of Godot's actual GPU allocations. Runtime LOD1/LOD2 and material batching remain open.

The rest-rig validator found no missing joints, parent mismatches or tolerance failures. Maximum joint rest-position error was 0.0000012 m. All exported animation times and transform samples match CURRENT AFTER byte-for-byte across all channels.

Blender audited 514 poses over the 45 clips, with a denser pass on 11 higher-risk clips. Tunic nearest-body penetration was 1.75% in the regular pass and 2.80% in the dense pass. Peaks for the overlapping mantle lap, collar and pouch were 15.37%, 14.26% and 51.28% respectively. These are percentages of sampled accessory vertices on the inside of a body proxy. Intentional buried layers can count and the test does not capture all fabric collisions. The pouch contacts the thigh in extreme poses. Moving it outward and backward traded some swim and attack clearance for worse idle and locomotion fit. Hood-to-hair contact peaked at nine intersecting triangle pairs even after closing the crown breakthrough visible in the first B checkpoint. The cloak still needs a better roll response. These issues keep Gate F open.

[Animation sample comparison](kagari_v2_evidence/animation_comparison.json) · [GLB validation](kagari_v2_evidence/validate_glb.json) · [Rig validation](kagari_v2_evidence/validate_rig.json) · [Pose and contact audit](kagari_v2_evidence/kagari_goal_v1_audit.json)

## Godot gameplay-distance capture

![Kagari V2 in the actual ASH Training arena at idle and on a light attack](kagari_v2_evidence/ash-gameplay.jpg)

Godot 4.7.2 loaded the exported V2 character in ASH Training at game revision `a52334c945ce20f3d21f63dfc77f028a331fdbb7`. The temporary test harness injected the asset in memory, attached the existing weapon at `hand_r`, and fired `attack:light_opener`. The live orthographic camera recorded size 16.5, yaw 45°, pitch −52°, resolution 1280 × 720 and 65 bones. The ASH working tree was clean afterwards. The OpenGL renderer logged resource-release warnings at shutdown after writing both frames. Production Forward+ and the RTX A1000 4 GB configuration remain unmeasured.

Separately, the Asset Lab harness verified 18 material names and all required texture slots, including brass metalness. It sampled 216 intervals over idle, jog and crouch at 960 × 600 with VSync disabled. Mesa llvmpipe measured 41.0 FPS, 24.39 ms mean frame time, and 33.12 ms p95 in OpenGL Compatibility. [Godot benchmark](kagari_v2_evidence/godot-benchmark.json)

[Capture script](kagari_refinement_evidence/capture_in_ash.gd) · [Arena capture log](kagari_v2_evidence/ash-runtime.log)

## Reproduce and hand off

The authoritative Blender Python pipeline is unchanged as an entry point, with the V2 topology and PBR build incorporated on `feat/kagari-v2-reconstruction`. The packed Blender file is editable. The texture inputs needed to rebuild are versioned in the Lab. [Handoff](../docs/KAGARI_CODEX_HANDOFF.md)

```sh
BLENDER_EXE=blender bash scripts/kagari/run_all.sh /absolute/path/to/new-output
python -I scripts/kagari/test_quality_gate.py
```

For matching Blender evidence use `kagari_goal_render.py` with `--engine cycles --res 736 --samples 14` and `--views reference,front,side,back,threeq,rear_threeq,face_front,face_profile,collar,detail,pouch,hand,boots,sword,roll,combat,neutral`. Preserve the CURRENT source and GLB separately so later comparisons use the same baseline. The standalone delivery also holds the original baseline, full-size renders, editable review checkpoints and the PBR map archive.
