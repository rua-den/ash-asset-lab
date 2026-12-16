# Kagari — Goal study and eight game animation clips

Independent Asset Lab candidate only. Never overwrites an accepted Kagari model,
weapon skin, preload, default, or unlock. No changes to production ASH REQUIEM.

## Motion inventory

| Clip | Duration | Description |
| --- | ---: | --- |
| KGR_Slash_Diag_LR_V1 | 1.000 s | Anatomical left-high to right-low |
| KGR_Slash_Diag_RL_V1 | 1.033 s | Anatomical right-high to left-low, separately authored |
| KGR_Slash_Rising_V1 | 1.133 s | Low guard to rising recovery |
| KGR_Punch_Lead_V1 | 0.767 s | Lead left fist, retimes canonical Punch_Jab |
| KGR_Punch_Rear_V1 | 0.933 s | Rear right fist, retimes canonical Punch_Cross |
| KGR_Kick_Front_V1 | 1.167 s | Right front kick, planted left foot |
| KGR_Kick_Side_V1 | 1.300 s | Left side kick, planted right foot |
| KGR_Bow_Fire_V1 | 2.000 s | Ready/draw/hold/release/recovery, non-looping |

Plain equipped preview. The standalone character GLB contains all 53 actions,
not separate fighting game logic or the demo props. The Godot proof places the
lab sword, bow, string and arrow from the weighted exact-skeleton pose and the
separate motion.json. Do not interpret the timeline labels as hitbox data.
The authored Blender file retains the original exact 24fps project and keeps new
keys at 0.8-frame intervals for 30fps equivalent elapsed duration. For in-editor
editing select the same KGR_* NLA strip on the armature and active shape-key
tracks on K_Cape, K_Mantle and K_Outfit. Disable those strips when looking at the
canonical 45. Blender save defaults to Idle to avoid a misleading automatic swap.

## Reproduce from the immutable V1.2 input pair

See PLAN.md for hashes, approved reference and the 100-point *descriptive*
visual rubric. Tools used: Blender 5.0.1, Godot 4.7.2, Python with Pillow and FFmpeg.
Use a clean output directory. Script emits a source BLEND, a transient exporter
GLB, the byte-locked final GLB, and an external motion staging manifest.
Preview must use a **real display** and a supported OpenGL Compatibility driver.
Software graphics are evidence only, not a framerate benchmark.

```bash
S=scripts/kagari_goal_combat
A=/path/to/exact/frozen-v1-2
O=/path/to/new-candidate
blender -b --factory-startup --python-exit-code 2 -P "$S/author.py" -- "$A/KAGARI_CLOAK_V1_2.blend" "$O" --look
python "$S/graft.py" "$A/KAGARI_CLOAK_V1_2.glb" "$O/native.glb" "$O/KAGARI_GOAL_COMBAT_V1.glb" --look
SHA=$(sha256sum "$O/KAGARI_GOAL_COMBAT_V1.glb" | cut -d' ' -f1)
blender -b --factory-startup --python-exit-code 2 -P "$S/reimport.py" -- "$O/KAGARI_GOAL_COMBAT_V1.glb" "$SHA" "$O/reimport.json"
blender -b "$O/KAGARI_GOAL_COMBAT_V1.blend" --python-exit-code 2 -P "$S/check_editor.py" -- "$O/editor-check.json"
blender -b "$O/KAGARI_GOAL_COMBAT_V1.blend" --python-exit-code 2 -P "$S/check_mantle.py" -- "$O/mantle-check.json"
blender -b "$O/KAGARI_GOAL_COMBAT_V1.blend" --python-exit-code 2 -P "$S/check_props.py" -- "$O/prop-clearance.json"
blender -b "$O/KAGARI_GOAL_COMBAT_V1.blend" --python-exit-code 2 -P scripts/kagari_cloak_v12/full_audit.py -- "$O/legacy-check.json"
bash "$S/run_preview.sh" "$O/KAGARI_GOAL_COMBAT_V1.glb" "$O/motion.json" "$O/godot-preview"
bash "$S/run_preview.sh" "$O/KAGARI_GOAL_COMBAT_V1.glb" "$O/motion.json" "$O/godot-opposite" opposite
```

For matched sightline evidence, run studio_views.py once per Blender input with
distinct output dirs, then run presentation.py look with, in order, the original
Goal PNG, owner V1.2 **02_Running/03_Profiles.png**, baseline stills, new stills
and the destination. The left panel is illustrative concept art; only the
before/after model columns have matched camera, light and pose.

Use the editor or GLTF preview with files outside Git. All current evidence
operates on synthetic scratch stages; no Windows controller, game build,
production weapon sockets, 2.5D level visibility, GPU memory, or gameplay gates
are certified. Dynamic mantle treatment is bounded to the new moves. The
legacy skin/joint hierarchy, bind transforms, and 45 clip descriptors and
streams are byte-locked.
