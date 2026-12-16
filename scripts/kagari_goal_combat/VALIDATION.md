# Kagari Goal / basic motion — technical and visual verdict

**Asset Lab preview — not release-ready.** Eight motions and equipment staging
work in Blender 5.0.1 and Godot 4.7.2. Visual likeness is improved, but ~90/100
and all-clothes clearance are not met. No production integration or merge.

## Exact candidate and review path
- Verified Asset Lab starting main: 1e17d888ed93944d8e196b78a67880bbae9087a2.
- Frozen V1.2 source provenance: 51bb0667b881fb907fd9c5ee664f5f9bf0989aac.
- Candidate F BLEND SHA-256: f793c3642d7256aa4ec8d68ad15c787c0685778c3fba3f5c029ed629d6e3882c
- Candidate F GLB SHA-256: b7d4bb6a8b01af59a7604bb022651b90f05011986d324450b5c489a01f78b627
- Matching motion.json SHA-256: 89775c20f861358866b77f143cbe48ae94f497e784c3a3b53e8d3bcb329bca33
- Earlier experiments A–E were not accepted. F includes cloth corrections in
  eight new actions only. No old base body action was retimed or replaced.

## Visual reading (descriptive artist estimate, no image-match metric)

| Category | F | Improvement and remaining gap |
| --- | ---: | --- |
| Silhouette | 24/30 | Shorter forward hood brim and more open brow; standing mantle still broad/cap-like compared with the asymmetric tapered drawing. |
| Upper costume | 20/25 | Warmer separate bodice/shank material, toned wraps, preserved aged hardware; collar remains more fabric-bulky, belt/pouch and boot strata simpler. |
| Identity | 13/15 | Existing face/hair unchanged; fringe visibility improved, but eye, jaw, expression and fine hair treatment still differ from the concept. |
| Cloak | 14/20 | Long cloak contact gate passes at tested motion samples and Sprint hem has a deeper lateral fall; running mid/lower volume is still visibly shallower than the supplied study. |
| Game readability | 9/10 | Distinct attack lines, prop positions and planted kick support visible in the scratch camera; real dark-arena readability unverified. |
| **Total** | **80/100** | Directional estimate, not owner acceptance; **~90 target not met**. |

The before and after model views use the same neutral studio framing, light and
body poses. Reference panels are illustrative; no pixel-overlap score or copied
pose is implied. Art images remain authoritative for visual review.

## Animation checks

- All added clips are non-looping and sampled on the 30Hz grid. Blender project
  stays at the canonical 24 fps so all old elapsed timings remain untouched.
- Exact GLB: 65 joints and unchanged skin/rest/inverse binds; all 45 original
  animation descriptors and the BIN byte prefix match frozen V1.2. Each new clip
  has 198 channels: 195 canonical joint TRS lanes, long-cloak weights, shoulder
  weights and upper-sleeve corrective weights. The latter two have zero defaults.
- Diagonal tip displacement from anticipation peak to follow-through, character
  space +X=left and +Y=up: LR ΔX −1.708 m / ΔY −1.219 m; RL ΔX +1.765 m /
  ΔY −1.193 m; rising ΔY +1.862 m. Opposite diagonals were separately authored.
- Lead/rear punches are named timing derivatives of canonical UAL Jab and Cross;
  the original clips are retained. Kicks have authored phases and stationary
  reference support-foot bone targets, not root-motion combat. Actual aim is
  preview-only; no arrow physics, hitboxes, or target contact.
- Blender 5 clean exact-GLB import: 53 body tracks and corresponding cape
  tracks, and all eight new action durations match. Existing clip durations
  remain original. New cloth morph animations are authored for the new clips.
- Dense Blender 568/568 new motion half-frames: no long-cloak intersections with
  the seven monitored rendered surfaces, and no nonadjacent cloak self-pairs.
  All eight checkable motions were played; exact long-cape QA is not a statement
  about every other garment or continuous-time collision.
- Short mantle vs upper sleeve remains **PARTIAL / FAIL for clear-all**. Targeted
  action-only morphs cut per-frame shoulder-related triangle intersection counts
  from 35,784 (C) to 7,086 (F), and frames with a witness from 288/288 to 202/288.
  Some triangle overlap is at the tucked mantle rim and hidden from a given shot;
  real shoulder edge poke-through existed in C and some edge conflict remains.
  Main proof plus 48 opposite-angle Godot frames show actual rendered garments,
  not an inference from proximity alone. Counts are not areas or pixel coverage.
- Preview weapon centerlines only (no swept volume): 0 character intersections
  in 98 sword samples. At 39 bow phases, 29 base-skin hits are all within the
  expected wrist/hand zones at nock/riser and outside the head witness region.
  This is not a full bow/string or glove-volume collision test.
- Real execution was Linux, X11 OpenGL Compatibility / Mesa llvmpipe. Camera
  capture at 30 fps confirms playback, not throughput or production FPS.
  The Windows keyboard, target GPU/VRAM timing, and full ASH game integration
  were **NOT RUN**.

See the bundled receipts, stills, and Godot captures for full observations.

## Frozen regression evidence

- Exact F model: 45 canonical clips, 1,754 matched evaluated poses; zero
  actual long-cape/body witnesses after excluding intentional attachment mantle/collar overlap.
- Godot: 384 decoded 1920×1080 viewport frames at 30 fps (12.8 s),
  plus 48 actual opposite-angle proof frames, across all 8 actions.
- Maximum Godot artist-reference difference: wrist/ankle 2.08 µm, prop grip 1.18 µm,
  sword axis 0.00005758°. This tests pose/prop agreement against the Blender transforms,
  not a numerical gameplay or strength/performance claim.

- GLB validation: no errors; 22 meshes, 39,391 triangles, 47 material entries
  (the binary retains original resources for its byte lock, including superseded
  descriptors), 76,531,608 bytes. This is not a target-hardware size/VRAM waiver.
