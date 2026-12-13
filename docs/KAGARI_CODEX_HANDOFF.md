# Kagari — local Codex handoff

> **Historical.** Written before V1 was merged to `main`; the branch and tasks below are done or superseded. Current state: `reports/KAGARI_GOAL_IMPLEMENTATION.md` and `AGENTS.md`.

Branch: `feat/kagari-goal-model-v1`. Read AGENTS.md and docs/PHASE_2_PLAN.md. Do not merge main, edit the ASH game repository, install dependencies, or use paid APIs.

## Implemented, not yet runtime-verified

- Four disconnected tunic flaps, same existing mesh object name and skeleton, thigh-driven hem weights. Candidate, not a proven clipping fix.
- Audit up to 12 unique integer frames per animation; reports worst frame per object and clip.
- Fail-fast runner and candidate quality gate with nine synthetic unit tests. The gate is not Gold Master approval.

## Run locally

```powershell
git switch feat/kagari-goal-model-v1
git pull --ff-only origin feat/kagari-goal-model-v1
python -I scripts/kagari/test_quality_gate.py
.\scripts\kagari\run_all.ps1
```

Before running the runner, preserve any existing baseline artifacts outside its output directory; the runner clears stale deliverables. If the gate fails, inspect output/kagari_goal_v1/kagari_goal_v1_quality_gate.json and the audit/rig JSON. Known missing original textures may cause an expected failure. Do not disable gates to force a pass.

## Tasks in order

1. Reproduce baseline at commit 00ee581 in a separate worktree and re-audit using the same new sampling configuration; preserve both artifact sets. Compare exact clip/frame metrics, not the old six-frame aggregate alone.
2. Inspect split panels in idle, roll, crouch, sit, run and sword attacks. Tune slit, clearances and weight transition only if evidence warrants. Check panel-to-panel and outfit intersections visually, not just the body proxy. No skeleton or clip changes.
3. Resolve missing inherited textures with licensed originals or documented intentional fallbacks; check texture references after reopening and export. Keep provenance.
4. Run independent GLB and rig checks, review actual gameplay-scale Godot renders and uncapped benchmark. Keep technical, visual and runtime approvals separate.
5. Update reports/KAGARI_GOAL_IMPLEMENTATION.md with exact candidate SHA, measured results, artifacts, unresolved issues and comparison images. Commit changes to the feature branch only.

## Verification limitations

The connector commits were read back, but Blender, Godot, PowerShell and the Python test suite have not been executed against the actual local assets. The 5% tunic gate is provisional. Nearest-normal penetration is heuristic; it does not detect every collision or guarantee visual quality. The higher sampling density changes comparability with the original report. No Gold Master status until local evidence and owner visual review exist.
