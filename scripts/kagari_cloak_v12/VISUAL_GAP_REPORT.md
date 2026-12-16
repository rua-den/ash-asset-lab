# Kagari cloak V1.2 • baseline visual gap analysis

Baseline is exact preserved front-pass commit
b5890ed26f4db6ed1ef7af6140d87c7e1c16af96. Its local BLEND digest is
d6720a53f0f3dde1e8063d139447fcb51a7b5f02f56547a414f226e95849ba21 and GLB
678f5e4bd65c28c9bcd81bd91567a04a3d518d263421406946737888d66cb684.
The V1.2 working source continues the existing isolated cloak branch by
fast-forward only. Older V1.1 is still retained at exact fbb60ee7; main unaffected.

Reference review: complete owner package Kagari_Astra_Reference_V1_2(1).zip;
SHA-256 24bae36738e7e101a526b60fb9696b349fbe7e53adb945302cd9eaf2f3546cab.
All entries passed CRC. All eleven sheets and the manifest were inspected
before changing the model. Do not use reference poses as a locomotion sequence.
Where newer heads, embroidery, folds and hardware vary, original Goal V1
overrides those items. No source reference images are copied into Git.

Comparisons below use the exact baseline with eight matched Blender 5.0.1
1920×1080 orthographic cameras, fixed scale/height, neutral ground/light,
no motion blur/DoF. The source concept is not under the same real light.

| View | Standing / running gap against corresponding owner study |
| --- | --- |
| Front 000° | Long-cloak cloth peeks beside the hips too late and sits nearer the front legs; standing reference reads as one slightly wider enclosing drape. Running front reference needs distinct softly rounded wings, not wings grown by scale. |
| Front left 045° | Under the arm, transition darkens correctly but the bulge is too abrupt and the hem return too narrow to read. In run, reference shows depth of the inner bowl and staggered fold peaks. |
| Left 090° | Upper cape silhouette bows out early then pinches at the bust/waist and goes almost straight below; reference follows back more closely and then opens progressively. Side boot cuff and lower gully need separating. Running side is too ribbon-like with the high heel farther from the hem than the reference estimate. |
| Rear left 135° | Torso and upper train stay layered but vertical folds are largely soft and uniform; silhouette and apparent dimensionality flatten. Running rear wants directional fold valleys and a heavier hanging lower zone. |
| Back 180° | Cape-to-yoke relationship and relative emblem placement preserved. Upper section pinches; the sides taper into an almost triangular smooth fall. Reference shows multiple spaced, independent broad folds and a rounded dark return. Emblem looks too bright against fabric with low base variation. |
| Rear right 225° | Back lighting reveals underarm gap and mid-back bulge more strongly than opposite view. Asymmetric corrections must not expose the attachment, intersect pouch or erase fold depth. |
| Right 270° | Opposite boot-side overlap risk is obscured in a single still. Both boot cuffs/heels must be checked on actual evaluated frames. Reference has a visibly folded inside at rest and in run, currently paper-thin at close range. |
| Front right 315° | Interior is currently an untinted view of the same two-sided surface; add a real folded lip on the hem only rather than full near-coincident duplicate lining, which would reintroduce R1 flicker. |

Geometry baseline: cape 1,333 vertices / 1,260 quads (2,520 triangles), one
double-sided sheet, existing 43×31 lattice, 65-joint locked rig, 45 body clips.
Standing length about 1.120 m vertically / 29.2% down the boot shaft at rear
minimum; lateral lower endpoints 1.2–4.7 cm below the rest cuff. Width about
0.692 m. Those lengths meet estimated target and are constraints, not defects
to move arbitrarily. Baseline fast-run width ratio ~1.473×, but a wide hem
does not by itself deliver the visible hanging side bowl.

## Confirmed residual intersections versus the locked baseline

World-space evaluated BVH localization reproduces 39 affected poses. At the
worst Death01 frame 29, right-side garment hits the sleeve/outfit over
lattice u=0.76…1.0, t=0…0.10. Same upper-side attachment family occurs on
Pistol_Reload 9–13 (worst f12, u=0.38…1.0 / t=0…0.20). PickUp_Table has a
separate near-side forearm wrap hit at f7 (u=−0.76…−0.62 / t=.23… .27).
These are not heel clipping, pixel speculation, a missing material, or
intentional under-mantle overlap. Keep the joint hierarchy and protected
geometry; fit bounded cloak-only corrections and recheck whole sets. Existing
Jog/Sprint have no evaluated body intersections but the deeper V1.1 shared
run-morph prototype reintroduced four Jog heel overlap frames. Therefore
separate the fast lower-fold effect from the clearance-critical jog effect.

## Locked non-cloak differences (report only)

Face fidelity/lighting, hood opening, collar roll volume, wrap lightness and
drape profile, clasps, fabric seams and belt hardware remain different from
some angles of the concept. Preserve the recent front material refinement
and all existing geometry/materials outside K_Cape. Any source clearances
lost after the edits invalidate the fitting attempt. Asset scale remains locked.
