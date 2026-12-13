# Kagari Goal Model V1 — implementation report

Branch `feat/kagari-goal-model-v1` · 2026-12-13 UTC

The technical candidate gate passed. Godot imported and rendered the same exported GLB in the scratch project. Owner visual approval and ASH gameplay integration remain open.

| Revision or binary | Pinned identifier |
| --- | --- |
| Rebuilt Phase 2 baseline | `00ee58139d88e5cb65ce81b9e69033bedd9668f6` |
| Branch tip at handoff | `b6c15edbcaac4e2c79017c62332ddaa8015ed486` |
| Validated candidate source | `dad1d42bde148fc82c625962348faca1ec3603bb` |
| Baseline GLB SHA-256 | `676b77c31bb92dd74842b1a50b85cddf806cfba3bb19074fabe870a3cdc1df68` |
| Candidate GLB SHA-256 | `51a55d8e3510e544dfb512236558d10313b90186970bcd27e80c377c4ac29ec5` |

## Technical validation

| Check | Local result |
| --- | --- |
| Regression suite | 9 of 9 passed. The existing-output runner check, malformed GLB check, invalid texture source check and Phase 2 baseline gate each exited with status 1. |
| Blender | 4.3.2. Built, reopened, exported, audited and rendered nine 512 × 512 EEVEE views at 16 samples. Build 16.02 s, including 12.22 s for export. |
| GLB | 30,317 triangles, 11,118,280 bytes, 11 materials, 25 primitives, 1 skin. The independent validator accepted the structure and all embedded texture references. |
| Skeleton and weights | All 65 original joints and parents preserved. Worst rest-position error 1.2e-06 m. Zero unweighted vertices in the costume audit and zero unweighted exported vertices. Blender audit max 4 influences. |
| UAL | 45 clips and 8,775 target channels. Zero invalid or foreign targets. All 8,775 corresponding baseline and candidate channels had identical target paths and key counts. The exporter used different interpolation labels on 3,261 channels. Across the union of key times and their midpoints, the maximum translation or scale delta was 8.62e-07 and the maximum rotation delta was 1.85e-06 rad. The clip durations matched. |
| Textures | All 6 images reopened packed and readable. The GLB contains 6 embedded images, up to 2048 × 2048. Godot resolved the skin, eye and hair albedo and the expected skin, cloth and leather normals. |
| Tunic | 4.91% worst of 45 clips at the standard sampling density. The limit is 5% at a 3 mm tolerance. |

The tunic uses four body-referenced flaps with separate front and back contours. The cloth and trim share skinning anchors, and the front hem opens around the hip crease. The boot strap edges follow cross-sections of the final decimated boot shell. The hood rim and piping follow the opening through its apex and close the visible gap above the bangs. The cloth normal uses a shallower, continuous weave and the tunic and boot trim have UVs.

The Quaternius inputs retain their CC0 provenance. The build uses fixed skin roughness and metallic values, geometric normals for the missing eye and brow maps, and packs the remaining textures. Blender reports the three absent source files while importing the unchanged upstream glTF. The reopened candidate and exported GLB contain no unresolved image references. [Asset sources](../docs/ASSET_SOURCES.md)

## Matched clipping audit

`00ee581` was rebuilt in a separate worktree. I audited the baseline, handoff and candidate with up to 12 unique integer frames per clip. The rebuilt baseline and candidate have identical frame lists across all 45 clips (514 clip/frame pairs each). Cells show the measured peak and its scene frame for each revision.

| Clip | Rebuilt baseline | Handoff | Candidate |
| --- | ---: | ---: | ---: |
| `Idle_Loop` | 2.43% @ 1 | 1.99% @ 1 | 0.58% @ 1 |
| `Crouch_Idle_Loop` | 29.61% @ 14 | 22.66% @ 33 | 0.82% @ 14 |
| `Crouch_Fwd_Loop` | 32.04% @ 10 | 23.48% @ 10 | 1.87% @ 10 |
| `Jog_Fwd_Loop` | 21.68% @ 9 | 8.64% @ 15 | 1.05% @ 23 |
| `Sprint_Loop` | 37.22% @ 11 | 13.20% @ 11 | 0.70% @ 1 |
| `Roll` | 27.83% @ 14 | 29.44% @ 14 | 0.93% @ 1 |
| `Roll_RM` | 27.83% @ 14 | 29.44% @ 14 | 0.93% @ 1 |
| `Sitting_Enter` | 28.96% @ 24 | 16.94% @ 21 | 4.79% @ 12 |
| `Sitting_Exit` | 30.10% @ 10 | 28.27% @ 8 | 4.79% @ 18 |
| `Sitting_Idle_Loop` | 27.99% @ 19 | 13.32% @ 1 | 0.00% @ 1 |
| `Sword_Attack` | 14.40% @ 11 | 7.01% @ 11 | 0.93% @ 14 |
| `Swim_Fwd_Loop` | 21.04% @ 24 | 7.59% @ 27 | 4.91% @ 27 |

