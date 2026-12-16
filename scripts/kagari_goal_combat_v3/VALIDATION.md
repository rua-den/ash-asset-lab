# Final Kagari Asset Lab review — M material tier

**Selected review candidate.** Three distinct stages were preserved: F motion
and initial outfit, K shaped shoulders/collar/Sprint belly, M targeted materials.
This is not a release, an automatic skin swap, or a change to ASH REQUIEM,
weapon loadout, player movement or main.

## Exact identities
- Source for the final materials: 20df6e0c2ff2b9ab1c4fb762ffeef0ed4281e7b7.
- M BLEND SHA-256 af4e6f98aa9cfa25f7fb24c0c0da2d3d17d28a30a3596a94edfa28e49ca6410c
- M GLB SHA-256 7d566cfd7dc32f087eb7e327bb1b1d1b1f3c3f8b149b6bde83a7546b3d2aa400
- Exact K GLB base c5ca2434ddaeaeab86d33df361e5495bcfc9e47e4bc30dbfb77cc9b172207884
- Motion manifest retained unchanged 89775c20f861358866b77f143cbe48ae94f497e784c3a3b53e8d3bcb329bca33
- Source lineage and immutable experiments: ../kagari_goal_combat_v2/VALIDATION.md,
  and ../kagari_goal_combat/VALIDATION.md. The delivered candidate model/graphics
  live outside Git.

## Material decision
K's tan throat ring did not follow the pinned Goal. M remaps only the original
neck liner/edge slots (539 faces in K_Collar) to textured graphite and subdued
trim. The pale forearm wraps, red cape/hood palettes, face/hair/eyes, metal
fasteners, model poses and geometry remain exactly unchanged in this tier.
Local bodice panel and center placket colors now separate from the matte side
panel; seams remain muted. Ankle and boot shaft contrast, welt edges and one
leather harness treatment use authored existing slots. No new stitching
geometry or ankle profile was added. The before/after pair uses identical
Blender pose, view, exposure and render seed.

The GLB transplant leaves the entire K binary prefix, all original accessors
including positions/indices/skin weights/morph arrays, all nodes/skins and all
53 F/K animation descriptors untouched. The existing ten named material slots
alone gain changed references. Four visual geometry differences from F→K were
already tested at the K checkpoint; M does not alter those deltas.

## Playback and scope
- Retains 65 joints / 45 canonical clips / 8 added clips, 3 sword directions
  (character-relative diagonals and rising), 2 retimed original punches,
  2 kicks and 1 phased bow shot. The exported file is an animated character,
  not equipment/combat/hitbox logic. Weapons/string/arrow are lab preview props.
- Real Blender 5.0.1 clean import verified 53 clips and eight requested durations.
  Exact GLB structure/accessors/embedded textures validation passed.
- Linux software OpenGL Godot 4.7.2 real renderer, not headless/canned snapshots.
  All new timings/poses and lab grip alignment follow the F-authored cases.
  No Windows/VRAM/gameplay playtest or target GPU performance claim.
- Long cape and shoulders are different. K's fit gave 57/288 shoulder witness
  samples, down from 202/288 F, with 53 interior witness samples; M inherits
  the exact same geometry and cannot claim all-clothes clearance. Some right-arm
  extreme angles still show raised trim or inner-edge interaction. The matched
  sprint section has +9.7% middle-to-tail projected cloth area at frame 8
  and +4.2% across six selected phases versus F, not a wider overall cape
  or exact visual overlay with the owner study.

## Same descriptive rubric
| Category | M | Remaining gap |
| --- | ---: | --- |
| Silhouette | 26/30 | Tapered asymmetric mantle is closer; extreme right-arm raise still lifts the hem unnaturally. |
| Upper costume | 24/25 | Graphite neck and tailored panel/boot edge contrast closer; real leather/ankle construction and microscopic stitched edge detail still simpler. |
| Identity | 13/15 | Existing face and fringe preserved; concept expression, jaw treatment and fine hair differ. |
| Cloak | 16/20 | More full lower side volume and verified sample clearance; the concept has a heavier hanging belly across more of the stride. |
| Motion readability | 9/10 | All eight actual Godot poses readable in the scratch stage; production dark-arena readability not tested. |
| **Total** | **88/100 artist estimate** | Close to the aim, not an objective 90% match or release gate. |

Beyond M, the highest-signal improvement is a dedicated shoulder mantle pattern
and sleeve-coupled deformation, rather than another static lift, plus a new
boot/seam detail pass with geometry/PBR and a broader cape fold with clearance
revalidation. Do not solve likeness by replacing the character's face.

## Exact M final receipts

- 1,754/1,754 legacy evaluated poses plus 568/568 half-frames of new motion
  on the final exact Blender asset: zero scored long-cloak/body intersections
  and zero nonadjacent cloak self-pairs. The attachment seam is still excluded.
- 444 decoded 1920×1080 Godot frames at 30fps (14.8s combined): 60 matched
  side Sprint frames, then 384 frames spanning all eight exact M clips.
  Max paired F/M body-origin delta in Sprint is 0.0 m.
- Asset budget: 39,391 triangles, 82,749,632-byte GLB with complete
  exact F and K binary prefix and embedded texture assets. No physical Windows benchmark.
