# ASH Asset Lab — Phase 1
> **[Kagari R34 Motion v1.0](docs/KAGARI_R34_MOTION.md)** · F5 → **R34 Motion v1.0 / 9 attacks**. Press Esc to return to the original sandbox.
>
> **[ASH REQUIEM integration plan](docs/KAGARI_R34_INTEGRATION.md)** · [Kagari R34 cape profiles](scripts/kagari_r34/README.md). Open `godot_scratch/project.godot` and press **F5**. R34 is the active Asset Lab baseline.

Free, local-first Blender (bpy) pipeline for ASH REQUIEM 3D assets. Works headless, no Blender MCP, no paid APIs.

```powershell
.\scripts\run_pipeline.ps1 -Source input\Skeleton_Rogue.glb -Name kagari_test
```
Produces in `output\kagari_test\`: `.blend`, `.glb`, EEVEE `_preview.png`, `_metrics.json`, `_validation.json`.

- Agent instructions: [AGENTS.md](AGENTS.md) (also used by `CLAUDE.md`)
- Results: [reports/BENCHMARK.md](reports/BENCHMARK.md)
- Asset sources/licenses: [docs/ASSET_SOURCES.md](docs/ASSET_SOURCES.md)

Requires Blender (official build; tested 5.3.1 via `winget install BlenderFoundation.Blender`) and Python 3 for the validator.

## Kagari baseline for Blender and Godot

F5 loads **R34**. For Blender import, the runtime hash and
Goal V1.2 comparisons, see the [R34 review](scripts/kagari_r34/README.md).
For historical Kagari B and older Git checkpoints, use the
[Kagari handoff](docs/KAGARI_CODEX_HANDOFF.md).
See [viewer controls](docs/ASSET_VIEWER.md) and the
[storage policy](docs/REPOSITORY_STORAGE.md).
