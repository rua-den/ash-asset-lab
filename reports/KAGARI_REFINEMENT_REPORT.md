# Kagari character refinement

The approved Kagari turnaround supplied the visual target. The recoverable baseline was Blender 5.3.1's latest editable Kagari face revision and its sibling GLB. The baseline and candidate were rendered using the same scene lighting and the same camera definitions. The concept panels use the supplied turnaround crops.

![Goal, baseline and refined character](kagari_refinement_evidence/goal-before-after.jpg)

## Geometry and material passes

| Pass | Changes and review |
| --- | --- |
| 01 · Silhouette | Locally narrowed the shoulder, waist, hip and thigh envelopes, eased the upper arm transition and reduced hand and calf bulk. The same rest-mesh fitting applied to the clothing and its body proxy. The neutral presentation relaxes finger curl. |
| 02 · Face, hair, hood | Preserved the revised gaze and brighter skin. Defined the bridge, cheek and jaw, lowered the outer brow slightly and used more varied overlapping bang ribbons. Rebuilt the hood with a fitted crown, wider arch, a neck fold and a 3 mm lining. |
| 03 · Tailoring and mantle | Added separately editable curved chest panels, a crossing welt, subtle waist ridges and low-profile knee reinforcement. Replaced the rigid shoulder shell with one draped lined fabric layer, a high leather collar and a paired brass hook. Visual review exposed shoulder breakthrough and prompted a shoulder ease correction. |
| 04 · Boots and cape | Replaced skin-derived feet with closed boot lasts, bevel-like profile rings, separate outsole and heel, upper toe seams, cuffs and fitted ankle straps. The cape drops toward the lower calf, with asymmetric weighted folds and a darker lining. Review prompted additional calf-top ease and lower cape clearance. |
| 05 · Accessories | Removed mirrored thigh gear and redundant red lines. Added asymmetric buckled thigh straps, layered waist keepers, a shaped pouch, overlapping fitted linen strips and wrist closure hardware on fingerless gloves. |
| 06 · PBR | Authored the refinement palette and packed baked color, normal and glTF roughness channels. The cloth weave and leather grain are reusable tiled maps. |
| 07 · Rig | Compared the model and exported clip data against the baseline. Ran the independent GLB/skin validators, sampled every clip in Blender, and reviewed idle, sword and roll poses. |
| 08 · Godot | Imported the exported GLB with the Asset Lab harness and checked the texture slots, skeleton, clips, and representative poses. See runtime evidence below. |

![Mantle, collar and boot detail comparison](kagari_refinement_evidence/detail-comparison.jpg)

![Relaxed idle, combat idle, sword attack and roll](kagari_refinement_evidence/pose-checks.jpg)

## Measured asset budget

| Metric | Baseline | Refined LOD0 |
| --- | ---: | ---: |
| Exported triangles | 32,181 | 38,202 |
| Exported vertices | 21,985 | 26,862 |
| GLB materials / primitives | 14 / 25 | 18 / 27 |
| Distinct imported material names | 11 | 14 |
| Embedded textures | 6 | 11 |
| Largest texture | 2,048 × 2,048 | 2,048 × 2,048 |
| Estimated RGBA8 texture allocation incl. mipmaps | 46.33 MiB | 53.00 MiB |
| GLB size | 11,309,736 bytes | 12,653,748 bytes |
| Rest-rig joints / animation clips | 65 / 45 | 65 / 45 |
| Exported animation channels | 8,775 | 8,775 |
| Hood width in rest-space bounds | 317 mm | 257 mm |
| Mantle width in rest-space bounds | 535 mm | 485 mm |
| Cape height in rest-space bounds | 1,052 mm | 1,106 mm |

Texture allocation assumes uncompressed RGBA8 and a full mip chain. Godot can allocate differently with texture compression and swizzling. The mesh meets the repository's 40,000-triangle cap. LOD1, LOD2 and a consolidated runtime atlas remain open. The 27 GLB primitives exceed the brief's aspirational 2–4 surfaces, so material batching and multi-character rendering deserve a target-device check.

