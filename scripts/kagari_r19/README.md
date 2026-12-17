# Kagari R19 • softer cheeks and a more relaxed profile

Open `godot_scratch/project.godot` on
`work/kagari-viewport-face-review` and press **F5**. No setup,
manual build, CMD, ZIP or download from outside the repo.
The shared viewer remains 1920×1080. The approved B baseline on
main and production ASH are unchanged. This is draft #9.

## R18 | R19 | Goal V1.2

- [Front](../../reports/kagari_r19/front.jpg) ·
  [¾](../../reports/kagari_r19/left3.jpg) ·
  [Profile](../../reports/kagari_r19/profile.jpg) ·
  [Full figure](../../reports/kagari_r19/full.jpg).
- [Independent color review](../../reports/kagari_r19/independent-color.jpg) ·
  [Clay control](../../reports/kagari_r19/independent-clay.jpg) ·
  [Opposite/alternate views](../../reports/kagari_r19/independent-supplemental.jpg).
- [Matched frame samples](../../reports/kagari_r19/motion.jpg) are
  for face inspection: sprint, landing, rising slash and bow, in
  that order. R18 is the top row. Blender does not render the
  separate Godot weapon props in these face studies.
- [Exact view log](../../reports/kagari_r19/visual.txt).
  Model renders use fixed camera, framing and lights. Goal art is
  an illustration with its own pose and camera, not metric ground truth.
  [Owner reference pack](../../docs/art/characters/kagari/reference-v1.2/).

D4 redistributes the forward cheek volume and relaxes the *outer*
lip without pushing out the jaw. F removes the hardest lateral pad
on the nose tip that read as a hook in profile. The upper-lip shelf
projects less; the trough under the lip is shallower. The central
closure line, eye height, eye shape, chin, hair, costume and the
R18 palette are retained.

**Art estimates, recalibrated after owner feedback:** ~89% front,
~90% ¾ and ~91% full figure. The starting assessment on this scale
was ~86% / ~85% / ~90–91%. These are qualitative, not measurements
and not 99%. Goal still has a flatter resting lip closure, more
natural lash/hair shapes and a fuller lower-cheek transition.
The chin and whole head were deliberately not scaled. The lower
thigh strap placement and rear cape color remain previous residuals;
those areas were not touched.

[Mesh depth probes in mm](../../reports/kagari_r19/depth-probes.json)
are not percentages: cheek +2.218 each at x ±41 mm, lower-cheek
+0.54–0.58 at x ±43 mm, old alar bump −3.058 at x ±10 mm, under-lip
+1.059 at the central probe. Central closure and chin probes zero.
The nonzero values describe change in the model, not error versus art.

## Why this version

The first cheek directions either added hair contacts or created
new visible cheek folds, including D3 with green numerical tests.
B and E gave more movement to the actual oral seam but introduced
new moving contact pairs; both were rejected. A texture-only
attempt did not fix that geometry and is not part of the package.
D4 + F gave the best clean front/¾/profile read across the
independent clay and material tests. See the [phase plan](PLAN.md).

## Regression results

- [Independent anatomy receipt](../../reports/kagari_r19/anatomy.txt).
  658 matched poses. Exact cross-face contact pairs (4,230 ROI
  triangles), mouth (1,251), nose (1,632), 118 lash probes and
  neutral aperture are identical to R18. [Cross trace](../../reports/kagari_r19/trace-face-contacts.json)
  and [mouth trace](../../reports/kagari_r19/trace-oral-motion.json).
  The oral baseline is not empty (45 rest contacts); the nasal
  trace stays at zero. Face-to-hair, hood, collar, lashes and eyes
  all retain the same watched pairs.
- [Rig lock](../../reports/kagari_r19/rig-lock.json),
  [indexed geometry](../../reports/kagari_r19/geometry.json),
  [scoped invariants](../../reports/kagari_r19/invariants.json) and
  [decoded atlas checks](../../reports/kagari_r19/atlas.json).
  65 joints, 53 clips, 13 morphs, weights, UVs, textures and all
  indices unchanged. The only changed streams are the selected
  skin positions/normals. No new degenerate triangles or local
  inversions. File size is unchanged at 102,406,632 bytes.
- [Motion contact report](../../reports/kagari_r19/motion-contact.json)
  separates newly contacting poses from changed counts. Numeric
  wrap/skin pairs in existing overlap differed at seven slash
  frames; no new pose/pair states. See the [−40°](../../reports/kagari_r19/wrap-40.jpg)
  and [+50°](../../reports/kagari_r19/wrap50.jpg) close-ups, R18 over
  R19. The forearm already crosses the face in these clips; this
  revision does not repair the animation. No obvious new pop or
  silhouette break was visible in the 28 matched close-ups. Counts
  are not penetration depths or a global collision verdict.
- [Godot runtime log](../../reports/kagari_r19/runtime.txt) and
  [Motion Studio](../../reports/kagari_r19/godot.jpg). Linux/X11,
  Godot 4.8: F5 rebuilt the same GLB, 53 clips and 8/8 control
  checks. CI/Linux evidence is not Windows FPS or a physical
  Windows playtest.

## Authorship and exact replay

**Astra 6.3 Extra High** face sculpt, integration and independent
art/QA lanes. The edits in [sculpt.py](sculpt.py) then [nose.py](nose.py)
were made in interactive Blender 4.3.2 via actual Blender MCP 2.6.7.
Read-only numerical checks may run outside the GUI. The packer
copies only those authored rows. It does not sculpt or adjust poses.

Optional developer audit, **not** required by F5: in a fresh empty
MCP Blender session run [replay.py](replay.py) then call
`replay(R18_FILE, THIS_FOLDER, NEW_NATIVE_GLB)`. R18 is the runtime
GLB with SHA-256
`ffe9cdd81094b77028d682f0830402d69a82cc49924fed79c874b3da4eb1f28f`,
recoverable from [its exact Git checkpoint](https://github.com/rua-den/ash-asset-lab/commit/be708a4bf4f01f7f90574542b561cf213c80ddc9).

```sh
python -I transfer.py R18.glb R19-native.glb R19.glb
python -I geometry.py R18.glb R19.glb geometry.json
python -I invariants.py R18.glb R19.glb invariants.json
python -IB atlas.py R18.glb R19.glb atlas.json
python -I landmarks.py R18.glb R19.glb depth-probes.json
```

Expected R19 SHA-256:
`8c9cd725af1ac41b6edcef10c45b368713710253c8e9d05358fe93e7a924921e`.
[Cold Blender replay and Godot reconstruction](../../reports/kagari_r19/runtime.txt)
were compared byte-for-byte with that candidate.

For anatomical traces, execute the `qa_*.py` callbacks via MCP on
two separate neutral imports in a clean working directory. Name
the source scene `R18b_runtime` so the indexed reference caches
are created once. Run mouth/nasal `exact` before `motion`;
do not re-save the original model. The scripts may leave the
temporary scene in rest mode, so use disposable imports.
