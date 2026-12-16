# Kagari V1.1 long cloak — candidate validation

**Partial / not ready to integrate.** Primary tested hero actions are contact-free
at evaluated poses, but library-wide no-contact and visual match to Study C
are not accepted. This is a separate Asset Lab candidate, not production ASH.

| Exact provenance | Identity |
| --- | --- |
| Locked R2 model source commit | f9411fb2693005991b6889575211f23a3c9db791 |
| Owner study commit / branch base | df671f8796c99946a3eafd266e8d7d08f705215f |
| R2 delivered BLEND SHA-256 | 91e900d506220a572b6b1af7ec3de065fcebbfe6a0669a11871951cd9f2edb07 |
| R2 delivered GLB SHA-256 | e288dc4c63bf32c91237f89f156eef7350faf00fcfa30fa0386d67236e4addb6 |
| V1.1 BLEND SHA-256 | fd3b7840bf996baf58e45e848483d31f516bfc903d34633c8d52a56af3a8f55e |
| V1.1 GLB SHA-256 | a3c68efc9082aecf44a45ad9de55cb4bf6c965d7093cfa93c12105954f2c0c96 |

The source candidate is this commit on the isolated fix/kagari-cloak-v1.1
branch. No model binaries were committed. Models and proof are separate.

## Root cause, geometry, rig and material

R2 had already removed coincident fabric layers; that old pinhole issue was not
reproduced. Residual defects came from the long-cloak upper edge being swept
through the backward arm and the hem crossing the high heel. No collision solver
was present. V1.1 reshapes only K_Cape: wider-spaced lengthwise folds, a curved
single hem, a 35 mm rear / 30 mm inward upper-edge turn, and bend ramps and heel
release pulses on existing cloak morphs. Legacy clearances only key AirLoad.
No edit to protected visual assets, any shared palette or texture, armature,
weights, body clips, names, durations, or inverse binds.

- **38,971 → 38,971 triangles, 65 → 65 joints, 45 → 45 clips.** Cloak:
  1,333 vertices, 1,260 quads / 2,520 triangles, 144 intentional perimeter edges
  on a single two-sided grid. No duplicates, degenerate triangles, zero or
  nonfinite normals, danger from nonadjacent self-intersection, leg influences,
  or new modifier; max two weights per vertex. UV, fabric, stitched rim and
  emblem are unchanged. Garment thickness is a material edge, not a second shell.
- Standing drop **1.104 → 1.120 m** (vertical); centerline **1.130 → 1.151 m**;
  side hems **1.2–4.7 cm** below cuff, rear **29.2%** down shaft (target 25–35%);
  standing width **79.6 → 69.2 cm**. No actual rest body/boot/wrap/pouch contact.
- Width **1.431× Jog / 1.473× Sprint** standing (1.4–1.6× target). Running side
  silhouette still looks too flat in places; the deeper-fold prototype failed
  4/46 Jog boot-contact samples and was rejected. The skin evaluates some
  centerline extension (**~4–15%** Jog / **~3–14%** Sprint); zero stretch is
  unverified even though the new run targets bend at original meridian length.

## 45-clip matched Blender geometry, 1,754 poses per model

Overlap counts use evaluated mesh triangle BVH. One count is a contact pose,
not a pixel artifact. Collar/mantle overlap where the cape is attached is
tracked separately; the table is long-cloak vs. actual boot/body/hand/wrap/pouch
surfaces, not another unrelated pair. Zero nonadjacent cloak self-pairs.
Turn Left/Right and standalone Dash are not present: **NOT RUN**.

| Clip | Samples | R2 contact poses | V1.1 contact poses | Worst remaining overlap by part |
| --- | ---: | ---: | ---: | --- |
| Death01 | 59 | 33 | 33 | K_Outfit f29 (29 pairs) |
| Fixing_Kneeling | 126 | 104 | 0 | — |
| Hit_Chest | 9 | 7 | 0 | — |
| Idle_Loop | 61 | 0 | 0 | — |
| Jog_Fwd_Loop | 46 | 25 | 0 | — |
| Jump_Loop | 61 | 61 | 0 | — |
| Jump_Start | 33 | 31 | 0 | — |
| PickUp_Table | 21 | 8 | 1 | K_Wraps f7 (10 pairs) |
| Pistol_Reload | 41 | 5 | 5 | K_Outfit f12 (86 pairs) |
| Punch_Cross | 25 | 25 | 0 | — |
| Punch_Jab | 22 | 22 | 0 | — |
| Roll | 37 | 5 | 0 | — |
| Roll_RM | 37 | 5 | 0 | — |
| Sprint_Loop | 33 | 0 | 0 | — |
| Sword_Attack | 38 | 10 | 0 | — |
| Sword_Attack_RM | 38 | 10 | 0 | — |
| Walk_Formal_Loop | 33 | 3 | 0 | — |
| Walk_Loop | 33 | 0 | 0 | — |

**All-clips no-contact: FAIL — Death01, PickUp_Table, Pistol_Reload.**
Check the legacy contacts from more than one camera; these geometric readings do
not establish that each is visible from the supplied camera. They are not waived.

Heel distance uses scanned source boot-heel vertices to triangles, not a
signed infinite-resolution surface measurement. At high jog heels, projected
side gaps are **6.55 cm L / 2.02 cm R** (frames 13 and 2); minima over the cycle
are **1.63 cm L / 8.73 cm R** in 3D. At high sprint heels, projected gaps are
**25.22 cm L / 32.98 cm R** (frames 10 and 2.5); minima **21.41 cm L / 37.66 cm R**
in 3D. No heel contacts in either sequence. Study C's estimated projection
target (~10 cm) is **not** met across both poses; actual clearance comes first.
With a detected legacy intersection, minimum library-wide clearance is zero.

## Exports, clean re-import, and evidence

- **PASS** Blender **5.0.1** clean GLB reimport: 65 joints, 45 body and 45 cloak
  tracks, six morph targets, skin bound to its original joints, 30 packed images.
- **PASS** exact GLB material/geometry/bind/track allowlist, embedded images,
  8,775 individual canonical joint TRS streams and original GLB binary prefix
  unchanged. Only long-cloak mesh and allowed weights channels are updated.
- **PASS** Godot **4.7.2** headless exact-GLB import and four sequential loop runs
  (10 consecutive cycles each for Jog and Sprint at 1× and 0.25×). Zero elapsed
  switch discontinuity in cloak coefficients at start/stop; inherited original
  thigh seam motion is byte unchanged.
- **PASS** 91/91 sampled Blender 0.417s-crossfade transition poses have no
  measured body or self-contact. This is an isolated preview, not game control.
- **PASS** 12 direct Blender stills including paired R2 / V1.1 comparison, and
  all three 1920×1080/24 fps Blender MP4s. 230 / 920 / 91 frames decoded.
  Realtime and slow video each replay 10 loops from sampled phases; independent
  Godot runtime really advanced repeatedly. Reference images were cropped only.
  Rendered source and exact candidate have identical visible scene, base and
  morph geometry, textures, preserved weights, and Idle/Jog/Sprint action data
  (fingerprint 1a398abfe93d5e0e09250d76c8b13afc1c893a56172d5fcc26f88e029adaeadd).
- **FAIL / pending owner look** complete Study C visual/heel-gap match.
- **NOT RUN** Godot graphical view of V1.1, ASH production integration, Windows
  hardware or physical playtest. No claim of release.

