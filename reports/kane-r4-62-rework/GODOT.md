# Independent runtime verification

**Asset Lab only; no change to ash-requiem or main.** From this branch, import `input/kane/r4/Kane-Godot/project.godot` in Godot 4.8 and F5. The default gallery points to `res://KaneR4/Kane-Rework.gltf`, not the original R4. This glTF deliberately references the original GLB as a raw buffer: its unmodified animation, skin and other data are not duplicated in Git. Keep the .gltf, .bin, two reglossed atlases and original GLB together. A separate portable ZIP contains the same sculpt in a single self-contained `Kane-Rework.glb`.

Tests on Linux Godot **4.8.stable.official.6b1d9928d**:
```sh
godot --headless --path input/kane/r4/Kane-Godot --editor --import
godot --headless --path input/kane/r4/Kane-Godot --script res://QA/test.gd
godot --headless --path input/kane/r4/Kane-Godot --script res://QA/rework_mesh.gd
```
Both the sidecar branch and separately clean-imported one-GLB project passed 2,121 sampled animation ticks, 45 clips, 65 bones, 5 expressions, 572 helmet changes. The native geometry test loaded the actual default gallery and found different imported bounds for the plate, face, hair and wisps while their triangle counts matched R4.

[runtime/change counts & hashes](godot.json) · [clean engine output](godot-checks.txt) · [three full-body owner references over the model](body-overlay.jpg). Native Windows, FPS and hardware-GPU certification: **NOT_RUN**. Material response uses Godot PBR + two 2K UV atlas bakes and is not pixel-identical to Cycles. No production integration, release, merge or art approval.
