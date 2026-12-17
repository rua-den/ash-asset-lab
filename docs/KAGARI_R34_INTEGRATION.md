# Kagari R34 Motion v1.0 → ASH REQUIEM

Proposed integration for ASH REQUIEM 0.8.3, inspected at [0940227](https://github.com/rua-den/ash-requiem/tree/0940227af2e5a416bf39787e575d5143d7b7e27a). This is a planning document. No game code or saves were changed.

## Source and boundaries

Use the [55-clip GLB](KAGARI_R34_MOTION.md) generated from Asset Lab revision 26f50dd4e4540b61377ff5cafdd1771fcf8d6b50. Verify SHA-256 before import. The 53-clip F5 preview omits the rising kick and two-handed chain. Carry the [asset notices](ASSET_SOURCES.md) into game packaging. Use the game's existing Godot 4.7 project settings and physics interpolation. Lab tests used Godot 4.8 headless.

Keep class stats, Sigil Ward, Purifying Parry, collision, hit windows, damage, movement, cancel rules and existing saves unchanged. The game owns weapon geometry. The Lab sword is a reference prop only.

## 1 · Opt-in skin and import

- Start from the latest game main and recheck the skin roster. Record baseline screenshots, frame time and memory for Silver Hood. Add kagari_r34.tres in game/characters/skins/data, register in SkinRegistry.DEFS and append to game/characters/data/kagari.tres. Retain kagari_hood as default and kagari_chibi as a selectable alternative.
- Create a dedicated female SuperheroCharacterModel subclass and scene. Express built-in clothing explicitly in SkinDef and SkinRegistry.validate. Quaternius currently requires a known AshArmorKit variant. Bypass armor application only for built-in clothing, preserve validation for existing skins, and protect authored materials from inherited tint overrides.
- Override _bind_rig to reuse the embedded AnimationPlayer instead of creating the UAL donor player. Normalize _Loop aliases on a per-instance library. Preserve mesh blend-shape paths and original animation lengths. Check Godot import optimizations and looping behavior.
- Verify 65 bones, 55 source clips before aliases, cape 10, mantle 2 and outfit 2 morphs. Test selection, save/reload, switching back, class isolation and old saves. Update tests/playtest/skin_smoke.gd explicitly for five skins and three Kagari choices if the current roster is unchanged. Keep Ronin at two.

## 2 · Movement and equipment

- Check idle, walk, sprint, jump, land, roll, guard, hit and death at game camera distance. Check floor contact, capsule alignment and cloth at full speed. Keep movement under the motor and avoid root displacement twice.
- Calibrate hand_r and hand_l against the actual weapon rigs. The Lab sword points along hand-local +X with grip (0, 0.09, 0.01) m. The existing female scene uses (0, 0.06, 0) and Euler (90, 0, 90) degrees. Verify tip direction and both hands through strikes, bow draw, gauntlets, twin blades, weapon changes and teardown. Test interpolation during skin changes and respawn.

## 3 · Combat presentation

| Game path | Proposed R34 mapping | Acceptance |
| --- | --- | --- |
| light_opener / light_follow / light_finish | Split KGR_Slash_TwoHand_Chain_V1 into three segments for compatible two-handed weapons | Each input plays one segment. Preserve cancels, morph tracks and one hit window per action. |
| One-handed cuts | KGR_Slash_Diag_LR_V1 and KGR_Slash_Diag_RL_V1 | Respect WeaponDef choices and retain existing finish where needed. |
| Sword launcher | KGR_Slash_Rising_V1 | SkeletalAnimator._try_launcher overrides normal clip lookup with a procedural pose. Select a single driver and clear pose state on exit. |
| Unarmed / gauntlet | KGR_Punch_Lead_V1 and KGR_Punch_Rear_V1 | Check _rig_drives_attack and fist contact before enabling. |
| Front, side and rising kicks | Preview until an existing compatible action is identified | No implicit new attacks or input bindings. Keep any new mechanics in a separate change. |

Use a skin-specific animator. SuperheroAnimator._install_sword_chain synthesizes cuts from Sword_Attack and its sampler copies only transform tracks. Preserve the embedded cape tracks when extracting segments. Sample hand, foot and tip trajectories at 120 Hz and retime presentation to the existing action ticks. Compare action traces at 30, 60 and 120 FPS against the original skin.

## 4 · Release and rollback

Run python scripts/validate_project.py and python scripts/run_smokes.py. Cover skin selection, animation, gear fit, bow grip and teardown, light combo, launcher, guard and interruption. Compare Windows builds on the same hardware, settings and arena against the initial baseline. Record load time, RAM/VRAM and p50/p95 frame time, including crowds and effects. The Lab mesh has 81,594 triangles and 71 primitives. Investigate material batching, texture size and LOD if needed.

Ship as opt-in first. Promote the default only after gameplay parity, visual review and performance checks. Roll back by selecting kagari_hood, retaining old IDs and testing fallback for a saved kagari_r34 selection if the new skin is withdrawn.