The candidate's other costume maxima in this audit were cape 4.70%, mantle 6.59%, hood 11.20% and fitted outfit 2.01%. The hood's hidden lower cowl overlaps the neck and shoulder layers. The nearest-normal proxy estimates penetration and can count contact with another limb. I also reviewed the silhouette and visible garment intersections across the Blender and Godot captures.

The supplemental audit evaluated every integer frame in 11 clips (400 clip/frame pairs), including the root-motion roll. The only dense sample above 5% was `Sitting_Enter` at frame 10, which measured 5.14%. That contact remains open.

| Dense clip | Frames | Peak |
| --- | ---: | ---: |
| `Sitting_Enter` | 32 | 5.14% @ 10 |
| `Swim_Fwd_Loop` | 33 | 4.91% @ 27 |
| `Sitting_Exit` | 25 | 4.79% @ 18 |
| `Crouch_Fwd_Loop` | 49 | 2.34% @ 15 |
| `Roll_RM` | 36 | 1.75% @ 22 |
| `Roll` | 36 | 1.75% @ 22 |
| `Crouch_Idle_Loop` | 71 | 1.17% @ 16 |
| `Jog_Fwd_Loop` | 23 | 1.05% @ 12 |
| `Sword_Attack` | 37 | 0.93% @ 12 |
| `Sprint_Loop` | 17 | 0.93% @ 12 |
| `Sitting_Idle_Loop` | 41 | 0.00% @ 1 |

![Rebuilt baseline above candidate, front, three-quarter, side, back, attack and roll](kagari_goal_evidence/blender-comparison.png)

![Baseline and candidate hood detail](kagari_goal_evidence/blender-hood.png)

## Godot runtime

Godot 4.7.2 ran with the OpenGL Compatibility renderer on Mesa llvmpipe at 960 × 600. Both runs set Mesa `vblank_mode=0`, used Godot’s `--disable-vsync` flag and ran with no engine FPS cap. Each run sampled 216 rendered frame intervals after warming up idle, jog and crouch. The hardware uses software rendering. ASH performance on the target RTX A1000 and integration in the game remain unmeasured.

| GLB | p50 | p95 | Mean FPS |
| --- | ---: | ---: | ---: |
| Rebuilt baseline | 15.14 ms | 25.67 ms | 57.68 |
| Candidate | 16.05 ms | 24.75 ms | 57.58 |

The scratch project verified 65 joints, all 45 clips and 11 runtime materials. The gameplay capture uses an orthographic camera. The playback video covers idle, jog, crouch, roll and attack at that gameplay scale.

![Godot pose and gameplay captures from the candidate GLB](kagari_goal_evidence/godot-poses.png)

[Gameplay playback video](kagari_goal_evidence/godot-gameplay.mp4) · [Candidate gate JSON](kagari_goal_evidence/quality_gate.json) · [Candidate clipping JSON](kagari_goal_evidence/candidate_audit.json) · [Baseline clipping JSON](kagari_goal_evidence/baseline_audit.json) · [Godot measurements](kagari_goal_evidence/godot.json)

## Remaining visual differences

- The supplied Quaternius head now has softer scripted proportions, lighter brow treatment, lips and freckles, but its topology remains stylized/angular compared with the realistic adult face in the goal.
- Hood, mantle and cape folds, sigil and hem wear are present, but the cape, hood and mantle remain simpler and cleaner than the painted goal. Cloth texture and wear are subtle at rendered scale.
- Tunic and trouser seams were added as separate skinned geometry. The side flaps, wraps and closures still have fewer painted layers than the concept; knee/shin guards were not added because the measured tunic clipping is already near the 5% limit.
- The hip pouch is now a rounded lofted pouch with flap, strap and brass clasp, but it is partly hidden behind the sword hand and belt framing in the detail view.
- Boots now have separate block heels, sole welts and calmer leather response, but their proportions and finish remain simpler than the painted reinforced lace-up reference.

The latest full run has empty build errors and `technical_candidate_pass=true` at 31,890 triangles and 4.906542% worst tunic clipping. The 65-joint skeleton and 45 UAL clips are unchanged. Visual owner approval, runtime approval and Gold Master approval remain open.

[Approved concept board](../docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png)

## Reproduce

From the repository root on Linux, substitute fresh output directories and the rebuilt baseline render directory.

```bash
python -I scripts/kagari/test_quality_gate.py
KAGARI_RENDER_RES=512 KAGARI_RENDER_SAMPLES=16 \
  scripts/kagari/run_all.sh /absolute/new-candidate-dir /absolute/baseline-renders
vblank_mode=0 godot --path godot_scratch --rendering-method gl_compatibility --resolution 960x600 \
  --disable-vsync --audio-driver Dummy -- \
  --glb=/absolute/new-candidate-dir/kagari_goal_v1.glb --out=/absolute/new-godot-dir --video-frames
ffmpeg -framerate 24 -i /absolute/new-godot-dir/video/%05d.png \
  -c:v libx264 -pix_fmt yuv420p /absolute/godot-gameplay.mp4
```

I ran the Bash entry point with local Blender and Godot. The PowerShell entry point was updated alongside the Bash runner. This run covers the Linux entry point. The Blender and GLB binaries are regenerated locally.
