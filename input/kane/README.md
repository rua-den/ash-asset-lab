# Kane · BLACKENED PLATE

**Stock presentation. R3 development is separate.** Keep the complete
Asset Lab checkout. Open `input/kane/preview/project.godot` with Godot 4.7.2,
allow the initial import, then open `kane.tscn` and press **F6** for stock. No ASH checkout, Blender build,
archive, launcher, external service or path configuration is needed. The existing
Kagari project and its own F5 entry are independent.

- Left drag orbits, wheel zooms; **1 / 2 / 3** reset front, three-quarter, rear.
- **Space** pauses/resumes Idle, **B** toggles the blade, **H** toggles the HUD.
- The viewer is for a local checkout. The sibling source paths are not a packaged
  game export. Studio lighting is neutral; it does not copy the production arena.

## Source boundary

Pinned ASH REQUIEM `9c6940ab9c9e0764215c0f347b5ef2933e2796b0`:
[ronin.tres](https://github.com/rua-den/ash-requiem/blob/9c6940ab9c9e0764215c0f347b5ef2933e2796b0/game/characters/data/ronin.tres)
names **Kane**, selects `ashcroft_plate` and uses `warden_rigged.tscn` as a shared
body, not the archived Warden skin. [Source hashes](source_lock.json) distinguish
unchanged originals, shared files and portable adaptations.

- `male/Superhero_Male_FullBody.gltf` is the base body only. The stock
  `AshArmorKit`, body mask, cloth and palette build the dressed model at run time.
  The body buffer, weights, hierarchy and supplied male textures are unchanged.
  The glTF JSON omits the upstream missing hair/eye normals and skin roughness
  (`T_Hair_1_Normal_png.png`, `T_Eye_Normal_png.png`, `T_Superhero_Male_Roughness.png`).
  Original texture/image indices 1, 3, 4, 5 become 0, 1, 2, 3. The shared eye now
  points to the identical tracked brown-eye PNG. No maps were invented. The ASH
  shader reads the albedo, not these absent maps.
- The preview loads the body and shared UAL1 at runtime; the stock skeleton and
  skin are used without retargeting. The presentation-only loader replaces the
  gameplay-bound model controller. Idle is the preview motion; the other imported
  clips do not imply gameplay support.
- The ember blade uses the original Claymore, material builder, shader and Kane
  `KatanaRig.SPEC`. The hilt follows the right palm using the four finger rests and
  0.9 fraction. Its orientation is sampled from the stock idle capture (60 fixed
  FPS, 30 frames after repositioning), not live attack logic.
- [License and provenance](../../docs/ASSET_SOURCES.md#kane--blackened-plate-baseline).
  No edits to ASH, Kagari, or its existing inputs are needed.

## Optional verification

After the initial editor import, from this repository root run
`godot --headless --path input/kane/preview --script res://smoke.gd`. A healthy
run prints `KANE_SMOKE: PASS issues=0`. This validates the preview, not a
Windows GPU benchmark or an aesthetic score.

On this branch **F5** opens the [R3 checkpoint](r3/README.md).
