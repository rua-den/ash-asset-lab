# Kagari handoff

## V3 owner decision

The owner rejected the V2 face and explicitly authorized replacing the Quaternius head with newly sculpted geometry or a documented, commercially licensed head. This supersedes any earlier instruction to preserve the existing face mesh. The canonical visual reference is `docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png`. Preserve the 65-joint rig, 45 clips, weapon sockets and approved costume. Retain all three editable V3 candidates for owner selection on `feat/kagari-face-reconstruction-v3`. Face approval is pending.

## V2 baseline

V2 lives on `feat/kagari-v2-reconstruction`. The preceding refinement at `f7bb82b` is the CURRENT AFTER baseline for V2. Read the [V2 report](../reports/KAGARI_V2_RECONSTRUCTION_REPORT.md) before reviewing the model or taking the next artist pass.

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

## Build and review V3 candidates

Start from the same packed, optimized V2 Blender source used as the reference. The V3 build replaces facial geometry on that scene and reuses its rig, outfit and animations. The source directory can be overridden for compatible MakeHuman OBJ and target bundles. The authoring versions preserve the full-resolution head.

```sh
blender -b --factory-startup -P scripts/kagari/build_face_v3.py -- \
  --baseline /absolute/path/to/kagari_v2.blend --out /absolute/path/to/v3
blender -b --factory-startup -P scripts/kagari/render_face_v3.py -- \
  --out /absolute/path/to/clay --keys A,B,C --views front,left,right,threeq,rear_threeq
```

Godot Lab accepts `--profile=v3` for the new eye, hair, brow and skin material contract. See the [V3 report](../reports/KAGARI_FACE_V3_REPORT.md) and [pending face selection record](art/characters/kagari/KAGARI_FACE_LOCK.md).
