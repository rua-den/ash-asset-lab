# Independent runtime verification

**Current build:** EarWindowSoft. Only Hair/Strands/Wisps positions and normals plus the Hair atlas changed over NapeLustreSoft. Exact face and pinna vertex bytes, head rig, PBR data, original skin/actions/morphs and clothes are unchanged. [Matched ear visual review](earwindow-review.md) · [gated actual output evidence](earwindow-proof.json).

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


### Added native contact check

234 fixed original Blender NLA poses (135 across all 45 actions and 99 dense combat/locomotion samples): same deformed export-cage hair vs collar, chest and shoulder pairs, zero new or increased intersections. No guarantee between sample times. The check intentionally disables artist-only viewport subdivision in its unsaved process so it is relevant to this F5 mesh.


### Latest eye-specific check

Verified half/full blinks and other expression-state samples on the actual native face export cage. The chosen EyeHood has full-closed iris and glint hidden in registered front and profile tests. Two 416² helmet-on Blender frames match SideWave exactly as RGB pixels; the unselected Depth-only study left a one-pixel side glint at full closure. No artist decision or Windows/GPU test is implied.


NapeLustreSoft has only a physically scoped `KaneHair` base-colour image diff, 13,469 changed atlas texels before JPEG. All 108 native mesh primitive attributes compare byte-exact; original binds/skins/indices/morph/17,550 clip buffers remain exact. Camera proof is Blender Cycles, not a simulated Godot framebuffer. Linux headless does not verify hardware lighting or FPS.


EarWindow had all 234 original sampled head/collar/shoulder/chest checks pass with zero new polygon contact IDs. Both tested 416² helmet-on RGB frames are exact matches to NapeLustreSoft. Ear coverage is a local registration diagnostic, not a design lock or hardware/performance claim.
