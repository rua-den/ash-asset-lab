# Front garment verification

**Review candidate, not an exact Goal match.** The main garment is closer and the
shape/presentation differences below remain. No merge or production import.

| Identity | SHA |
| --- | --- |
| Baseline source | fbb60ee72aa50a4201fd947f7e1f6b0feb9fc8f0 |
| Baseline BLEND | fd3b7840bf996baf58e45e848483d31f516bfc903d34633c8d52a56af3a8f55e |
| Baseline GLB | a3c68efc9082aecf44a45ad9de55cb4bf6c965d7093cfa93c12105954f2c0c96 |
| Candidate BLEND | d6720a53f0f3dde1e8063d139447fcb51a7b5f02f56547a414f226e95849ba21 |
| Candidate GLB | 678f5e4bd65c28c9bcd81bd91567a04a3d518d263421406946737888d66cb684 |

- Deep burgundy applied locally to existing hood, outer scarf and yoke fabric;
  narrower-looking, subdued bound seams keep the mantle silhouette unchanged.
  Three distinct charcoal dyes, altered roughness, and an authored weave leave
  tailoring legible without an overall regrade.
- Existing crossing cords use matte rust-brown thread rather than metallic gold.
  The cords route **220 existing triangles** to this new finish while the **100
  original stud triangles** retain the hardware material. No vertex, silhouette,
  skin, or original pose data changes. Matched baseline/candidate renders are
  direct Blender 5.0.1 captures with identical camera, pose, shader exposure,
  studio light, and sample count, then cropped to form the comparison.
- Fixed sample patches in those renders, median sRGB 8-bit (direction only, not
  grading to the concept): hood crown **180/100/111 → 149/75/86**; right front
  shoulder **125/43/57 → 105/39/52**; bodice **28/25/28 → 32/29/30**; long-cape
  control **39/7/13 → 39/7/13**.
- **PASS** Blender mesh/weights/transforms/rig/body action and cloak morph/appearance
  fingerprint; exhaustively checked each changed polygon’s old/new material tag.
  Six new texture images packed in the editable file.
- **PASS** GLB embedded structural validation and original binary prefix locked,
  including unchanged geometry accessors and 65 joints / 45 body clips. Reused
  byte-identical embedded resources. Six new textures; output about 35 MiB as
  a separate rather than in-place asset.
- **PASS** Godot 4.7.2 headless exact-GLB import verified 10 garment/control
  mesh material routes (including unchanged cape, wraps, belt) and four 10-cycle
  original animation playback tests at 1× / 0.25×. No production test or graphical
  Godot view for this candidate.
- **Still different / locked**: hood opening, shadow around the face, neck/collar
  volume, brighter cream wrap shapes, and positions/profile of the existing
  clasps and belt. Even adjusted hood cloth still reads brighter than in the
  concept under its different lighting. Remaking those shapes or hardware
  was explicitly out of scope. The unchanged cloak retains the three flagged
  V1.1 issues (Death01, Pistol_Reload and PickUp_Table); this material pass
  neither fixes nor adds geometry intersections.
