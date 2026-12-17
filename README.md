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

## Kane R4 · standalone Godot trial

On this branch, open [input/kane/r4/Kane-Godot/project.godot](input/kane/r4/Kane-Godot/project.godot) with **Godot 4.8** and press **F5**. **Tab** switches between the gallery and the practice room; **H** toggles the helmet. See the [controls and setup guide](input/kane/r4/Kane-Godot/HUONG-DAN.md).

This is the original R4 from Asset Lab commit `57c83ba19d4c889ada7acab155c78c212a11d95e`, not A2 or R5. The R4 Blender source SHA-256 matches [the source QA receipt](input/kane/r4/QA.json): `e202b3b161f0875e79e0f232455c8e96c3f03ebad4322e86d0ed4ecffe80f4e4`. The packaged runtime GLB SHA-256 is `2b51898f599e32e17302d5244a4fb0d0d92532d30dfdc4aaedac82b634ff6d68`. The existing R3 preview and Kagari projects are untouched. This project is for Asset Lab only, not the production game.
