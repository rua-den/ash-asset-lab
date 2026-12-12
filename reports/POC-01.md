# POC-01 — Kagari test costume on the real ASH base mesh (2026-12-13)

Blender 5.3.1 (official, winget) · EEVEE · RTX A1000 4 GB · RAM 31.7 GB · all tools local/free.
Base: **Quaternius Superhero Female** (CC0) + **UAL1 Standard** animations (CC0), copied read-only from `ash-requiem`.

## Verdict table
| # | Requirement | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Blender + headless | **PASS** | `blender -b` 5.3.1 runs import/render/export; also OK from Windows PowerShell 5.1 and 7 |
| 2 | Git root / no impact on ASH | **PASS** | Lab is in **no** git repo. ASH root is `D:/stu/repo/ash/ash-requiem` (branch `main`, a sibling). ASH working tree clean except `.agent-work-import.log` (untracked, dated 12-12, pre-existing). Recent ASH commits are by its own author at 00:21–00:46, before this POC started (~01:12). Nothing written to ASH |
| 3 | Get base + UAL read-only | **PASS** | Female files match all SHA-256 in ASH `PROVENANCE.txt`; `UAL1_Standard.glb` is byte-identical to ASH copy (its PROVENANCE lists no hash). Licenses CC0, stored in `input/poc01/` |
| 4 | Import into Blender | **PASS** | 65-bone armature + 3 meshes imported (`output/poc01/inspect.json`) |
| 5a | Mesh check | **PASS** | `Superhero_Female` 12,812 tris/7,376 verts, 1.775 m; Eyes 768; Eyebrows 1,480 |
| 5b | Skeleton check | **PASS** | 65 bones. UAL has the same 65 bone **names**, but rest-pose positions differ (UAL is the male mannequin) → retarget by name (as ASH does at runtime) |
| 5c | Bone weights | **PASS** | 0 unweighted verts, max 4 influences, weight sums exact (error 0.0) |
| 5d | Materials | **PASS with caveat** | 3 materials, 3 textures load (2048² base/hair, 2048² normal, 256² eye). 3 referenced textures (roughness, hair normal, eye normal) are **not shipped** — already documented in ASH PROVENANCE; Blender logs 3 "Missing image" errors, harmless |
| 5e | UAL ↔ Female compatibility | **PASS** | 45 clips, 29,250 F-curves checked, 0 target a bone missing on the Female skeleton |
| 6 | Skeleton kept unchanged | **PASS** | Blender fingerprint identical before/after; **independently**, exported GLB vs the *original ASH gltf*: 65/65 joints, same parents, worst position error 1.2 µm. Limit: compares joint world positions, not rotations/roll |
| 7 | Kagari test costume | **PARTIAL** | Real, skinned, animatable — but rough. See "Costume quality" |
| 8 | Render front/side/back/iso (EEVEE) | **PASS** | `kagari_poc01_{front,side,back,iso}.png` 1024², plus `base_front` (before) and `pose_sword`/`pose_spell` (UAL clips on the costume) |
| 9 | Save .blend + export .glb | **PASS** | `kagari_poc01.blend` 21.5 MB, `kagari_poc01.glb` 11.4 MB (incl. 45 clips) |
| 10 | Re-validate GLB | **PASS (own validators)** | `validate_glb.py`: valid, 25,420 tris, 1 skin/65 joints, 45 anims, 8 materials. `validate_rig.py`: 12 skinned primitives, 0 out-of-range joints, 0 unweighted, weight sums exact, 8,775 animation channels all valid. |
| 11 | Khronos glTF-Validator | **BLOCKED** | Would be a new dependency → needs approval |
| 12 | Import in Godot | **NOT TESTED** | Would need Godot + a project; ASH repo must not be touched |

