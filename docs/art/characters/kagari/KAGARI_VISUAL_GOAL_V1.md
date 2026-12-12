# KAGARI — Visual Goal V1

**Status:** APPROVED VISUAL DIRECTION / reference lock for modeling. **Not** a finalized in-game character mesh.

The high-resolution visual concept was produced in the ChatGPT asset-lab conversation
on 2026-12-13 as `a_detailed_polished_game_concept_goal_character.png`.
This repository currently does **not** contain the original high-resolution PNG;
do not confuse the images in `output/poc01` with the visual goal.

Expected eventual binary path:
`docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png`

## What to model

The goal board shows a hooded dark-fantasy adult woman in 5-view turnaround,
facial-expression reference panels, close-up outfit/accessory panels, and
several action-pose studies. Treat the turnaround and color blocks as the
primary reference; the facial expressions and action panels are secondary.

**Identity lock:** Kagari; dark almost-black short hair with swept bangs,
adult human proportions, quietly determined expression, crimson hood with
dark cloth mantle and long draped back cape, charcoal fitted tunic/trousers,
subdued leather boots and belts, aged brass fastening, pale ivory forearm wraps.
The silhouette must stay readable from an orthographic isometric Godot camera.

**Palette (sRGB):**
- Charcoal cloth `#24252D` — torso, pants.
- Wine crimson `#8E263B` — hood, cape and mantle.
- Old ivory `#D8CBB1` — wraps / collar.
- Aged brass `#A48756` — sparse hardware.
- Stitched accent red `#C24B4B` — minimal seams.

See `docs/kagari_palette_v1.json` for exact base values.

## What is NOT locked

- Weapons, visual FX, floating symbols, tattoos/scars, character origin,
  and any new story details *implied by AI concept artwork* are NOT canon.
- Textual statistics printed inside generated artwork are illustrative and
  must not supersede real ASH files or measured validation.
- Cloth topology, hair strand arrangement, seams and accessories may be
  adjusted to make a clean lightweight in-game mesh.

## Technical constraints

- Preserve Quaternius Superhero Female skeleton (65 bone hierarchy and rest pose).
- Preserve compatibility with ASH animation setup; verify all required actions.
- Do not edit or commit to `ash-requiem` from this Lab.
- Work on local V2 `.blend` if available, otherwise reconstruct procedural pieces
  on the existing POC-01 base; do not silently replace the character with blocks.
- Render front, side, rear, isometric, attack and roll; visually inspect
  clipping and material quality. Do not call an unverified test PASS.
- Aim for <=40k triangles and texture limits suited to the target laptop
  (RTX A1000 Mobile, 4 GB VRAM); actual Godot FPS must be measured.
- Progress through iterated bpy scripts. Human edits are optional; never
  claim a stylized render itself is a working game model.

## Acceptance process

Compare renders with the goal image at consistent views and lighting.
Record remaining visual differences by piece (face, bangs, hood, mantle,
cape, bracers, belt, boots). The approved concept is a design target; visual
likeness, animation quality and gameplay integration each require their own
validation.
