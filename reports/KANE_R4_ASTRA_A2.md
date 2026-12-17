# Kane R4, Astra A2 checkpoint (Asset Lab only)

## Target and boundary

Make owner R4 visibly closer to the original Kane Goal from front, both sides, and rear without replacing its identity or breaking F5. This is an iteration checkpoint, not final Goal approval, production integration or a Windows-performance claim.

- Asset Lab parent: `93891e517364b5cb00e29eae1199e2163e945c0f`, owner R4; the owner branch is unmodified.
- Basis for art: the exact `Kane-R3/PNG` Goal committed at `df9b4cfac23608912c153d9b0931f035069b885c`. The 2D sheets are an artist reference, not a measured 3D scan or an automatic match score.
- Owner R4 GLB SHA-256: `2b51898f599e32e17302d5244a4fb0d0d92532d30dfdc4aaedac82b634ff6d68`. The old R4 Blender QA mentions a separate .blend that was not delivered in this checkout; do not confuse it with the actual exported owner Godot asset. The edit starts from that actual GLB.
- Scope is the standalone `input/kane/r4-astra-new/Kane-R4-Godot/Kane-Godot` project. No shipped ASH game, Kagari, helmet, sword, controller, user input, camera, rig, animation, vertex positions, texture UVs or expression changes.
- Sources and original licensing: preexisting owner R4 and its adjacent `KaneR4/Licenses` files. No imported new art or enablement of outside services. View and edited .blend files are scratch only, per storage policy.

## Before and after

Astra 6.3 Extra High authored the edit through the active GUI Blender MCP in official Blender 5.0.1. The local comparison kept Idle frame 2, camera and lights fixed; opposed key light was a separate relight. R4 GLB contains baked art color, not the unavailable authoring scene's Art Influence slider. Do not describe relighting as original Art Off.

1. Smooth normals across the facets of the two upper Oxblood scarf shells. Change only the scarf NORMAL buffer view; preserve position, skin and material/UV continuity. The visible step-shaped cloth boundaries are geometry and do not all disappear.
2. Blend the separate 282-vertex neck skin island away from its original single RGB fill. Use an anatomically gradual warm-to-shadow ramp, preserve under-jaw shadow and leave protected face, lips, iris, glint, scar and their UV coverage untouched. Publish equivalent bytes in the embedded atlas and its Godot-extracted PNG. The original cheek/yaw projection and geometric seam remain in the model.
3. Compare the same 3D pose and lighting from front, three-quarter, side and rear. Check that the neck is also coherent under opposite lights, and that pants, tabs, armor, scarf silhouette and shoulder asymmetry remain intact.
4. Regression gates for a checkpoint: decoded binary compare; same owner gallery startup; same 65 bones and 45 clips; all named expressions, A/B equipment, sword wrist and key movements; photos retain scar and forelock on their owner sides. Evaluate in Godot 4.8 native after import. A later phase may alter textures/geometry only with independent repeat checks for sculpt/skin, pose morphs, LOD and collision.

## Exact asset gate

`KaneR4/Kane-R4.glb` SHA-256 `0c3aaa8fe54d847cab78da2db627e7f1bc2f101e1df0ad1af7984cb220f47e98`. Its decoded layout differs only at the upper Oxblood normal buffer and KaneFace RGB image. 9,001 of 9,003 binary views are byte-identical; the actor keeps 65 joints, all 45 original actions and 5 face shape keys. Source and candidate metadata (other than byte offsets and image buffer length) are identical. The 937,498 modified atlas texels all began at the same flat neck color; other skin/morph and material behavior is unchanged.

## Local run (no rebuild)

Open this work branch's `input/kane/r4-astra-new/Kane-R4-Godot/Kane-Godot/project.godot` in Godot 4.8 and press F5. F close-up, left drag orbit, H helmet, Tab practice, WASD and Shift, J test slash. Do not use a different archived R4 folder or mix files between revisions.

## Remaining art checks before calling this done

- Portrait: existing lighter forehead strip and a sculpted seam at the sides/nape under raking light; hair is chunkier and more reflective than Goal outside the hero angle.
- Clothing: upper folds shade more continuously; outer silhouette still jagged on some profiles. Armor finish and flexible cloth need separate checks. Owner R4 reports potential contacts between flexible cloth, glove and plates on deep motion; no physical contact or triangle test asserted here.
- No claim of exact 100%, Windows FPS or any production integration. The final visual judgement still depends on all views, motion and the owner's approval.

## Independent native QA on A2

Separate Astra 6.3 Extra High QA ran the exact GLB and PNG in a clean disposable project on Godot 4.8. Native Linux F5 ran with software OpenGL (no Windows performance data). Canonical headless PASS: 2,121 clip pose samples, 572 equipment switches, 41 clips with hand motion; walk 0.620 m, sprint 2.120 m, roll 3.150 m, jump 0.849 m. Both input asset hashes stayed unchanged across import. The actual 1080p gallery views confirmed a modest neck/cloth improvement without an iris or hair change. Geometry still shows the top scarf edge and the nape seam in some lighting; verdict GO for a **work branch checkpoint**, not Goal PASS or approval to merge. The original owner `QA/GLB.json` and `Preview/` remain historical owner evidence.

## Checkout packaging (A2)

The repository keeps the original owner GLB and textures untouched. The A2 branch's `Kane.tscn` points to `Kane-R4-A2.gltf`. It reads unchanged geometry/animations from the owner GLB byte buffer, one 32,616-byte scarf normals buffer, and the dedicated face atlas. Other imported textures use the exact existing PNGs. All 9,003 resolved byte views match the fully assembled A2 GLB that QA tested. This is standard glTF import through Godot; no delta scripts or external paths run on F5. The original GLB asset alone remains owner R4, not the A2 variant. `QA/ASSET_LAB_A2.json` pins both sets of hashes; `QA/verify_astra_a2.py` verifies the package before a handoff. Cold Godot 4.8 import and canonical pass were repeated with the thin package.
Independent Astra 6.3 Extra High QA cold-tested the final import layout, verified every one of the 8,990 resolved accessors plus 13 image payloads, and re-tested the default native start without the engine cache. All 14 Full HD matched camera captures, helmet off and on, are pixel-identical to independently tested full A2 GLB captures. Linux llvmpipe VSync warning is not a content failure or a Windows FPS benchmark.
