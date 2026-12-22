# Ember & Rime Lab motion pilot: grip registration

**Scope:** Kane R4 JawPinned, the two V5/E props, and the original five-beat Lab preview from `39cf2b9`. This only corrects the two hand-to-hilt mounts. The camera, models/scales, stock finger poses, weapon motion keys, contact markers and 3.70-second timing remain unchanged. No game/main integration.

![Actual Godot before and after](grip-fit-before-after.jpg)

Only the contact-sheet review camera was framed closely. Within each pair it has the same zoom and hilt-relative offset. The preview's original front/oblique cameras remain unchanged.

## Cause and correction

The pilot used a point near the average of four finger roots and a cardinal basis instead of the separately authored left/right grips from *Kane JawPinned Ember/Rime Outward V4*, frame 10 (source SHA-256 `8e5a27de45a7a034367a4213ebabf5606b9b42f7863e3d3a3b56568ac0ad7fdd`). V5/E is a material revision that retained that static fit. Fifteen named rest finger landmarks for each hand matched the Godot rest coordinate system after registration, with less than 0.0004 mm maximum residual. Conversion strips the donor prop's scale and maps both bases into the pilot's normalized edge/tip frame: +X is the edge, +Y is along the blade, +Z completes the frame. Re-solve the hands with the measured mount, not by rotating the props after they have been attached.

| Hand | Old hand-local anchor in m | Measured anchor in m | Displacement | Blade-axis discrepancy |
|---|---|---|---:|---:|
| Ember, right | (-0.0051, 0.0992, 0.0020) | (-0.0297, 0.0853, 0.0000) | 28.36 mm | 13.33° |
| Rime, left | (0.0051, 0.0992, 0.0020) | (0.0297, 0.0853, 0.0000) | 28.36 mm | 13.66° |

## Independent checks

- Actual Godot 4.8 viewer controls: 15/15 (real Space/S/R/contact keys, frame steps and both cameras).
- Actual Godot 4.8 scene: 445 poses at 120 Hz. No edge-direction regression or measurable independent weapon spin; no weapon-to-weapon mesh overlap (9 exact BVH evaluations, 436 other pairs provably disjoint by conservative bounds). See [motion trace summary](grip-fit-motion.json) and [weapon clearance](grip-fit-clearance.json). Same authored keys; re-solving from the corrected wrist shifts evaluated tip positions by up to 27.21 mm along the timeline and 16.13 mm at the five contact markers.
- Physical wrap check: CPU-skinned visible glove triangles from Godot at frames 0, 17, 33, 50, 66, 86, 88.5 and 111. In ready, the share of **sampled hilt wrap vertices** within 3 mm of the glove changes Ember **42.7→54.2%**, Rime **40.2→54.3%**; median distances change **3.76→2.81 mm** and **3.82→2.69 mm**. Other sampled poses give similar results. This is a proximity measure, not a percentage of the visible hand or a guarantee of perfect fit. See [original](glove-proximity-before.json) and [corrected](glove-proximity-after.json).
- The pose looks more securely seated, especially below the thumb; there are still minor contacts through the glove around the metal collar/one pommel at extreme close-up. The smaller preview hilt is not the static donor hilt's scale. No resculpt of the fingers or hilt was included. Character/cloth clearance outside sampled views, native Windows/device performance, game timing and integration are not verified by this Lab pass.
