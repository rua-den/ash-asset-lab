# AGENTS.md — ASH Asset Lab

Shared instructions for any coding agent (Codex, Claude Code, others). `CLAUDE.md` points here.

## Purpose
Local-first, free pipeline that produces 3D game assets for ASH REQUIEM using the **Blender Python API (bpy)**. No paid APIs.

## Blender MCP (official Blender Lab)
Server: `D:\stu\repo\ash\blender_mcp` (clone of `projects.blender.org/lab/blender_mcp`, outside every repo), registered in `.mcp.json` as `blender` (`uv run blender-mcp`, stdio). Needs Blender 5.1+ with the Blender Lab add-on enabled and its server started (viewport sidebar / add-on preferences).
- **Use MCP to explore** (look at the live scene, screenshots, try modelling ideas). **Lock results into scripts** (`scripts/`) and validators; the headless pipeline stays the source of truth and the only way to build deliverables.
- MCP talks to ONE Blender session: lanes/sub-agents must not share it; parallel work uses headless `blender -b`.
- It executes LLM-generated Python in Blender with no guards: start the add-on server only while working, keep it on localhost, work on copies of `.blend` files.
- Update the clone only after reading the upstream diff: `git -C D:\stu\repo\ash\blender_mcp pull`.

## Hard rules
- **Never commit `output/`** (git-ignored; regenerate with the scripts). Commit only source, docs, small `reports/*_evidence/` files and `input/` with its license.
- **Never modify, commit to, or push the ASH repo** (`D:\stu\repo\ash\ash-requiem`). Read-only. Copy assets *into* `input/` instead.
- **No paid APIs.** Local tools only (Blender, Ollama, ComfyUI).
- **License first:** only use assets with a documented license. ASH policy: unknown/ambiguous license = do not use. Store the license text next to the input (`input/<asset>.LICENSE.txt`) and record it in `docs/ASSET_SOURCES.md`.
- **Official sources only**; do not run scripts from unknown repositories; do not install software/dependencies without user approval.
- No PII, credentials or internal infrastructure details in this repo.

## Layout
| Path | Content |
| --- | --- |
| `scripts/blender_pipeline.py` | bpy pipeline: import → stats → .blend → EEVEE preview → GLB → metrics JSON |
| `scripts/validate_glb.py` | Independent stdlib GLB validator (no Blender) |
| `scripts/labcommon.py` | Shared bpy helpers (skeleton fingerprint, weight audit, action F-curves for Blender 5 layered actions) |
| `scripts/poc01_inspect.py` / `poc01_costume.py` | POC-01: audit Quaternius Female + UAL; build Kagari costume on the real base mesh, render 4 views, export GLB |
| `scripts/validate_rig.py` | Independent rig check of an exported GLB vs the ORIGINAL file (joints/parents/positions, skin weights, anim targets) |
| `scripts/run_pipeline.ps1` | Orchestrates both, wall-clock timing |
| `scripts/detect_env.ps1` | Hardware/software detection → `reports/env.json` |
| `input/` | Source assets + license files |
| `scripts/kagari/` | Kagari goal model: `run_all.ps1` (runner) + `kagari_goal_build/render/audit.py`, `kg_*.py` piece builders, `quality_gate.py` + `test_quality_gate.py` |
| `docs/art/characters/kagari/` | Approved visual goal (`KAGARI_VISUAL_GOAL_V1.md` + `.png`) |
| `docs/kagari_palette_v1.json` | Single source of truth for Kagari colours (read by the build) |
| `godot_scratch/` | Throw-away Godot project for runtime GLB checks |
| `output/<name>/` | **Not in git** (ignored, regenerable): `.blend`, `.glb`, renders, `_metrics.json`, `_validation.json`, `blender.log` |
| `reports/*_evidence/` | Small, committed evidence (PNG/JSON/short video) that a report links to; copy it here from `output/` by hand |
| `reports/BENCHMARK.md` | Measured results and known issues |
| `docs/ASSET_SOURCES.md` | Provenance and licenses |

