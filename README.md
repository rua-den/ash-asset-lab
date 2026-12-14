# ASH Asset Lab — Phase 1

Free, local-first Blender (bpy) pipeline for ASH REQUIEM 3D assets. Works headless, no Blender MCP, no paid APIs.

```powershell
.\scripts\run_pipeline.ps1 -Source input\Skeleton_Rogue.glb -Name kagari_test
```
Produces in `output\kagari_test\`: `.blend`, `.glb`, EEVEE `_preview.png`, `_metrics.json`, `_validation.json`.

- Agent instructions: [AGENTS.md](AGENTS.md) (also used by `CLAUDE.md`)
- Results: [reports/BENCHMARK.md](reports/BENCHMARK.md)
- Asset sources/licenses: [docs/ASSET_SOURCES.md](docs/ASSET_SOURCES.md)

Requires Blender (official build; tested 5.3.1 via `winget install BlenderFoundation.Blender`) and Python 3 for the validator.

## Storage and frozen baseline

Kagari V2 is frozen. See [repository storage policy](docs/REPOSITORY_STORAGE.md) for the archived historical outputs and rebuild instructions. Generated `output/` is local only.

## Interactive Asset Viewer

Open `godot_scratch/project.godot` and press F5. Use the local frozen Kagari V2 GLB or Open GLB. If missing, run `.\scripts\kagari\build_kagari_v2.ps1` (does not overwrite an existing delivery). See [viewer controls and setup](docs/ASSET_VIEWER.md). No ASH REQUIEM integration is required.

Historical A/B: build V1 with `.\scripts\kagari\build_kagari_v1.ps1`, then F5 to compare V1 (378a099) and frozen V2. No model source changes.
