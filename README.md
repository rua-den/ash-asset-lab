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

## Kagari baseline for Blender and Godot

**Kagari B (D face + thigh strap refinement) is the sole active baseline.**
Open `godot_scratch/project.godot` with Godot 4.7.2 and press **F5**. No CMD,
ZIP, or Blender build is needed. For Blender import, exact hashes, the Goal
V1.2 reference and older Git checkpoints, use the
[Kagari handoff](docs/KAGARI_CODEX_HANDOFF.md).
See [viewer controls](docs/ASSET_VIEWER.md) and the
[storage policy](docs/REPOSITORY_STORAGE.md).

## Kane preview (separate project)

Open [input/kane/preview/project.godot](input/kane/preview/project.godot) in Godot
4.7.2 and press **F5** for the [R3 F2B4 working checkpoint](input/kane/r3/README.md).
No CMD, ZIP, or rebuild is required. Stock BLACKENED PLATE from ASH `9c6940a`
is unchanged; open `input/kane/preview/kane.tscn` and press **F6** for the original
or see the [stock setup and source notes](input/kane/README.md).