## Run
```powershell
.\scripts\detect_env.ps1
.\scripts\run_pipeline.ps1 -Source input\Skeleton_Rogue.glb -Name kagari_test
```
Direct: `blender -b --factory-startup -P scripts\blender_pipeline.py -- --input X --out-dir Y --name Z [--resolution 1024] [--no-animations]`

Blender is found via `$env:BLENDER_EXE`, PATH, or `C:\Program Files\Blender Foundation\*`. Tested with Blender 5.3.1 (winget `BlenderFoundation.Blender`; `run_all.ps1` defaults to `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`, override with `$env:BLENDER_EXE`).

## POC-01 (Kagari costume)
```powershell
$bl='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $bl -b --factory-startup -P scripts\poc01_inspect.py -- --female input\poc01\female\Superhero_Female_FullBody.gltf --ual input\poc01\ual\UAL1_Standard.glb --out output\poc01\inspect.json
& $bl -b --factory-startup -P scripts\poc01_costume.py -- --female input\poc01\female\Superhero_Female_FullBody.gltf --ual input\poc01\ual\UAL1_Standard.glb --out-dir output\poc01 --name kagari_poc01
python -I scripts\validate_glb.py output\poc01\kagari_poc01.glb
python -I scripts\validate_rig.py output\poc01\kagari_poc01.glb --original input\poc01\female\Superhero_Female_FullBody.gltf
```
Results: `reports/POC-01.md`. The ASH repo is `D:\stu\repo\ash\ash-requiem` (separate Git root; this Lab is in no repo).

## Conventions & gotchas
- **Never trust "step ok"**: Blender operators can return without writing a file. Check the file exists (renders) and run the independent validators.
- Blender 5.x: `Action.fcurves` is gone (layered actions) — use `labcommon.action_fcurves`.
- Colours from ASH `.tres` are sRGB; Principled "Base Color" is linear → convert. Use view transform `Standard` for true colours.
- Use absolute output paths in bpy scripts. Mute NLA tracks for static renders.
- Quaternius Female/UAL: same 65 bone names, different rest pose → retarget by name only.
- run_pipeline.ps1 works on Windows PowerShell 5.1 and 7.
- Pipeline records every step's time and exceptions in `*_metrics.json`; a failed step exits non-zero. Always read `errors` — do not assume success from logs.
- PowerShell: `$Input` is reserved, hence the `-Source` parameter.
- glTF importer adds an `Icosphere` bone-shape helper; the pipeline excludes it from stats/framing (`helper_objects()`).
- EEVEE id is `BLENDER_EEVEE` in 5.x (`BLENDER_EEVEE_NEXT` in 4.2–4.5); both handled.
- GLB export time is dominated by animation clips (95 clips ≈ 20 s; none ≈ 0.4 s). Use `--no-animations` for static iteration.
- Run Python that reads untrusted files with `python -I`.
- Hardware: 4 GB VRAM — keep EEVEE previews ≤ 2048 px; Cycles/GPU AI generation needs care.

## Kagari goal model (scripts/kagari/)
```powershell
python -I scripts\kagari\test_quality_gate.py
.\scripts\kagari\run_all.ps1   # needs output\poc01\kagari_poc01.blend for the before/after sheet (build it with the POC-01 commands above)
```
`run_all.ps1` builds the costume on the real Female base (modular `kg_*.py` piece builders + `kagari_goal_build.py`), exports the GLB and renders 9 views; `kagari_goal_audit.py` does weight/texture/clipping audit + before/after sheet; `godot_scratch/` is a throw-away Godot project for runtime GLB checks. Report: `reports/KAGARI_GOAL_IMPLEMENTATION.md`. V1 is merged to `main`. Work on a feature branch off `main`; the owner merges. Never touch `ash-requiem`. Visual target: `docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.{md,png}`; colours live only in `docs/kagari_palette_v1.json` (code reads it, no hard-coded hex). Rebuild (`run_all.ps1`) before editing: `output/` may be older than `main`.

## Next steps (Phase 2 candidates)
Batch runner over a folder; LOD/triangle-budget checks; texture-size budget gate; Godot import check (read-only in ASH); ComfyUI texture generation (local) once a ComfyUI path is confirmed (a copy exists at `D:\stu\comfyui-test`, not yet evaluated).
