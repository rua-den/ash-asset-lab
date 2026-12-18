# Kane R4 • Guarded armor experiment

**Checkpoint, not art acceptance.** The current playable scene is still GoalCanon. The new native Blender candidate cleared the sampled rig gates, but is not the F5 model until separate export/import and image review pass. Asset Lab only.

## What moved

A real Blender 5.0.1 sculpt moves original spaulder, elbow and forearm vertices. The original attachments, rerebraces, gauntlets, wrists, non-armor surfaces, bone weights and original clips are not changed by the sculpt. Mesh displacement is designed in the actual registered body-Goal pose and transported back to the rest mesh through the preserved skin basis. Goal image opacity is 38% on the registered Blender cameras, not textured over the character. The sample pose/camera was not changed to manufacture a closer outline.

Rows are at 512 px render height, comparison against the original Body Front/Side/Back. Absolute mean outer-envelope horizontal miss (pixels; smaller is closer).

| Fixed Goal angle | Upper shoulder rows 86–121, before → guarded | Forearm rows 175–230, before → guarded |
| --- | ---: | ---: |
| Front | 20.181 → 19.250 | 5.661 → 4.107 |
| Side | 8.597 → 8.472 | 12.277 → 11.804 |
| Back | 19.250 → 18.542 | 4.357 → 2.804 |

The high outer wings still don't match the owner plate. The more aggressive unguarded shape is visible in numeric measurements, but failed combat checks and is **not** a candidate for default runtime.

## Why the drafts were held

- The initial shoulder taper crossed a chest region during the stock Jab sample. Subsequent drafts that cleared 70 action samples still increased existing intersections between chest/scarf and upper plate, and between the left cuff and shoulder, during the all-action check. No failed draft replaced F5.
- This guarded mesh freezes all contacting original polygons, plus the polygons reached in both held drafts. It reserves clearance before moving only part of the outer shell. The 20 µm check uses Blender's evaluated skinned triangles and maps contact back to stable native polygon IDs.
- Strict comparison on **135 all-library samples / 45 clips**, **70 core samples / 14 clips**, and **120 focus samples / 8 clips**: **zero** new cross-part pairings and **zero** increases in cross-part native polygon-pair counts; sampled hand/clavicle joints exactly unchanged. Existing authored overlaps can remain. Only sampled geometry and the listed 41 pair groups (including adjacent seams, classified separately) are verified. This is not proof at every instant or a Windows/GPU check.

## Re-run

Use the existing [native atelier rebuild path](REBUILD.md) with the GoalCanon editable file. Under the private Blender MCP helper, the staged scripts are `armor_sculpt`, `armor_pose_probe`, `armor_clearance`. The sculpt source is content-hash guarded.

1. Probe GoalCanon (`armor0`) and compute original masks with `armor_clearance <GoalCanon> before-core core guard` and `armor_clearance <GoalCanon> before-full-guide full guard`. The first .npz field is also copied to `work/armor-pose-clearance-field.npz` when reproducing the **held** drafts.
2. Produce experimental `GoalArmorGuard` (amount 1, `guard`) and `GoalArmorWing` (amount 1, `wings`). Calculate their sampled-only hit masks with `armor_clearance <draft> guard-full-contacts full contacts` and `... wing-full-contacts full contacts`. Don't promote them.
3. Run `armor_seal.py` to merge all masks. Produce `armor_sculpt <GoalCanon> GoalArmorSeal 1 seal` and compare its exact same pose with `armor_pose_probe` then `armor_project.py` using the supplied labelled rasterizer compiled from `raster.c`.
4. Collect before/after logs with `armor_clearance` in all three modes (`full`, `core`, `focus`), then `armor_qa_diff.py <before label> <after label> --strict`.
