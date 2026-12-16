# Kagari Goal Combat V3 — restrained final material tier

Standalone Asset Lab review. The exact K shape is immutable. Materials change on
ten existing slots across five named meshes; no mesh vertex, index, weight,
morph, scene node, bind, or animation payload is replaced. The dark liner uses
only the original neck liner/edge slots on K_Collar. It does not recolor the
forearm wraps. Existing hardware is not replaced; welt and harness contrasts
use their already authored primitive slots and preserve their attachments.
The GLB transplant appends only active new material resources, normal and other
identical resources are recovered by exact byte digest.

Build on Blender 5.0.1 from the exact verified K pair in scope_v3.py.
Review in real Godot 4.7.2. Keep the matching F/K motion.json unchanged.

```bash
D=scripts/kagari_goal_combat_v3
B=scripts/kagari_goal_combat
K=/absolute/path/to/verified-K
M=/absolute/path/to/new-material-candidate
blender -b --factory-startup --python-exit-code 2 -P "$D/retouch.py" -- "$K/KAGARI_GOAL_COMBAT_V2.blend" "$M"
python "$D/graft_materials.py" "$K/KAGARI_GOAL_COMBAT_V2.glb" "$M/materials-only.glb" "$M/KAGARI_GOAL_COMBAT_V3.glb"
cp "$K/motion.json" "$M/motion.json"
SHA=$(sha256sum "$M/KAGARI_GOAL_COMBAT_V3.glb" | cut -d' ' -f1)
python -I scripts/validate_glb.py "$M/KAGARI_GOAL_COMBAT_V3.glb" --embedded-textures --json "$M/validate-glb.json"
blender -b --factory-startup --python-exit-code 2 -P "$B/reimport.py" -- "$M/KAGARI_GOAL_COMBAT_V3.glb" "$SHA" "$M/reimport.json"
blender -b "$M/KAGARI_GOAL_COMBAT_V3.blend" --python-exit-code 2 -P "$B/check_editor.py" -- "$M/editor-check.json"
blender -b "$M/KAGARI_GOAL_COMBAT_V3.blend" --python-exit-code 2 -P scripts/kagari_cloak_v12/full_audit.py -- "$M/legacy-check.json"
bash "$B/run_preview.sh" "$M/KAGARI_GOAL_COMBAT_V3.glb" "$M/motion.json" "$M/godot-proof"
```

Use V1 studio_views.py and this folder's render_details.py for matched Blender
comparisons. material_boards.py takes the original Goal PNG, V1.2
02_Running/03_Profiles.png, F proof directory (containing its view-look folder), K proof
directory (containing views), then V3 proof containing views, details-before
and details-after. The paired Sprint proof is an actual Godot run against F,
not an animation generated from static renders.

The final scope cannot remove future visible garment placement issues or change
real game performance: unchanged geometry is an intended lock in this tier.
No production build, default, unlock, equipment or main change.
