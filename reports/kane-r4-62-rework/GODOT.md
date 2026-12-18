# Independent runtime verification

**Current build:** FringeHybrid, a narrow real-hair update over ArmorPlay. Only the three hair position buffers and the hair atlas changed relative to that exact previous F5. See [registered visual proof](fringe-review.md) and [exact final native/clean Godot evidence](fringe-final-proof.json). For the prior armor-focused PBR values see [ArmorPlay](kane-armor-play.md).

**Asset Lab only; no change to ash-requiem or main.** From this branch, import `input/kane/r4/Kane-Godot/project.godot` in Godot 4.8 and F5. The default gallery points to `res://KaneR4/Kane-Rework.gltf`, not the original R4. This glTF deliberately references the original GLB as a raw buffer: its unmodified animation, skin and other data are not duplicated in Git. Keep the .gltf, .bin, two rebaked atlases and original GLB together. A separate portable ZIP contains the same sculpt in a single self-contained `Kane-Rework.glb`.

Tests on Linux Godot **4.8.stable.official.6b1d9928d**:
```sh
godot --headless --path input/kane/r4/Kane-Godot --editor --import
godot --headless --path input/kane/r4/Kane-Godot --script res://QA/test.gd
godot --headless --path input/kane/r4/Kane-Godot --script res://QA/rework_mesh.gd
```
Both the sidecar branch and separately clean-imported one-GLB project passed 2,121 sampled animation ticks, 45 clips, 65 bones, 5 expressions, 572 helmet changes. The native geometry test loaded the actual default gallery and found different imported bounds for the plate, face, hair and wisps while their triangle counts matched R4.

[runtime/change counts & hashes](godot.json) · [clean engine output](godot-checks.txt) · [three full-body owner references over the model](body-overlay.jpg). Native Windows, FPS and hardware-GPU certification: **NOT_RUN**. The final 2K hair atlas contains the owner Body-Back directional paint; face and hair colours are baked into mesh UVs rather than floating planes. Blender-only light and cloth/steel shading do not transfer one-for-one: the live Lab keeps the same textures/rig with the measured steel/gold PBR factors, but does not bake Blender’s camera lighting. See [final branch QA values](../../input/kane/r4/Kane-Godot/QA/rework.json). No production integration, release, merge or art approval.

The latest game atlas also restricts ear pigment to the physical ears and removes rectangular texture streaks from the side locks. [Final archive and geometry hashes](final.json).
