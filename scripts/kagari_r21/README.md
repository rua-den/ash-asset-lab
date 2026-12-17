# Kagari R21 • rebuild the neutral mouth, not just its texture

Open `godot_scratch/project.godot` on
`work/kagari-viewport-face-review` in Godot 4.7.2 and press **F5**.
No CMD, ZIP, manual model build or external asset picker.
Original 1920×1080 viewer and Motion Studio controls remain.
The B baseline on main and production ASH were not changed.

## View the actual R19 and R21 exports beside the Goal

- [Front](../../reports/kagari_r21/front.jpg) ·
  [¾](../../reports/kagari_r21/left3.jpg) ·
  [Profile](../../reports/kagari_r21/profile.jpg) ·
  [Full figure](../../reports/kagari_r21/full.jpg).
- [Sprint, landing, rising slash and bow](../../reports/kagari_r21/motion.jpg)
  (R19 top, R21 bottom). Blender is used for inspecting face/skin and
  does not render the separate Godot weapon props in this board.
- [Godot Motion Studio](../../reports/kagari_r21/godot.jpg) ·
  [Goal V1.2 owner illustrations](../../docs/art/characters/kagari/reference-v1.2/).

R19 still had two overlapping lips and a distorted gap. R21 replaces
that folded region with a physically closed neutral mouth, a curved
shallow lip closure, and actual upper/lower lip volume. It did not
change cheeks beyond the local transition, the nose, wide face
proportions, or clothing. Two separately reviewed texture trials
softened the old tint but added a second misleading line along the
top lip. Neither treatment is shipped.

**Visual estimates**, not measured percentages or approval: front
~90%, ¾ ~91%, full figure remains ~91%. The upper lip tint edge is
still softer and wider than the Goal; the nose/philtrum transition,
more rounded lower-cheek shape and remaining body differences
still need work. This is a verified incremental checkpoint, not 99%.

## Evidence and limits

- [Scoped pack receipt](../../reports/kagari_r21/rig-lock.json) and
  [independent runtime stream parity](../../reports/kagari_r21/stream-parity.json):
  9,182 exterior triangles untouched, 1,288 local triangles (including
  the hidden folded cavity) replaced by 1,712, 60 unchanged rim edges,
  same original material/draw, five UV sets and three color sets.
  69,966 total triangles (+424), 65 joints, 53 animations,
  13 morphs elsewhere and 41 original image payloads.
  Two original face joints (Head and neck) still drive this region;
  the baseline did not ship jaw/phoneme animation and none is added.
- [MCP motion/contact summary](../../reports/kagari_r21/contacts.json)
  and [R19 baseline](../../reports/kagari_r21/trace-r19.json) /
  [R21 exact](../../reports/kagari_r21/trace-r21.json): rest + 658
  poses. Local self-overlap pair instances in the scoped patch
  66,050→0 (45→0 at rest); zero patch-to-retained-face pairs. No
  new external contact states with hair, hood, collar, brows, eyes,
  gloves or wraps. Wrap counts total 580→410, but an existing overlap
  at rising slash frame 17 has 18→24 triangle pairs. [Same-angle
  visible check](../../reports/kagari_r21/kgr_slash_rising_v1.jpg)
  finds the same arm pass in front of the face, without a new obvious
  jump or outline defect. Counts are not penetration depth.
- [MCP visualization and replay log](../../reports/kagari_r21/replay.txt).
- [Motion aperture and roll receipt](../../reports/kagari_r21/aperture.txt).
  A roll triangle appears edge-on briefly in frontal projection,
  but its 3D area stays positive and normal orientation is retained.
  [Same-angle roll](../../reports/kagari_r21/roll.jpg).
- [Independent exact 4.7.2 runtime test](../../reports/kagari_r21/independent.md)
  and [raw engine verification](../../reports/kagari_r21/independent-godot.txt).
  Cold X11 Linux F5-equivalent and Studio reconstruct the exact
  GLB and pass 53 animation/8 Studio checks. This is not a physical
  Windows test or FPS benchmark.

## Authorship and reproducibility

Astra 6.3 Extra High face, integration and independent QA. All
model edits were made in live, visible Blender 4.3.2 using Blender
MCP 2.6.7. [Plan](PLAN.md). [Authoring](author.py) is separately
replayable on a new empty Blender MCP scene; it is **not** required
to view the asset. [Replay](replay.py) takes the exact R19 runtime
from [checkpoint 666ac1f](https://github.com/rua-den/ash-asset-lab/commit/666ac1fe9ade75ce274f34cf517af55d5e1c6b65),
the folder containing these scripts, and the new native GLB path.

```sh
python -I marked_transfer.py R19.glb R21-native.glb patch-mask.json R21.glb
```

Expected native SHA-256:
`a843c962c118ee601aedf2f4d02b6122d630e65951a67e363ce77a816d8a9f6e`.
Expected packed/godot-rebuilt SHA-256:
`cea5dfcf3879be76942a227b727bec6e9966763138ae22843ae68496c2350134`.
The packer repackages the authored, reviewed local patch; it does
not synthesize the shape. The native material marker identifies the
patch across export and is removed by using the original shader
and draw. A clean MCP replay produced the same native and packed bytes.

For the read-only motion check, run `qa_motion.py` as an MCP
callback on each exact GLB import. Provide `patch_locator` pointing
at the packer output `.patch-locator.json`, `phase='old'` or
`'new'`, and `trace_path` for the result. `compare_trace.py`
deliberately flags any increased count as a finding, even when it
was isolated and then evaluated visually as described above.
