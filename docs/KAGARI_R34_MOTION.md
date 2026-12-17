# Kagari R34 Motion v1.0 — 2026-12-17

Open godot_scratch/project.godot, press F5 and select **R34 Motion v1.0 / 9 attacks**. Esc returns to the 53-clip sandbox. Motion Studio retains its original manifest and bow preview.

| Key | Motion |
| --- | --- |
| 1 / 2 | Diagonal cuts, left to right and right to left |
| 3 / 4 | Lead and rear punches |
| 5 / 6 | Front and side kicks |
| 7 | Rising slash |
| 8 | KGR_Kick_Rising_V1 · right rising kick, 1.167 s |
| 9 | KGR_Slash_TwoHand_Chain_V1 · two hands on one sword, two diagonal cuts into a rising cut, 1.90 s |

Space pauses, S cycles through 1×, 0.5× and 0.25×, R restarts. Drag and scroll to orbit and zoom. The sword is a preview prop attached to hand_r along local +X, with grip at (0, 0.09, 0.01) m.

## Version and reproduction

Base 7bb407b4443cba5e93a15f69af7c3bcbc959fbf3. Keep R34 appearance, rig, materials and all 53 existing clips. Two new sets of tracks derive from the R34 front kick and diagonal/rising slashes. The new clip data uses the existing cape and shoulder morph targets. No combat or hitbox changes.

The review builds output/kagari_d_preview/Kagari-R34-Motion.glb on first launch. Its SHA-256 is 0c07428c82648e6fa5b2177da16c06bed9ad05f1e9f8db625602e55422ba4aa9, identical to the GLB in Kagari-R34-Motion.zip. The binary patch is a zlib stream containing a little-endian uint32 prefix length, the GLB prefix through the BIN header, and the extra animation bytes. The loader inserts the original verified R34 BIN payload between these blocks.

Tested with Godot 4.8 headless from godot_scratch:

```
godot --headless -- --verify-sandbox
godot --headless res://r34_motion.tscn -- --test
```

55 clips, 65 bones. All nine review clips sampled at 60 Hz. Maximum gap between the two reconstructed grip centers was 5.92 mm.

## ASH REQUIEM integration check

Read-only comparison against rua-den/ash-requiem main dbe0cf85236805d889448a1a7020a3ac7e96ca97 (0.8.3). No full game run.

- kagari.tres defaults to kagari_hood → female_rigged.tscn. Add an opt-in skin with a dedicated model scene. Keep the other female skins and the chibi path unchanged.
- All 65 Quaternius joint names and parents match. Maximum local rest translation difference is below 0.001 mm and rotation difference below 0.0001 degrees. No full retarget expected.
- SuperheroCharacterModel._bind_rig creates a donor player. Use the embedded player for R34, preserve mesh morph tracks and provide the same _Loop suffix normalization. Skip the extra light_hood armor and check inherited material overrides. An isolated Godot 4.8 probe of _strip_custom_channels preserved 10 cape, 2 mantle and 2 outfit shapes.
- SuperheroAnimator currently maps launcher to Sword_Attack and generates return and finishing cuts. Map weapon-specific actions and align contact times with existing active windows. Split the three strikes for light_opener / light_follow / light_finish so cancels and damage remain controlled by the game. The rising kick needs an explicit action binding.
- Check hand sockets using actual weapons, bow, gauntlets and dual wielding. Check cape clipping during dash, jump and roll. Profile the 81,594 triangles and 71 primitives at game camera distance. Run skin, gear fit, bow grip, light combo and animation smoke tests before promotion.
