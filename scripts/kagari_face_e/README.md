# Kagari E: face toward Goal V1.2 (on exact B)

**Asset Lab review candidate**, not production approval. Edited live in Blender 5.3.1 (MCP) on an import of exact B
(`02390cd3…2730`), judged against `docs/art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png`.

## Changes
- **Face shape** (`face_deform.py`, rest-pose vertex moves only): lower face shortened 8 mm, jaw narrowed 12 %,
  nose narrower/flatter, mouth 24 % narrower with fuller lips, eyes 10 % larger with 4° outer-corner lift,
  upper lid lowered 2 mm, brows lower/flatter/1.5× thicker with lowered inner ends. Lashes follow the lids.
- **Smooth, flat read**: jaw narrowing is uniform across the front half (an earlier front-vs-side gradient hollowed
  the cheeks); the displacement field is Laplacian-smoothed (4 passes) over the head; no painted contour shading.
- **Facial albedo** (`face_texture.py`, `Kagari_DF_FacialAlbedo`): doll blush removed, warmer skin, rose-brown lips,
  faint freckles, one long "(" scar arc on the character's right cheek (under the eye's outer half down to
  nose-tip level, plus a faint short companion) placed from points measured on the reference, scalp under the
  fringe painted hair-dark.
- **Eyes** (`face_texture.py: apply_eye`, `Kagari_DF_BrownEye` 256 px): iris disc replaced by the Goal V1.2 iris
  (ref pupil (473.6, 368), r 15 px; lid-covered upper half mirrored), amber gain, darker limbal ring, small catchlight;
  `MI_Eyes` roughness 0.24 → 0.08 for a crisp highlight.
- **Brows material** `MI_Hair_2`: near-black, roughness 0.75.
- **Fringe** (`hair_fringe.py`): 18 front cards doubled into two offset layers (K_Hair 1377 → 2349 vertices, Head skin).

## Export and checks
`finalize.py B.glb native.glb out.glb` appends only these deltas (incl. `MI_Eyes` texture/roughness) to B: the whole B BIN is an exact prefix; nodes, skin,
inverse binds, samplers and all 53 animations identical. Body and hair are full-primitive replacements with JOINTS_0
remapped to B joint order; every body vertex below the head is checked identical (±0.1 mm position, ±1e-4 UV,
skin by bone name). `validate_glb.py --embedded-textures` valid, 0 errors. `reimport_check.py` (fresh Blender 5.3.1):
65 bones, 53 clips, 41 embedded images, face renders match the authoring session.
Not done: Godot runtime check, per-clip motion audit of the new fringe cards.
