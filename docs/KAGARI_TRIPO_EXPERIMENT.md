# Kagari — Tripo experiment

Status: reference located and visually inspected; crop script added (not executed in this environment); generation NOT submitted. No generation credits spent by this experiment.

Baseline: main at d1838174324b34987f060880ff8762a82073e245. Keep main and ash-requiem untouched.

## Locked reference
- docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png (Git blob 1d9d78a8310e6c37737100c7ed689147afb19d65)
- The source is a multi-panel concept board; do not upload the whole board to single-image generation.
- Run `python -m pip install Pillow` if needed, then `python scripts/kagari/prepare_tripo_reference.py`. Inspect output/kagari_tripo/reference_front.png for any neighboring character fragments or missing cape edges before upload.
- Preserve the soft feminine face, short black bangs, wine-red hood/cape, charcoal clothing, ivory wraps and aged brass hardware.

## Trial 01
- One Image-to-3D attempt, Smart Mesh Nexus v2 (Nexus-v2.0-20260801), quad topology, requested 10,000 faces, symmetry disabled, standard 2K texture, no extra PBR generation. These are requested settings, not measured mesh properties.
- Inspect account plan entitlement and charge shown by Studio before submission; the MCP cannot verify balance or actual charge. Do not start additional generations, rigging, remesh or upscale automatically.
- Upload the isolated front reference via Studio. If using MCP, it requires an uploaded object key or upload-backed image ID. The current chat has no binary HTTP PUT facility for its upload grant. No task exists yet.
- Save task ID, model ID, version/settings, observed charge and preview. Export GLB if eligible; record actual triangle count, texture dimensions and materials.

## Review gates
1. Compare front, side, back and isometric renders against the original board and existing Blender candidate. Reject duplicate bodies, malformed face, fused arms/cape, wrong clothing or missing features.
2. In Blender inspect topology, UVs, material separation, scale, normals, and deformation suitability. Target <=40k triangles after triangulation; keep textures appropriate for RTX A1000 Mobile 4 GB.
3. Preserve or transfer the existing Quaternius 65-bone skeleton and animation compatibility; do not replace the production skeleton without owner approval.
4. Validate Godot import and idle, run, attack, roll, clipping and measured performance. No PASS without evidence.
5. No merge to main before owner review. Check free-plan commercial-use rights before any production use.

The generated model is an experimental candidate, not an approved production asset.
