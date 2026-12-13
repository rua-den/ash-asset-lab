# Kagari — handoff (goal-matching polish)

Target: get the in-game model as close as practical to `docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png`
(spec: `KAGARI_VISUAL_GOAL_V1.md`, colours: `docs/kagari_palette_v1.json`). Read `AGENTS.md` first.
V1 is merged to `main`; polish work lives on `feat/kagari-polish` (branch off `main`, owner merges).
Never touch `D:\stu\repo\ash\ash-requiem`. `output/` is git-ignored: always rebuild before judging.

## Run

```powershell
python -I scripts/kagari/test_quality_gate.py
.\scripts\kagari\run_all.ps1            # full build + validators + 9 renders + audit + gate (~3 min)
.\scripts\kagari\run_build.ps1 -Views back,face -Prefix t1   # quick build (no export) + review renders in output\kagari_goal_v1\review
```

Result to read: `output/kagari_goal_v1/kagari_goal_v1_build_metrics.json` (`errors` must be empty) and
`..._quality_gate.json` (`technical_candidate_pass`). Open `output/kagari_goal_v1/kagari_goal_v1.blend` in Blender to inspect.
Constraints kept by the gate: 65-joint skeleton + 45 clips unchanged, <=40k tris, tunic clipping <=5%.

## State (feat/kagari-polish)

Done on top of V1 (all gate-verified, ~31.4k tris):
- Boots: rounded toe box (superellipse), smooth sole, chunkier straps/buckles, lace-up front.
- Cape: raised brass sigil on the back that follows the folds.
- Hair: hairline/bangs reach the brow, denser fringe, fuller side locks.

## Gap to goal, by piece (largest visual win first)

| Piece | Goal | Now | Next step |
| --- | --- | --- | --- |
| Face | Semi-real adult face, soft brows, scar on cheek, freckles | Quaternius face: heavy brows, plastic skin | Edit the existing head (see "Face plan"), do not rebuild it |
| Hood/mantle | Thick folded wool, brass edge, button | Smooth, few folds | Add fold displacement + cloth normal detail; keep rim piping |
| Cape | Heavy folds, worn hem, glowing sigil | Broad folds, plain hem | Hem wear/gradient in texture, extra fold octave |
| Tunic/trousers | Seams, panels, knee pads | Few seams | More stitched seams/panels (kg_outfit.py), knee/shin guards |
| Hip pouch | Rounded flap pouch + brass buckle | Plain boxes | Rebuild in kg_straps.py as a rounded lofted pouch with flap and strap |
| Boots | Heavy lace-up boots, block heel, welt | Laces done; no distinct heel/welt | Heel block + sole welt, calmer leather normal |
| Materials | Painted wear, edge highlights | Uniform | Per-material roughness variation, vertex-colour/texture wear |

Known open item: `Sitting_Enter` hood/tunic contact peaks around 5.1% at frame 10 (see report).

## Face plan (cheapest path)

Keep the Quaternius head (same skeleton, weights and UAL clips; no facial bones exist, so a new mesh buys no expression).
1. Shape: script-driven vertex displacement of the head mesh (jaw width, brow ridge height, eye size/tilt, nose bridge) in a new `scripts/kagari/kg_face.py`; keep vertex count and weights untouched.
2. Skin/face texture: new procedural face albedo in `kg_materials.py` (lighter brows, lip colour, freckles, cheek scar, subtle eye makeup) replacing the inherited skin shading for the face region only.
3. Optional: local ComfyUI texture generation once the ComfyUI path is confirmed and approved (`D:\stu\comfyui-test` is not evaluated). Licence rules in `AGENTS.md` apply.
Do not hand-sculpt or import a new head: it forces a re-rig, new weights and a full re-validation for no gameplay benefit at the isometric camera.

## Rules for each iteration

1. Change one piece, rebuild with `run_build.ps1`, look at the render next to the goal board (same view).
2. Run `run_all.ps1`; do not weaken gates. Read `errors` before claiming success.
3. Report remaining differences per piece in `reports/KAGARI_GOAL_IMPLEMENTATION.md`; keep technical, visual (owner) and runtime (Godot on RTX A1000) approvals separate.
4. Commit source and docs only. Put small evidence in `reports/kagari_goal_evidence/`.
