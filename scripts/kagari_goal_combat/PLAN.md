# Kagari — Goal and basic moves, Asset Lab only

Author: Astra / isolated Blender–Godot preview. Never replaces a production
skin, default, unlock, weapon, gameplay controller or accepted animation.

## Exact inputs
- Asset Lab base: 1e17d888ed93944d8e196b78a67880bbae9087a2.
- V1.2 Blender source provenance: 51bb0667b881fb907fd9c5ee664f5f9bf0989aac.
- Frozen BLEND 6011de3e735705ac4ebd76c292a07646e1d3d959c7078c36a676404b4a26f8b6
  and GLB cefaa0ff0883c65b298cccd94b23f38f06aa5cef75516f5c2b3bfc5391001750.
- Goal: docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.md and PNG.
- Keep the existing rig, all 65 rest nodes / 45 clips, prior signed look/cloth
  baseline, textures, and artist source addressable. Additive scratch-only props
  are original simplified game art, not production kit or real weapon design.

## Review plan
1. Confirm input hashes and freeze matched front, three-quarter and side-sprint
   Blender views. Record exact SHA, version, tools and pre-existing issues.
2. Author eight in-place one-shots: diagonal character-left to character-right,
   opposite diagonal, rising slash; lead and rear punch; front and side kick;
   bow ready/draw/hold/release/recovery. The preview sword and bow travel with
   the rig. Record guard, anticipation, strike/release and recovery times. Track
   feet at their planted phases, hand-to-prop error, and cloak/body contact.
3. Iterate bounded garment colors/contours, hood opening, collar construction
   and cloak readability in matched standing and sprint proof. Reject changes
   that visibly regress identity, clean deformation or contact safety.
4. Verify exact export in clean Blender + Godot 4.7.2: all eight added clips, 45
   untouched canonical clips, 65 joints, independently reproducible sample/prop
   receipts, graphical character camera and side/rear shoe and cloak spot checks.
   Make no hardware/Windows or production gameplay claim.

## Visual rubric (100 descriptive points, never a similarity measurement)
| Weight | Category | Full-credit check |
| --- | --- | --- |
| 30 | Silhouette | Same taper around face, uncluttered collar and shoulder line; front and three-quarter |
| 25 | Upper costume | Wine/charcoal balance, restrained lines, narrow old-ivory collar, non-plastic cloth |
| 15 | Identity | Original head character, bangs and expression; no character replacement |
| 20 | Cloak | Back/side hang, broad folds and body clearance; sprint should retain lower volume |
| 10 | Game readability | Form/face/motion readable at the same mixed studio light and game camera |

~90/100 is a review target, not an acceptance guarantee. Each category should
show both improvement and remaining disagreement; reference rendering is not
pixel-comparable. Score is reported only with a rendered board. Any regression
or missing check is explicit, not a claimed pass.
