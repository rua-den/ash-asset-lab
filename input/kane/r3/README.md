# Kane R3 F2B4 · visual work-in-progress

Open Godot 4.7.2 → `input/kane/preview/project.godot` → **F5**. Keep the full
checkout; no Blender conversion, launcher, ZIP or external service is needed.
Use **1/2/3** for front/three-quarter/rear, drag to orbit, wheel to zoom.
**4/5/6** choose Idle, Jog and the raw UAL Sword_Attack sequence. This is a
studio animation preview, not production combat. The blade keeps its stock idle
carry basis and follows hand position; don't grade combat blade angles here.
**Space** pauses, **B** toggles the blade. For the stock studio open
`input/kane/preview/kane.tscn` and press **F6**.

- Goal: [R3 reference pack at `df9b4cf`](../../../docs/art/characters/kane/Kane-R3-Blender/Kane-R3).
  Six images and placement notes, not an authored 3D mesh or scan.
- Kane stock: ASH REQUIEM `9c6940ab9c9e0764215c0f347b5ef2933e2796b0`, skin
  `ashcroft_plate`, [source lock](../source_lock.json). Shared Quaternius
  assets retain their original CC0 terms and attribution.
- Armor F2 and Face B04 were authored/exported through Blender 4.3.2 GUI MCP.
  These are the two authored source layers for Godot, not extra versions of a
  release binary. The [receipt](validation.json) pins both and the editable
  integrated Blender file that is not tracked.
- The original 65-bone skeleton, bind transforms, UAL tracks and weapon socket
  are reused. Any incompatible or missing R3 layer falls back to stock Kane.
  No ASH production, Kagari, or stock model source is modified.

This is not a final Goal match. Hair highlights/clumping, scarf drape,
rear silhouettes, clearance on bends, overall mesh budget and real combat
still need work. A 15-pose grip test and camera captures do not establish
continuous clipping, blink/shape keys, Windows FPS or production integration.

Prior F5 checkpoint [C02](https://github.com/rua-den/ash-asset-lab/commit/415fda8d8223f5d6da8b9897f52092bbc297fc70) is retained for comparison. D5C fits scarf to actual torso surfaces, improves rear plate and elbows/knee shape, and replaces the hair with matte, lower-count geometry. Some folds overlap at portrait scale and the knee can still show an edge gap.

F2B4 adds textured steel/brass/cloth, keeps the accepted shoulder shape and
bright rims, and gives the split tabards a small motion clearance adjustment.
The previous [D5B4 preview](https://github.com/rua-den/ash-asset-lab/commit/46b3808b5ee2f6fc4487290d76a1f245e716c464)
is retained for A/B. In 150 shared UAL pose samples, tabard/hip-plate contact
fell from 30 to 9 sampled poses with no new touched pose IDs. Existing scarf
contact is unchanged. These are engine-pose mesh samples, not continuous cloth
simulation, animation/art acceptance or production integration.
