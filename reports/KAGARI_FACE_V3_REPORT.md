# Kagari V3 face reconstruction

**Owner selection pending.** A, B and C are separate editable characters on the same Kagari body and rig. B is the GOAL-directed study. Its eye aperture, fringe clumps and face shape still differ from the illustration. The GOAL remains canonical until the owner selects a candidate.

![GOAL, rejected V2, and the three new faces](kagari_face_v3_evidence/02-facial-identity.jpg)

## Anatomy source selection

Compared the rejected V2 face, the MakeHuman neutral and adult bases, a ready-made static import, and the customized B clay study under the same studio camera. The old `feat/kagari-polish` handoff recorded topology-preserving face displacement, then `feat/kagari-goal-model-v1` used localized lid and face edits and retained the Quaternius face. Both established the limits of that topology for this character.

| Approach | Evidence and decision |
| --- | --- |
| A · Parametric head | Official MakeHuman hm08 with adult facial controls. It supplies connected mouth, nostril and eyelid loops, UVs and reshaping targets for cheeks, lips, chin, jaw and nose. Selected as the anatomical source. |
| B · Ready-made head | Imported and rendered the CC0 UMRAM-Bilkent static patient model. Its male stylized anatomy, large features and low-information eyelids were unsuitable. The evaluated Kontur source lacked an explicit mesh license in the examined upstream material. |
| C · Blender reconstruction | Customized the licensed MakeHuman head with three editable geometric recipes, then fitted the neck and rebuilt eyes, brows, hair and materials. A fresh primitive-built face offered less anatomical fidelity and faster iteration came from the verified loops. |

[Board 01 · Actual source renders](kagari_face_v3_evidence/01-base-selection.jpg) · [Source and license manifest](../input/kagari_v3_head/PROVENANCE.md)

## Reference and face candidates

The front landmarks were traced on the GOAL turnaround crop and normalized by outer eye-corner span, with the midpoint between the inner corners as origin. Hair and hood obscure the skull, so the crown marker describes the visible envelope. Profile anatomy is interpreted from the available profile glimpse and the front features. The unlit albedo, clay, and shaded evidence have the same viewpoint definitions and soft studio lighting where applicable.

| Candidate | Geometry and expression |
| --- | --- |
| A · Natural feminine | Rounder lower face, wider mouth, fuller jaw and cheeks, and a short rounded chin. |
| B · GOAL-directed Kagari | Oval taper, narrower nasal base, shorter chin, lower outer lids, smaller mouth with a more shaped upper lip and fuller lower lip. |
| C · Cinematic dark fantasy | Higher cheek definition, longer nose and chin, and a wider upper mouth. |

The first visual gate contained no hair, hood or costume and shows the true lid, nose, cheek and lip geometry. The largest differences are visible around the cheeks and jaw in front and three-quarter views and at the nose and chin in profile. All three neutral-pose clay files are recoverable in the delivery.

[Facial landmarks](kagari_face_v3_evidence/09-face-landmarks.jpg) · [Landmark coordinates](kagari_face_v3_evidence/face_landmarks.json) · [Board 03 · Both profiles](kagari_face_v3_evidence/03-side-profile.jpg) · [Board 04 · Five clay views](kagari_face_v3_evidence/04-clay-anatomy.jpg)

## Hair, eyes, skin and neck

The old head, eyebrows and eyes were removed. The separate replacement head uses existing Head and neck bones with the weight transition fitted to the old neck surface below the collar. A short overlapping seam remains at the hidden join. The production mesh reduces the back and scalp first while protecting the visible orbital, cheek and mouth vertices. Full-resolution head meshes are in the authoring files. Each candidate has geometric hair clumps with rounded cross-sections, a close scalp shell, asymmetric ends, a fine brown brow base and separate brow fibers. The actual hair still has visible grouped clumps and a small scalp reveal near the front opening in some angles.