## Animation and remaining issues

The independent validator confirmed the 65-joint hierarchy, rest positions, skin weight sums and valid joint indices. Exported time and transform samples for all 8,775 channels were byte-identical to the baseline, including root-motion tracks. The render-only relaxed hands pose uses the existing idle as its starting point.

The Blender audit sampled 514 frames across 45 clips and checked dense tunic frames in 11 higher-risk clips. Tunic penetration measured 1.75% at the normal sample rate and 2.80% in the dense pass, down from 3.27% in the baseline dense pass. No hood–hair triangle contacts appeared in the sampled poses. On the body proxy, sampled hood maximum fell from 11.46% to 6.97%, and cape from 4.70% to 3.08%. These nearest-surface checks can count buried waist layers and hardware. They do not measure fabric-to-fabric collisions or establish absence of visible clipping.

The mantle still has contact around the shoulder on hard landings (8.67% proxy worst). Belt, hardware, pouch and wraps retain overlaps in extreme jump, swim, stride and roll samples. The boot cuff can touch the trouser layer around deep flexion. The cape uses the existing torso and pelvis weights. It spreads in a roll and lacks simulated settling. At close range, the face, fringe edges and some garment transitions remain more stylized than the goal. The reference's back surfaces were interpreted with a plain red lining, subdued hem binding and no new emblems. Weapon geometry is supplied by the game rather than included in the character GLB.

Recommended follow-up is a targeted accessory clearance pass at the audit's peak frames, GPU profiling on the RTX A1000 Laptop at the game settings, and authoring LODs and a shared texture atlas after visual review.

## Reproduce

Run the Kagari pipeline from the Asset Lab root with Blender 5.3.1. The default palette is `docs/kagari_palette_refinement.json`. The build creates a packed editable `.blend`, a textured `.glb`, baked PBR PNGs and build metrics.

```sh
BLENDER_EXE=blender bash scripts/kagari/run_all.sh /absolute/path/to/new-output
```

For the extended evidence set, use `kagari_goal_render.py` with the same baseline and candidate settings, `--engine cycles --res 736 --samples 14` and `--views front,side,back,threeq,right,rear_threeq,face,collar,detail,boots,sword,roll,iso,combat,face_front,face_profile,neutral`. The preserved baseline package, intermediate Blender checkpoints, individual renders, texture set and complete audit JSON are delivered in the Cloud workspace rather than committed as large binaries.

## Runtime evidence

![Kagari at the actual ASH Training arena camera scale](kagari_refinement_evidence/gameplay.jpg)

Godot 4.7.2 imported all 14 authored material names, including embedded albedo, normal and roughness maps. The Asset Lab viewport sampled 216 frame intervals at 960 × 600 in OpenGL Compatibility mode on Mesa llvmpipe. It measured 47.1 FPS average, 21.25 ms mean and 29.00 ms p95. This is a software-rendered workstation result. The RTX A1000 Laptop and the production Forward+ path still require profiling.

The gameplay frames used ASH revision `a52334c945ce20f3d21f63dfc77f028a331fdbb7`, its Training arena, and its actual live orthographic camera at size 16.5, yaw 45°, pitch −52° and 1280 × 720. A transient test overlay installed the exported model in the existing player body, preserved its embedded PBR maps, bound the real weapon to `hand_r`, and triggered the arena's `attack:light_opener` input. The ASH working tree was clean afterwards. OpenGL reported resource-release warnings on shutdown after both captures were written. The capture exited successfully. Shipping asset registration and the game's toon material conversion are outside this change.

[Full technical evidence](kagari_refinement_evidence/technical.json) · [Read-only arena capture script](kagari_refinement_evidence/capture_in_ash.gd)
