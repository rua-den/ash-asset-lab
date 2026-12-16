# Goal Combat V2 / K — verified visual-only checkpoint

K is an Asset Lab review candidate, not a production skin or a merge request.
Frozen F is untouched. K code/repro: 087366fbf67edde83dc516f9885a145851f6ac2b.
No gameplay, consumer repository, unlock or default was edited.

- K BLEND SHA-256 c4ba5ebd862b82116065465a807139b94b37d32cdbe4ae6fd04d761e6f9922b9
- K GLB SHA-256 c5ca2434ddaeaeab86d33df361e5495bcfc9e47e4bc30dbfb77cc9b172207884
- Original retained F motion.json 89775c20f861358866b77f143cbe48ae94f497e784c3a3b53e8d3bcb329bca33

## What changed

H cut a tapered asymmetric short mantle, then tightened a local right notch to
avoid the high weapon-arm sweep. The scarf is geometrically compressed beneath
the neck; face, fringe, brass, original linen and materials are untouched at
this tier. Four mesh payloads only: K_Mantle, K_MantleLap, K_Collar, K_Cape.
K keeps the best H fit but changes the Sprint-only target to twist a hanging
curtain rather than dropping the whole tail. The eight tested motions keep their
action and prop timing. K's engine transplant preserves F's entire BIN prefix,
all 53 animation descriptors, all nodes/skins and all material descriptors;
an independent compare also found all 65 rest and bind transforms unchanged.

### Measurements and rejected fits

Fixed immutable F mantle regions, 288 integer action frames, same evaluated
shoulder/sleeve triangle test:

| | F | Selected K |
| --- | ---: | ---: |
| Shoulder frames with an overlap witness | 202 | 57 |
| Frames with an interior witness (not only tagged hem/binding) | 102 | 53 |
| Shoulder triangle-index pairs across all frames | 7,086 | 1,657 |

The numbers are indexed surface witnesses, not count of screen artifacts.
Actual same-angle Godot crops show removal of much of the old sleeve
poke-through, but right-arm extreme slash still produces a raised lip, and
some contact is visible at the inner edge. **No all-clothes clean verdict.**
The shell-only experiment was 117/288; adaptive lower neutral 91/288; lower
cutaway 159/288 with 155 interior. All were worse than the chosen notch.

Sprint side profile is an orthographic 2mm occupancy ruler, not a reference
overlay or a color grade. At matched frame 8, the middle-to-tail window grows
0.05875→0.06446 m² (+9.7%); across six phases that window grows
0.06206→0.06465 m² (+4.2%). Total side area varies with phase; the goal is a
fuller lower fold, not an overall bigger cape. H's uniform drop reduced middle
area at frame 8, and the .188 drop experiment self-crossed across 23 Sprint
phases, so neither was shipped. Selected K kept zero actual collar-attachment-
excluded long-cape/boot/body and self-contact across 46 Jog + 33 Sprint poses.

## Exact K tests

- Blender 5.0.1 clean GLB reimport: 65 joints, all 53 clips, eight matching
  durations; embedded image/buffer validation passed.
- 1,754 evaluated legacy poses / 45 clips and 568 half-frame motion poses /
  eight clips: zero actual long cape contact with monitored body surfaces and
  zero nonadjacent cape self-pairs. Attachment mantle/collar seam intentionally
  excluded; short mantle is scored separately above.
- Godot 4.7.2 actual graphics: 384 decoded 1080p frames at 30fps of all eight
  actions (12.8s) plus 48 opposite-angle evidence stills. The matched Sprint
  video adds 60 actual side-view frames, same pelvis/knee/head/foot transforms
  at all sampled times (max paired origin difference 0).
- Actual prop/body agreement against the original captured Blender motion:
  max wrist/ankle deviation 2.08 µm; max grip error 1.18 µm. Sword centerlines
  98/98 with no body hits; bow expected wrist-side witnesses remain distinct
  from head contact. These do not establish full swept volume or game sockets.
- Linux, Godot OpenGL Compatibility / llvmpipe. Video is an actual moving
  viewport proof, not a Windows/VRAM/performance assessment.

## Visual rubric, same scale as F

| Category | K | What remains |
| --- | ---: | --- |
| Silhouette | 26/30 | Better bias-cut shoulder and open throat; right hem can flare too high. |
| Upper costume | 22/25 | Clearer layers and clasp, but tan throat ring differs from Goal graphite; worn ankle seams and harness contrast need detail. |
| Identity | 13/15 | Face and hair intentionally unchanged; concept has a more angular face, grounded highlights and finer fringe. |
| Cloak | 16/20 | Lower side volume increased measurably; Goal still has a broader/deeper gravity-driven belly through more of the stride. |
| Motion readability | 9/10 | Confirmed in scratch; no dark production arena clearance. |
| **Total** | **86/100 (artist estimate)** | **~90 target not met.** No objective ML similarity claim. |

Highest-signal next visual step is local graphite collar-liner and tailored
material/boot-seam contrast. Remainder would require shoulder mantle drape
re-topology or a purpose-built localized morph pass tested against high-arm
poses, plus higher fidelity garment/boot pattern/trim, not another global
mantle lift or a face replacement.
