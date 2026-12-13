# ASH Asset Lab — Phase 1

Free, local-first Blender (bpy) pipeline for ASH REQUIEM 3D assets. Works headless (Blender MCP optional for exploration, see AGENTS.md), no paid APIs.

```powershell
.\scripts\run_pipeline.ps1 -Source input\Skeleton_Rogue.glb -Name kagari_test
```
Produces in `output\kagari_test\`: `.blend`, `.glb`, EEVEE `_preview.png`, `_metrics.json`, `_validation.json`.

- Agent instructions: [AGENTS.md](AGENTS.md) (also used by `CLAUDE.md`)
- Results: [reports/BENCHMARK.md](reports/BENCHMARK.md)
- Asset sources/licenses: [docs/ASSET_SOURCES.md](docs/ASSET_SOURCES.md)

## Kagari goal model
```powershell
python -I scripts\kagari\test_quality_gate.py
.\scripts\kagari\run_all.ps1
```
Target: [docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.md](docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.md). Report: [reports/KAGARI_GOAL_IMPLEMENTATION.md](reports/KAGARI_GOAL_IMPLEMENTATION.md). Palette: `docs/kagari_palette_v1.json`.

`output/` is **not committed** (regenerable, heavy); run the scripts to recreate it.

Requires Blender (official build; tested 5.3.1 via `winget install BlenderFoundation.Blender`) and Python 3 for the validator.
