# Kagari Goal Combat V2 — asset-lab visual continuation

Goal Combat V2 describes this isolated derivative of delivered F, **not**
the repository's original frozen Kagari V2. No main change, integration,
unlocks, or gameplay edits. All 53 F animation streams and character bind data
are exact. The new work changes four visual mesh payloads only.

## Reproduction

Obtain the exact F pair from the prior delivery and its matching motion.json.
F BLEND SHA-256 f793c3642d7256aa4ec8d68ad15c787c0685778c3fba3f5c029ed629d6e3882c.
F GLB SHA-256 b7d4bb6a8b01af59a7604bb022651b90f05011986d324450b5c489a01f78b627.
Use Blender 5.0.1, Godot 4.7.2, Python/Pillow and FFmpeg. The folder must not
exist for the build. Use a genuine graphical desktop or offscreen graphical
display for Godot capture; a dummy headless renderer does not count.

```bash
D=scripts/kagari_goal_combat_v2
S=scripts/kagari_goal_combat
F=/absolute/path/to/frozen-F
P=/absolute/path/to/new-review-candidate
blender -b --factory-startup --python-exit-code 2 -P "$D/refit.py" -- \
 "$F/KAGARI_GOAL_COMBAT_V1.blend" "$P" --mantle notch --collar --belly .195 --curtain twist --native
python "$D/graft_look.py" "$F/KAGARI_GOAL_COMBAT_V1.glb" "$P/native.glb" "$P/KAGARI_GOAL_COMBAT_V2.glb"
cp "$F/motion.json" "$P/motion.json"
SHA=$(sha256sum "$P/KAGARI_GOAL_COMBAT_V2.glb" | cut -d ' ' -f1)
blender -b --factory-startup --python-exit-code 2 -P "$S/reimport.py" -- \
 "$P/KAGARI_GOAL_COMBAT_V2.glb" "$SHA" "$P/reimport.json"
blender -b "$P/KAGARI_GOAL_COMBAT_V2.blend" --python-exit-code 2 -P "$S/check_editor.py" -- "$P/editor-check.json"
blender -b "$P/KAGARI_GOAL_COMBAT_V2.blend" --python-exit-code 2 -P "$S/check_props.py" -- "$P/prop-clearance.json"
blender -b "$P/KAGARI_GOAL_COMBAT_V2.blend" --python-exit-code 2 -P \
 scripts/kagari_cloak_v12/full_audit.py -- "$P/legacy-check.json"
blender -b --factory-startup --python-exit-code 2 -P "$D/compare_mantle.py" -- \
 "$F/KAGARI_GOAL_COMBAT_V1.blend" "$P/matched-mantle.json" \
 "$F/KAGARI_GOAL_COMBAT_V1.blend" "$P/KAGARI_GOAL_COMBAT_V2.blend"
blender -b --factory-startup --python-exit-code 2 -P "$D/measure_cape.py" -- \
 "$P/cape-measure.json" "$F/KAGARI_GOAL_COMBAT_V1.blend" "$P/KAGARI_GOAL_COMBAT_V2.blend"
bash "$S/run_preview.sh" "$P/KAGARI_GOAL_COMBAT_V2.glb" "$P/motion.json" "$P/godot-proof"
bash "$S/run_preview.sh" "$P/KAGARI_GOAL_COMBAT_V2.glb" "$P/motion.json" "$P/godot-opposite" opposite
godot --rendering-method gl_compatibility --audio-driver Dummy --path godot_scratch \
 --script "$PWD/$D/paired_sprint.gd" -- \
 "$F/KAGARI_GOAL_COMBAT_V1.glb" "$P/KAGARI_GOAL_COMBAT_V2.glb" "$SHA" "$P/sprint-frames"
```

To reproduce the comparison boards, use V1's studio_views.py on both exact
BLEND inputs and then review_boards.py. Mode look takes Goal V1 PNG, the owner's
V1.2 running 03_Profiles.png, F stills, V2 stills, and output JPEG. Mode
shoulders takes F's opposite-camera frames directory, V2's corresponding frames
directory, and output JPEG. The latter are real Godot framebuffer captures.
Use the F motion manifest unchanged; the final GLB only moves visual mesh and
morph target vertices, not animation curves or lab prop transforms.

## Boundary
Swords, bow and arrow are scratch scene props, not part of production equipment.
All F animation payloads, skin weights/geometry outside the four named nodes, face
identity and embedded materials stay in place. Style is judged with matching
before/after camera, pose and light; concept poses are illustrative. There is no
claim of Windows target performance or of readiness for production.
