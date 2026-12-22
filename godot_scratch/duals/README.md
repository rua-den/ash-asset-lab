# Kane · Ember & Rime original motion pilot

**Asset Lab only.** These are original poses for two separate weapons. This is not a port of a single-sword or punch clip, nor a change to the game. This 3.70 s five-beat preview is for art review; production timings, cancel windows, hitboxes, damage and unlocks are not defined here.

From the repository root:

```sh
godot --path godot_scratch res://duals/dual_view.tscn
godot --headless --path godot_scratch res://duals/dual_view.tscn -- --test
godot --headless --path godot_scratch res://duals/dual_view.tscn -- --bake /absolute/output/Kane_Ember_Rime_Pilot.tres
```

In the Godot editor, select `duals/dual_view.tscn` and press **F6**. Lab's default F5 project is deliberately unchanged. Space pauses, S cycles 1 / 0.25 / 0.5×, R restarts, 1–5 seeks each pose benchmark, arrows seek by source frame, Q/E selects a review angle. The viewer runs the same deterministic sampler for preview, headless inspection and animation bake.

| Authored beat | Source frame (30 fps) |
| --- | ---: |
| Right Ember opening diagonal, left Rime covers | 17 |
| Left Rime return, right Ember recovers | 33 |
| Right Ember descending cut, left Rime stays outside | 50 |
| Left Rime low sweep, right Ember covers | 66 |
| Two separate blades cross through staggered high/low paths | 86 |

Edit `dual_beat_keys.gd` to adjust palm path, blade presentation axis, weight transfer and recovery. `dual_motion.gd` samples independent hand paths, sets their forearms using the existing armature's bone lengths, and preserves the original finger pose. The body shifts and pivots while the feet keep their authored floor contacts. The fixed local transforms register each actual weapon to that hand; neither weapon is animated around a static fist. `--bake` writes a regular Godot `Animation` resource at 60 Hz (195 bone tracks, five marked beats plus ready/recovery). The bare animation resource contains bones only; use the original skin and grip mounts to see the swords.

## Sources and coordinates

- **Kane R4 JawPinned:** Lab `input/kane/jawpinned/snapshot/game/characters/models/kane_r4/ash_side_graphite.gltf`, SHA-256 `9f45c75b0681043219e2ef016e096c83b6fa7916c661da3d6426050bf3d1b398`, its unchanged `r4_00..06.bin` companions, and `jaw_pinned_helmet.glb` SHA-256 `68b0eae3c1d8a7e18d261408272d09fcd31b2a97da2ee2fce6c626ae7b5fc8ec`. All 65 bones on the original skinned geometry. The ready hand closure is derived from the shipped idle only; no stock swing is used. Helmet reuses the body's exact bind table after verification.
- **Ember & Rime V5/E:** `input/weapons/goal-95-review/Ember-Rime/ASH-Ember-Rime-V5.glb`, SHA-256 `7c25b2dcba0d4a05b9c272632dd8435b5f258e96625e8397f5666bce0ac71bc8`. Original materials and mesh parts loaded directly; no duplicate binaries or replacement geometry committed. Uniformly resize about native grip to match the reviewed lengths (Ember 0.55m; Rime 0.50m) and register the original geometry's edge and tip in a proper (non-mirrored) basis. World model +Z points forward, +X is anatomical left. `EmberGrip/{EmberTip,EmberEdge}` and `RimeGrip/{RimeTip,RimeEdge}` expose actual grip-local geometry axes for tooling.
- Reviewed sources pin to Asset Lab main `b0c1383cfba357326387a35b7c2e729ccc8824b5`. Authored natively in Godot 4.8; neither Blender nor AI images are required. Original assets keep their existing licensing/provenance.
- Not production approved. Owner still judges sword readability, moment-to-moment timing and close-up armor/hand clearance. Windows/mobile and in-game integration are outside this pilot.

## Optional J3–J4 rhythm study

On the experiment branch, see [the research, notes and workflow](ANIMATION-STUDY.md) and [same-camera Godot A/B](../../reports/weapons/ember-rime-animation-study/README.md). The grip-only pilot remains available on its own branch.
