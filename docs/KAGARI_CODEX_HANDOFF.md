# Kagari reconstruction handoff

## Current working asset

The owner rejected V3 candidates A, B and C and asked to resume from the V2 asset shown in the REJECTED column of the V3 review. Use the V2 Blender source and GLB from `b3cd801` as the active working files. The V3 studies are archived in commit `cd8a10b`.

The Asset Lab working baseline is the V2 source at `b3cd80182fd6de63c0d5b4b6ffed68992600f3e2`. The preceding refinement at `f7bb82b` is the CURRENT AFTER comparison. Read the [V2 report](../reports/KAGARI_V2_RECONSTRUCTION_REPORT.md) and the [movement and ASH v0.8 trial handoff](../reports/KAGARI_V2_MOVEMENT_HANDOFF.md). This is a Lab baseline decision, not production skin approval.

## Rebuild

Use Blender 5.3.1 and an empty output directory. The authoritative generator is `scripts/kagari/kagari_goal_build.py`. Its asset inputs include the Quaternius base/UAL clips and the documented CC0 scans in `input/kagari_v2_pbr`. The normal build saves the full-detail pieces checkpoint before reducing selected garment loops for the runtime GLB. With `--no-export`, the editable model retains those full-detail loops.

```sh
BLENDER_EXE=blender bash scripts/kagari/run_all.sh /absolute/path/to/new-output
python -I scripts/kagari/test_quality_gate.py
```

For a reference comparison, run `kagari_goal_render.py` with `--views reference,front,side,back,threeq,face_front,face_profile,collar,detail,pouch,hand,boots,sword,roll`. The `reference` camera freezes an idle copy with relaxed hands and matched ankle spacing, uses a transparent background, and writes projected landmarks. The render pose is presentation data and never changes the authored animation tracks.

The Godot scratch project takes `--profile=v2 --glb=/absolute/path/to/kagari_v2.glb --out=/absolute/path/to/screenshots` after its `--` delimiter. This explicitly validates the V2 material and texture contract. The [arena capture script](../reports/kagari_refinement_evidence/capture_in_ash.gd) can load the V2 GLB in a separate, unmodified ASH checkout at the recorded game revision.

## Review

Keep the baseline Blender file, V2 authoring source and LOD0 export recoverable. The geometry, PBR maps and edit history live in this Lab repository and its Cloud deliverable folder. Keep ASH game integration read-only and use a separate branch for further Lab work.

The owner still needs to review the model against the provided GOAL. Use the report's extreme-pose frames when tightening accessory clearances, and check the production Forward+ renderer on the target RTX A1000 before any release decision.

## Owner baseline freeze
Kagari V2 is now the frozen appearance baseline. Do not continue facial, hair, costume or material refinement without explicit owner approval. Preserve the verified source and exact original delivery; follow [repository storage policy](REPOSITORY_STORAGE.md). Existing production integration and performance gates remain open.