New eyeballs have a textured brown iris and forward orientation fitted to the new orbital geometry. There is no inherited eye or facial albedo. The skin system bakes lighting-free 768 px UV albedo, pore normals and roughness. Pigment variation is limited to the cheeks, nasal area, lips and lids. AO and painted shadows are omitted from the albedo. The head tone was visually matched to the visible body. Hand and costume materials come from V2. The corrective pass removed a bright angular artifact near the mouth that arose when reducing the facial loops.

[Board 05 · Hair and skin](kagari_face_v3_evidence/05-hair-and-skin.jpg) · [Board 06 · Full integration](kagari_face_v3_evidence/06-full-integration.jpg) · [Skin component diagnostics](kagari_face_v3_evidence/08-skin-diagnostics.jpg)

## Runtime and geometry

| Metric | A | B | C |
| --- | ---: | ---: | ---: |
| Triangles, full exported GLB | 39,870 | 39,870 | 39,869 |
| Runtime head triangles | 5,611 | 5,611 | 5,610 |
| Authoring head triangles | 8,620 | 8,620 | 8,600 |
| Eye and brow triangles | 1,920 | 1,920 | 1,920 |
| Hair triangles | 3,126 | 3,126 | 3,126 |
| GLB size, bytes | 16,957,420 | 16,956,944 | 16,957,112 |
| GLB primitives / embedded images | 42 / 30 | 42 / 30 | 42 / 30 |
| Rig joints / clips / transform channels | 65 / 45 / 8,775 | 65 / 45 / 8,775 | 65 / 45 / 8,775 |

The unchanged 65-joint rest signature is `6e53bebe07e22df6bc5a948899d693b013091a355fe128c87f8deebb40ed244d`. The independent rig validator measured 0.0000012 m maximum rest-position delta against the original source. Animation sample bytes match V2 across all 8,775 channels, including root motion. The 16 frozen costume mesh buffers and material assignments match V2. The runtime budget is 40,000 triangles. A full mip chain for all images would occupy approximately 83.33 MiB as uncompressed RGBA8. Production Forward+ and the target RTX A1000 Mobile 4 GB remain unmeasured.

All three GLBs passed the existing quality gate, the independent GLB and rig validators, and the V3 Godot material-slot checks. Blender sampled 514 poses across 45 clips per candidate. The final hood–hair audit found zero triangle contact pairs in those samples. The inherited tunic clipping metric stayed at 1.75%. The V2 pouch contact in extreme poses remains, with a 51.28% peak against the same body proxy. That proxy still contains the historical head. Its face and eye penetration values reflect the comparison with that older geometry and are separate from the rendered seating review.

Godot 4.7.2 loaded A, B and C in the ASH Training arena at revision `a52334c945ce20f3d21f63dfc77f028a331fdbb7`. The live camera was orthographic size 16.5, yaw 45°, pitch −52°, at 960 × 540. The harness bound the weapon at `hand_r` and captured the candidate installed in memory. The ASH checkout stayed clean. The Asset Lab used the same exports for idle, jog, roll, sword attack, spell, hit and death frames. The lab ran alongside Blender and Godot capture processes. Its software-rendered timings in the evidence are unsuitable for an isolated performance comparison.

[Board 07 · Gameplay distance](kagari_face_v3_evidence/07-godot-gameplay.jpg) · [Representative Godot animations](kagari_face_v3_evidence/07b-godot-deformation.jpg) · [Technical evidence](kagari_face_v3_evidence/validation.json)

## Rebuild and handoff

Use the V2 Blender output from V2 commit `b3cd801` or its packaged source as the baseline. V3 reads the original head topology from the pinned CC0 input directory and writes three authoring Blender files, three optimized Blender files, standalone facial maps, GLBs and build metrics. No game checkout change is required.

```sh
blender -b --factory-startup -P scripts/kagari/build_face_v3.py -- \
  --baseline /path/to/kagari_v2.blend --out /path/to/v3
python -I scripts/kagari/compare_face_v3_glb.py \
  /path/to/kagari_v2.glb /path/to/v3/kagari_v3_b.glb /path/to/comparison.json
```

[Updated handoff](../docs/KAGARI_CODEX_HANDOFF.md) · [Pending owner approval](../docs/art/characters/kagari/KAGARI_FACE_LOCK.md)
