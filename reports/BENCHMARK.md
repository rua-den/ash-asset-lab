# Benchmark — Phase 1 (2026-12-13)

Machine: Windows 11, NVIDIA RTX A1000 Laptop (4 GB), 31.7 GB RAM. Blender 5.3.1 (official, winget), EEVEE, 1024×1024, 32 samples.
Test asset: `Skeleton_Rogue.glb` (Kagari model, CC0). Source 4.83 MB.

## Results (`kagari_test`, with 95 animation clips)
| Step | Seconds |
| --- | --- |
| import | 1.7 |
| stats + save .blend | 0.1 |
| EEVEE render (1024²) | 1.1 |
| export GLB | 20.3 |
| **pipeline total (in Blender)** | **23.3** |
| wall-clock incl. Blender startup + validation | 25.0 |

Earlier cold run (first run after install, before a bug fix): 34.8 s total, import 4.2 s, render 6.5 s, export 23.8 s — the first launch is slower (shader/cache warm-up). Only 2 full runs were measured, so treat these as indicative, not statistically meaningful.

Variant `--no-animations`: total 3.3 s (export 0.36 s), GLB 0.34 MB, 5.1 s wall-clock.

## Asset metrics
| Metric | Blender | Independent validator (GLB) |
| --- | --- | --- |
| Triangles | 5,278 | 5,278 |
| Mesh objects | 10 | 10 |
| Bones / joints | 41 | 41 |
| Animation clips | 95 | 95 |
| Materials | 2 | 2 |
| Texture | 1024×1024 PNG (17 KB) | 1024×1024 PNG (17 KB) |

Files: `.blend` 7.1 MB, `.glb` 4.2 MB, preview PNG ≈ 1 MB.

## Validation
`validate_glb.py` (stdlib): header/magic/version/length, chunk layout, buffer & accessor bounds, triangle count, embedded image headers → **valid, 0 errors**. This is a structural check, not the Khronos glTF-Validator (not installed; would be a new dependency needing approval). Round-trip into Godot was not tested.

## Errors encountered and fixed
1. `$Input` is a reserved PowerShell variable → parameter renamed `-Source`.
2. glTF importer's `Icosphere` bone-shape helper inflated triangle count (5,358 vs real 5,278) and the camera bounds (character rendered at ~25% of frame) → excluded via `helper_objects()`.
3. `Bone.custom_shape` doesn't exist (it is on pose bones) → pipeline failed with "no camera"; error was captured in `metrics.json` and fixed.
4. Installer: first `winget` LTS 4.5 install was started, then switched to latest per user request; the detached MSI finished anyway and caused error 1618 on the 5.3.1 attempt; a retry succeeded and winget replaced 4.5 with 5.3.1. Only Blender 5.3 is installed now.

## Not done / limits
- No Godot import test of the exported GLB.
- No skeleton/animation modification — Phase 1 verified a round trip of an existing rigged asset.
- ComfyUI at `D:\stu\comfyui-test` and Ollama models were detected but not used in Phase 1.
