# Asset sources

| File | Source | Author | License | Verified |
| --- | --- | --- | --- | --- |
| `input/Skeleton_Rogue.glb` (Kagari in ASH) | KayKit Character Pack: Skeletons 1.0, https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Skeletons-1.0 | Kay Lousberg | CC0 1.0 (license text copied to `input/Skeleton_Rogue.LICENSE.txt`) | License text shipped with the pack, and ASH `THIRD_PARTY_NOTICES.md` / `asset_manifest.csv` list the same file as CC0 |

Copied byte-for-byte from `ash-requiem/game/characters/models/third_party/kaykit_skeletons/` (read-only copy; ASH repo not modified).

## Kagari Goal V1 source and material fallbacks

| Input | Provenance | License |
| --- | --- | --- |
| Quaternius Superhero Female mesh and supplied textures | [Female input provenance](../input/poc01/female/PROVENANCE.txt) | [CC0 1.0](../input/poc01/female/LICENSE.txt) |
| Quaternius Universal Animation Library 1 Standard | [UAL input provenance](../input/poc01/ual/PROVENANCE.txt) | [CC0 1.0](../input/poc01/ual/LICENSE.txt) |

The Kagari build uses constant roughness `0.58` and metallic `0.0` for the skin. The supplied eye albedo, skin albedo, and skin normal maps are embedded in the output. The eyebrows use the existing dark color override and roughness `0.60`. When the unshipped Quaternius eye and brow normal maps are absent, those materials use the geometric surface normal. The build generates the cloth and leather normals and hair albedo in `kg_materials.py`.

## Kagari Hybrid V1 experimental source

The Tripo Studio conversion in `input/female warrior 3d model/` was already
present at `7cae9bf4514d2741121e6dc2adac7bbd3e03a552`. The FBX and its
four companion images are tracked unchanged. The export identifier is
`e7fe64b5-5787-435e-96db-c3b51b0bf863`. The repository records the
canonical image crop intended for the experiment and the proposed settings.
The export has no attached account-entitlement record, generation receipt
or license grant. See the provenance and eligibility notes in the
[Hybrid V1 report](KAGARI_HYBRID_V1_REPORT.md) and the original
[experiment notes](KAGARI_TRIPO_EXPERIMENT.md).
