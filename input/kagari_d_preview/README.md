# Kagari R31 viewer input

Open `godot_scratch/project.godot` and press **F5** to load the
[R31 checkpoint](../../scripts/kagari_r31/README.md). The loader reads
`kagari_r31.map` in order, combining the updated header, shared D parts,
refinement tail, portrait suffix and seven R31 parts into one verified
`output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb`. The map uses byte
offsets, so preserve every input exactly. Kagari B remains on main.

| File | SHA-256 |
| --- | --- |
| KAGARI_VIEWPORT_FACE.glb (R31) | `8a33c8813ef0c7184da5f61983da4141376d7bcb67ddd04fc59f04e7c89eb0d4` |
| kagari_r31.map | `55468edfa127462ad5aa93ca085d607438e50032957221a1bc375e72b5fe9ab0` |
| motion.json | `70e4527568ad01ec83bc32de65899f928bc7a88dac89e738a9d34fa7414d165b` |

The model is a Lab-authored derivative of Quaternius CC0 rig/texture/animation assets ([female](../poc01/female/LICENSE.txt), [UAL](../poc01/ual/LICENSE.txt)) with [documented CC0 material sources](../kagari_v2_pbr/LICENSE.txt). See [source provenance](../../docs/ASSET_SOURCES.md) and the [exact D build and validation record](../../scripts/kagari_fit_v4/README.md). Bow motion remains a draft.
