# Kagari R19 • face recovery plan

**Scope:** continue Asset Lab draft #9, not production ASH or main. Keep
the history with R17 and exact R18, 65 joints, 53 clips, outfit, materials
outside the portrait, controls and resolution unchanged. Goal V1.2 is the
owner's art reference. All edits happen through the live Blender MCP tool
in separate interactive sessions. The file repacker may only transfer
scoped authored data into the stable runtime package. Never edit an
existing artist session or add another manual build step for F5.

| Phase | Work and evidence | Status |
|---|---|---|
| 1. Re-read | Confirm R17/R18 and Goal hashes; same camera on runtime imports; analyze front, ¾, profile and clay. Recalibrate earlier subjective rating after owner feedback. | Done |
| 2. Sculpt | Compare bounded fuller cheeks/less hollow midface first; test de-puckering separately. Keep original eye-to-chin, chin and nose-base landmarks, avoid whole-head resizing. Preserve adult identity and quiet expression. | Done |
| 3. Pigment | Separate geometry and color. As a control, remove normal texture on a scratch scene only. Keep any color correction subtle and do not edit the hands on the shared atlas. | Done |
| 4. Freeze | Select based on same angle/light and official Goal first, verify exact mesh indices, outside-face bytes, atlas coverage, skin and animated face contacts. Reject candidate on geometry regressions. | Verified for this draft checkpoint |
| 5. Validate and publish | Reproduce through clean Blender MCP and Godot F5, compare SHA-256, check motions and full-body silhouette, independent visual review. Push verified exact draft only; test clean fetch. | Verified for this draft checkpoint |

Do not compare images rendered at different zooms to score improvements.
Model front/¾/profile must use identical lights and cameras across drafts.
Reference illustrations differ in pose and field of view; report residual
landmarks normalized by pupil span with pick uncertainty, rather than
treating the illustration as ground truth 3D depth. Keep approximate
face and full-body scores separate. The older ~97% visual judgment
was superseded by owner feedback. 99% is the aspiration, not a grant
to claim that result without matching evidence.
