# Kagari D viewer input

This folder supplies the exact owner-requested local preview. Numbered parts 00–09 are consecutive original bytes, not a different export. Godot joins and verifies original D, then combines its unchanged BIN with the checked-in refinement header and tail to create the active GLB in ignored `output/kagari_d_preview/`. The refinement corrects the upper right thigh strap skinning and revises the face expression; it does not modify the 53 clips. It is not a replacement for the frozen Kagari V2 input or an ASH REQUIEM integration. Open `godot_scratch/project.godot` and press F5.

| File | SHA-256 |
| --- | --- |
| KAGARI_D_REFINEMENT.glb (active) | `02390cd3f06907a20a97243500e7b6e765580cf1cd71ec14a29e9275bb462730` |
| KAGARI_SHOULDER_LEG.glb (original D) | `adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d` |
| motion.json | `70e4527568ad01ec83bc32de65899f928bc7a88dac89e738a9d34fa7414d165b` |

The model is a Lab-authored derivative of Quaternius CC0 rig/texture/animation assets ([female](../poc01/female/LICENSE.txt), [UAL](../poc01/ual/LICENSE.txt)) with [documented CC0 material sources](../kagari_v2_pbr/LICENSE.txt). See [source provenance](../../docs/ASSET_SOURCES.md) and the [exact D build and validation record](../../scripts/kagari_fit_v4/README.md). Bow motion remains a draft.
