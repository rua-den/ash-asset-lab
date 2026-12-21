# Kagari R34 · Gravechain R2 and Lunar Bow R2

The latest grip-corrected weapon-only [Blender sources and GLBs](../../../input/weapons/kagari-r2-grip/) are published for ASH Asset Lab review. The owner's accepted [whip Goal](../../../docs/art/weapons/goals/Gravechain-R2-Goal.png) and [bow Goal](../../../docs/art/weapons/goals/Lunar-Bow-R2-Goal.png) are the R2 illustrations, not the render evidence. Render images contain no persistent VFX.

| Item | Actual Blender evidence | Scope |
| --- | --- | --- |
| Gravechain | [Same-angle before/after critique](Kagari-R34-Gravechain-Grip-Review.jpg) | Corrected right-hand grip axis and visually slim center; 18 stock rig links remain. |
| Lunar Bow | [Whole figure and two hand views](ASH-Kagari-R34-Bow-R2-Fixed-Grip.jpg) | Corrected left-hand grip and preview pose; no changes to base R34 meshes, rest rig or original animation curves. |

The hold reference is canonical R34 Motion GLB SHA-256 `0c07428c82648e6fa5b2177da16c06bed9ad05f1e9f8db625602e55422ba4aa9` (65 bones, 55 clips). Blender 4.3.2 fits are review poses. The Godot 4.8 headless validation found 3 mesh instances for the whip parts and 26 for the bow, with no imported character armatures in either weapon GLB. Gravechain's separate scratch mount test sampled 126 poses with no relative drift. Bow's latest native preview passed the unchanged-R34-data audit; the pose is not a production gameplay animation.

**Not verified:** rendered Godot gameplay, across-move visual clipping, bow string animation in game, Windows/FPS. No changes to game main, loadout restrictions, VFX, hitboxes, combat behavior, or unlocks.
