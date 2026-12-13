# Phase 2 — Kagari Gold Master

Status: implementation in progress; no Gold Master approval.

Baseline: reports/KAGARI_GOAL_IMPLEMENTATION.md. Keep the existing feature branch; ASH game repository is read-only. No new dependencies or paid services.

## P0 — correctness

1. Reproduce baseline and retain audit JSON, GLB, nine renders and exact commit. Current report records 29,475 triangles, 65 joints, 45 clips, tunic penetration up to 32%, three missing inherited images.
2. Fix tunic panels by splitting left/right geometry and assigning leg-driven weights blended near the pelvis. Preserve original skeleton and animation channels. Compare against current baseline on identical sampled frames; inspect roll, crouch, sit, run, jog, sword and idle. Proposed gate: tunic <=5% penetration in every clip at 3 mm tolerance; no visible severe intersection. Increase sampling for critical clips. Nearest-normal metric is approximate, not proof of watertight collision.
3. Resolve missing textures using licensed original inputs or documented intentional fallback; do not fabricate provenance. Verify all referenced images after reopening blend and GLB export.
4. Enforce independent GLB/rig validators and audited outputs; verify nonzero exit on invalid input and no stale artifact acceptance. Add automated tests for gate logic before declaring pass.

## P1 — visual fidelity

Use original goal board, not a replacement concept. Improve mature face silhouette, swept hair, hood folds, boot shape and garment detail without changing original skeleton. Owner review of front/side/back/face and actual gameplay-scale renders is required. Keep palette locked; no unapproved emblem.

## P2 — Godot runtime

Scratch project only. Verify all 45 clips and materials; capture idle, locomotion, roll, attack and gameplay-scale video. Compare uncapped frame times under identical hardware and settings; report p50/p95 and FPS without treating vsync as performance ceiling.

## P3 — factory (after approval)

Extract reusable asset manifest, budget gates, batch runner and viewer. Local ComfyUI texture experiment optional only after hardware and path verification. No new software installation without approval.

## Proposed release gates

65 original joints with no hierarchy changes; 45 clips retained; no invalid targets; zero unweighted vertices; <=4 influences; <=40k triangles (target 30k); <=2048 texture dimensions; no unresolved image references; P0 clipping threshold; owner visual approval; reproducible runtime evidence. Record exceptions explicitly; no automatic approval.

## Parallel ownership

A: garment geometry and weights; B: audit and regression tooling; C: licensed textures and visual fidelity; D: scratch Godot runtime evidence. A/C coordinate shared mesh edits; B defines baseline before A changes geometry; D runs only on pinned candidate GLB. Integration owner reviews all diffs and evidence. Do not merge main under current AGENTS.md rules.