## How the costume is built
Pieces are **derived from the real base body mesh** (surface pushed out along welded normals, cut by z-plane bisects + smoothed bone-weight membership), so they inherit the exact skin weights of the ASH rig. Palette = ASH `kagari.tres` (crimson, bone, gold) + dark leather. Pieces: hood, mantle, jerkin, belt (gold), sleeves, forearm wraps (bone), trousers, boots, and a back shroud (a cloth strip, weights transferred from the body, leg weights folded into the pelvis). No primitive replaces the character.

| Piece | Tris | | Piece | Tris |
| --- | --- | --- | --- | --- |
| hood | 1,326 | | wraps | 754 |
| mantle | 1,362 | | trousers | 1,772 |
| jerkin | 1,382 | | boots | 2,100 |
| belt | 352 | | shroud | 504 |
| sleeves | 808 | | **costume total** | **10,360** |

Character total **25,420 tris** (base 15,060 + costume 10,360, **+69 %**). Textures in GLB: 4 × (2048²/256²) PNG ≈ 7.0 MB — all from the base; the costume adds no textures (flat colours).

## Costume quality — honest assessment
It proves the pipeline (real mesh → rigged costume → animated GLB → validated). It is **not production art**:
- Hood reads as a helmet/bob, not a hood (no cowl/peak; ears bulge).
- Cut edges are ragged in places (mantle hem, sleeve/wrap borders, belt); small skin slivers show on the inner thighs.
- Back: the shroud overlaps the mantle (visible dark patch); in motion it is a rigid sheet (no cloth sim; ASH has its own procedural cloth in `armor_cloth.gd`).
- Shells duplicate dense body topology: +69 % tris, and the body underneath is not removed (overdraw, possible z-fighting).
- Single-sided shells exported as double-sided materials.

## Timings (this machine)
Whole script 19.2 s: costume build 0.4 s total, UAL attach 2.3 s, save .blend 0.4 s, 7 EEVEE renders 0.3–0.7 s each, **GLB export 12.4 s** (45 clips dominate). Wall-clock incl. Blender startup ≈ 21 s. VRAM/RAM peak was **not measured**.

## Problems found and fixed during this POC
1. Phase-1 `poc01_inspect` check "action bones missing on Female" was **vacuous** (Blender 5 removed `Action.fcurves`) → rewrote via layered-action API; now 29,250 F-curves really checked.
2. Renders silently **not written** yet reported ok (relative output path + unchecked operator result) → absolute paths + explicit file-exists check; same guard added to `blender_pipeline.py`.
3. Attaching UAL left all 45 NLA tracks active → static previews showed a blended walk pose → tracks muted for static renders, unmuted only for export.
4. Colours too pink/grey: ASH sRGB colours fed into Blender's linear input + AgX view transform → sRGB→linear conversion + `Standard` view transform.
5. `run_pipeline.ps1` aborted under Windows PowerShell 5.1 when Blender wrote to stderr → fixed; verified on 5.1 and 7.
6. Importer's `Icosphere` bone-shape helper excluded from stats/frames (Phase 1).

## Files
`output/poc01/`: `kagari_poc01.blend`, `.glb`, `_front/_side/_back/_iso.png`, `_base_front.png`, `_pose_sword.png`, `_pose_spell.png`, `_metrics.json`, `_validation.json`, `_rig_validation.json`, `inspect.json`.
Scripts: `scripts/poc01_inspect.py`, `poc01_costume.py`, `validate_rig.py`, `labcommon.py`.
Reproduce: see AGENTS.md ("POC-01").

## Recommended next steps
1. Improve costume art: real hood with cowl, retopo/decimate shells (target ≤ +25 % tris), delete body faces hidden under clothing, fix seams/overlaps.
2. Approve (or reject) the Khronos glTF-Validator; decide how to test the GLB import in Godot without touching the ASH repo (e.g. a scratch Godot project in the Lab).
3. ~~`git init`~~ done by the owner in `ash-lab-git` (remote configured; nothing pushed by the agent).
