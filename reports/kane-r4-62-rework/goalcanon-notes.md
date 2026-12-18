# Kane R4 · GoalCanon

Current candidate, not design lock. Base for this refinement: the tested GoalRefine checkpoint. Creator tools: actual Blender 5.0.1 through private local stdio MCP, on Linux, Blender auto-execution disabled. Ash Requiem production and `main` untouched.

## What is different in the mesh

- The high part and rear silhouette were previously refit against the original front/profile. Native real lid geometry, the two ears, silver strand on the correct side, mandible, scarf, and editable poses were preserved or refined; no picture was substituted for the mesh. First-pass comparative front/profile outline over y<355: 5.364→4.143 px and 10.461→6.183 px, before the local chin refinement.
- **Chin and neck:** the candidate that lifts the tip while shaving the profile rail was rejected. With the same cameras, the accepted candidate keeps front chin y422.90 (Goal 424), profile nose around (73.12, 289.60) (Goal 74,289), and the same anterior chin landmark in the fixed perspective camera closer to the painting. Dense side rail distance over the 37 rows y378–414: **9.32→3.43 px mean; 40.6→8.4 px P90** after targeted refinement of the last several undercut rows. Not a whole-character likeness percentage.
- **Scarf**: 681 original cloth vertices moved by over 0.1 mm; 961 vertices classed as noncloth/metal seams remained fixed. Matte wool factors/roughness/weave response were set on the material, not by relighting the actor. Both open pose and original motion library remain available. The optional wider standing comparison stance is a separate Blender Action asset.

## Exactly which proof to use

[SHA and quantitative receipts](goalcanon-proof.json) · [engine logs](goalcanon-tests.txt) · [R4 to GoalCanon reproducibility](REBUILD.md) · [F5 path and limitations](GODOT.md).

Godot **4.8** branch and independently unpacked ZIP passed **2,121** sampled animation ticks, **572** helmet flips, **65** bones, **45** original animations, **5** expression morphs, **180,666** triangles. All 17,550 animation sampler input/output views, 65 joint binds, 42 skin accessors, 21 index accessors and 34 morph accessors match the original GLB bytes exactly. Windows and hardware GPU FPS not run. For the editable source, open Blender **5.0.1** → **04 Compare**, or **03 Profile**. The six original Goal artworks are packed; five use exact fixed orthographic comparison frames and the separately labelled portrait is an approximate perspective solve. In scene select the additional portrait camera; toggle **Camera Data → Background Images** to see the original live on the model. Separate inferred aids are optional and not owner-authoritative.

[Current GoalCanon gallery: six original drawings and the eight-view orbit](goalcanon-gallery.md).
