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

Done on top of V1, in local commits (full-run gate verified):
- Face `b7dfca6`: topology-preserving head displacement, UV face albedo for lips/freckles, softer brow treatment, and an opt-in scar flag. The supplied head mesh, weights, 65-joint skeleton and 45 clips remain unchanged.
- Hood, mantle and cape `b57a3be`: added a second fold octave, layered cloth normals, and a continuous cape hem wear gradient while preserving the rim piping, brass button and back sigil.
- Hip pouch and outfit seams `906f72b`: replaced the box pouch with a rounded lofted body/flap, belt attachment and brass clasp; added separate skinned tunic/trouser seam geometry.
- Boots `be69a75`: added separated block heels and sole welts, with calmer leather normal response; existing rounded toes, laces and hardware remain.
- Materials `bea235b`: added modest per-material roughness variation and sparse wear patches.

Latest full run: build `errors=[]`, `technical_candidate_pass=true`, 31,890 triangles, 4.906542% worst tunic clipping, 65 joints and 45 clips unchanged. `visual_approved`, `runtime_approved` and `gold_master_approved` remain false.

## Gap to goal, by piece (largest visual win first)

| Piece | Goal | Now | Next step |
| --- | --- | --- | --- |
| Face | Semi-real adult face, soft brows and freckles; no canonical scar | Existing head is softer and more readable, but remains stylized/angular versus the realistic adult goal; the optional scar flag remains off by default | Further visual likeness would require owner review of the supplied head topology |
| Hood/mantle | Thick folded wool, brass edge, button | Added fold octave and cloth normals; still simpler and cleaner than the painted goal | Owner review of fold scale and silhouette |
| Cape | Heavy folds, worn hem, glowing sigil | Sigil and continuous hem wear are present; folds and wear remain subtle at rendered scale | Stronger painted wear or cloth treatment only if later approved |
| Tunic/trousers | Seams, panels, knee pads | Separate stitched tunic/trouser seams added; no guards were added because clipping was already near the 5% limit | Keep guards out unless a measured clipping-safe design is approved |
| Hip pouch | Rounded flap pouch + brass buckle | Rounded lofted pouch, strap and clasp are present but partly hidden behind the sword hand/belt framing in the detail view | Reframe or adjust only with another measured iteration |
| Boots | Heavy lace-up boots, block heel, welt | Laces, separated block heels and sole welts are present; proportions remain simpler than the goal | Owner review of boot silhouette |
| Materials | Painted wear, edge highlights | Roughness variation and sparse wear patches are present; cloth texture/wear remains subtle at rendered scale | Stronger wear would need visual review |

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
