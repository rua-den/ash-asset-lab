# Kagari Goal Model V1 — implementation report

Branch `feat/kagari-goal-model-v1`. Blender 5.3.1, Godot 4.7.2, RTX A1000 Laptop (4 GB). Mesh/rig base: Quaternius Superhero Female + UAL1 Standard (CC0, copied read-only from `ash-requiem` into `input/poc01/`; the game repo was not touched).

## Status summary

| Item | Result |
|---|---|
| Improved editable model (.blend) | PASS: `output/kagari_goal_v1/kagari_goal_v1.blend` (gitignored, rebuild with `run_all.ps1`) |
| Headless EEVEE renders (9 views) | PASS |
| Before/after contact sheet | PASS (`kagari_goal_v1_before_after.png`: top = POC-01, bottom = new, same camera/light rig) |
| GLB export + structure | PASS (`validate_glb.py`: valid, 0 errors, 11.1 MB) |
| Skeleton vs ORIGINAL Female (65 joints, hierarchy, rest positions) | PASS (0 missing/extra/parent mismatches, worst position error 1.2e-6 m) |
| Weights: 0 unweighted, <=4 influences | PASS (0 unweighted in every costume object; max 4 in Blender; no `JOINTS_1` in the GLB) |
| Animation targeting | PASS (45 clips / 8775 channels, 0 bad targets, no target outside original skeleton) |
| Godot scratch import | PASS: GLB loads at runtime, 45 clips, 11 materials, renders correctly (`output/kagari_goal_v1/godot/*.png`) |
| Godot performance | 59.3 FPS avg, p95 16.7 ms, but **vsync-capped at 60**: shows no stutter, not a ceiling measurement |
| Triangle budget | PASS: 29,475 total (preferred ~30k, hard 40k) |
| Texture sizes | PASS: largest 2048 (inherited Quaternius skin/hair); new textures 256-512 |
| Texture references after reopening .blend | **FAIL (inherited)**: 3 of 10 images have no data (`T_Eye_Normal`, `T_Hair_2_Normal`, `T_Superhero_Female_Roughness`): they are referenced by the Quaternius glTF but not shipped in ASH's copy. Costume textures (cloth/leather normal, hair) are packed and intact. |
| Clipping of costume into body during animation | **FAIL for tunic panels, marginal elsewhere** (see below) |
| Visual match to the goal board | **PARTIAL** (see "Remaining differences") |
| `git pull --ff-only origin main` / `git push` | **BLOCKED**: `Permission denied (publickey)` for `git@github.com:rua-den/ash-asset-lab.git`. Remote/credentials were not altered. |
| V2 package `Kagari_Visual_V2_Assets.zip` | **BLOCKED**: not found on disk; rebuilt on the POC-01/Female base |
| Khronos glTF-Validator | **BLOCKED**: new dependency, not approved |

## What changed (versus POC-01)

POC-01 = flat red helmet-like hood, box cape, gold belt, skin-tight body. V2 is rebuilt from scratch as modular scripts in `scripts/kagari/`:
hair cap + layered bangs + side locks; hood with face opening, rim, brass piping; two layered mantle capelets with brass clasp; long folded cape with scalloped hem; fitted tunic/trousers shell (real body surface offset) + front/back tunic panels; shingled ivory forearm wraps; fingerless gloves; tall brown leather boots with toe box, heel, soles, two straps and brass buckles; leather belt + aged-brass buckle/rivets; diagonal chest strap, two thigh straps per leg, hip pouch; red stitch seams. 6,156 concealed body faces are removed. Materials are PBR with procedural cloth/leather normal maps (palette locked, leather warm brown per goal board).

Costume triangles 21,459 (+ 8,016 body/eyes/brows) = 29,475.

## Metrics

Build 30.9 s total (GLB export 22.3 s, UAL attach 5.1 s, all costume steps < 0.2 s each); renders 0.4-1.8 s per view. 12 glTF materials, 6 textures in the GLB (2x2048, 2x512, 256x256, 256x512). Skeleton hash unchanged in Blender (`6e53bebe...`).

## Clipping audit (`kagari_goal_audit.py`)

Share of vertices inside the body (6 samples per clip, 45 clips, tolerance 3 mm), worst clip:
Cape 4.5 %, Mantle 6.1 %, Hood 12.0 % (≈9.7 % already in the T-pose: the hood skirt overlaps the shoulder/neck surface by design; hidden under the mantle), Outfit 1.9 %, **Tunic panels up to 32 %** (crouch, sit, roll, run, jog: skirt panels have no cloth sim and pass through the thighs). Idle/sword/walk are 2-14 %. This is a real defect: needs leg-driven panel weights or a split skirt. The cape stays acceptable (< 5 %) but flat-shaded checks in Roll show it trailing correctly.

## Remaining differences vs the goal board

1. **Face/head**: unchanged Quaternius face (strong brows, no mature anime face, no scar). Largest gap.
2. **Hair**: thin spiky bob; the goal has full volume with swept bangs and jaw-length locks. Mostly hidden by hood.
3. Hood and mantle are smooth stylised shells, no worn-velvet detail or fold sculpting; no emblem on cape (the emblem on the board is not canon-locked, intentionally omitted).
4. Feet: boot toes are still blobby; the boot silhouette is not yet the board's sculpted heel/lace boot.
5. Tunic is a plain shell: no stitched panelling/knee guards as on the board.
6. Tunic panels clip in leg-heavy animations; no cloth simulation on the cape.
7. Skin/eyes unchanged except roughness.
8. Visible "weave" normal map on cloth is procedural, uniform.

## Iterations

R1: fabric normal too coarse, hood crown hole, angular panels → fixed. R2: cape hole at back, boots shapeless, hair sparse → fixed partly. R3-R4: cape/panel conflict (folds went inward), hood arch polygonal → outward-only folds, denser rings. R5-R6 (after seeing the goal board): added chest strap, thigh straps, pouch, gloves, taller boots, longer side locks, brass trim; found floating buckles (wrong radius) and flat pink cloth → fixed anchor to ring, darker lighting rig and warm leather.

## Reproduce

```powershell
.\scripts\kagari\run_all.ps1                         # build + GLB + 9 views (new and POC-01 'before')
python -I scripts\validate_glb.py output\kagari_goal_v1\kagari_goal_v1.glb
python -I scripts\validate_rig.py output\kagari_goal_v1\kagari_goal_v1.glb --original input\poc01\female\Superhero_Female_FullBody.gltf
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P scripts\kagari\kagari_goal_audit.py -- --blend output\kagari_goal_v1\kagari_goal_v1.blend --out-dir output\kagari_goal_v1 --before-dir output\kagari_goal_v1\before
Godot_..._console.exe --path godot_scratch -- --glb=<abs>\kagari_goal_v1.glb --out=<abs>\godot\
```
(`before/` needs `output\poc01\kagari_poc01.blend`, made by `scripts\poc01_costume.py`.)
