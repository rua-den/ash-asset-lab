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

### Kagari V2 scanned PBR surfaces

Kagari V2 uses CC0 Leather037, Fabric054 and Metal032 by [ambientCG](https://ambientcg.com/), plus [Rough Linen](https://polyhaven.com/a/rough_linen) by Rico Cilliers and colormass for Poly Haven. The 512 px source maps, original USD attribution records, pinned redistribution links and licensing terms are in [input/kagari_v2_pbr/LICENSE.txt](../input/kagari_v2_pbr/LICENSE.txt). The pipeline derives textile normals from scanned weave and combines scanned channels with mapped garment stitching and edge wear. Kagari's skin, eye textures, mesh and animation provenance remain Quaternius as documented above.

## Kane / BLACKENED PLATE baseline

Copied from [ASH REQUIEM 9c6940a](https://github.com/rua-den/ash-requiem/tree/9c6940ab9c9e0764215c0f347b5ef2933e2796b0), read-only.
The [source lock](../input/kane/source_lock.json) records source paths and SHA-256 hashes.

| Input | Provenance | License |
| --- | --- | --- |
| Quaternius Superhero Male body, eyebrows and supplied skin textures | [Upstream notice](../input/kane/male/PROVENANCE.txt); only glTF texture references adapted as [documented](../input/kane/README.md) | [CC0 1.0](../input/kane/male/LICENSE.txt) |
| Eye albedo and Universal Animation Library 1 Standard | Reuses [existing eyes](../input/poc01/female/PROVENANCE.txt) and [UAL](../input/poc01/ual/PROVENANCE.txt), both byte-identical to ASH | [Eye license](../input/poc01/female/LICENSE.txt) and [UAL license](../input/poc01/ual/LICENSE.txt), CC0 1.0 |
| Quaternius Medieval Weapons Claymore, OBJ and MTL only | [Pack provenance](../input/kane/preview/game/weapons/third_party/quaternius_medieval_weapons/PROVENANCE.txt); CC0 terms copied locally, not a file included in the original pack | [CC0 1.0](../input/kane/preview/game/weapons/third_party/quaternius_medieval_weapons/LICENSE.txt) |

The palette, armor, cloth, shaders and weapon presentation are the owner's ASH
code/data, not Quaternius content and not re-licensed as CC0. No combat, player
controller, game state or production integration is included.

### Kane R3 F2B4

The character presentation in [Kane R3 F2B4](../input/kane/r3/README.md) is original
project artwork authored in Blender GUI MCP on the above stock rig. Goal
inputs are the owner's [R3 PNG and alignment reference](art/characters/kane/Kane-R3-Blender/Kane-R3)
at `df9b4cf`, not an imported mesh or newly downloaded third-party asset.
The two GLBs in `input/kane/r3/` are the source visual layers for the F5 preview;
stock underlay textures, blade mesh and motion retain their original CC0 provenance.

### Kane R4 / camera-registered rework

This Lab-only derivative starts from the owner's exact R4, commit `f91a632e8779bdfe6067797a36416acbb8359e1e`; see [verification and source hash](../reports/kane-r4-62-rework/README.md). Faces, hair and armor were reshaped on the original owned inputs. The source for front/profile/standing or rear colour and registration is the project's six existing [Kane reference PNGs](art/characters/kane/Kane-R3-Blender/Kane-R3/PNG), including a crop of the original Body-Back image. **No third-party asset or stock model was introduced.** Existing rig/animation and material source notices above and in the original gallery still apply; the project-owned concept/derived artwork is not relicensed as CC0. Four separately inferred angle studies are packed only as optional, labelled private artist guides in the editable handoff; they are not owner originals, not a licensed stock art source and not sampled into the game. The linked runtime sidecars are required by the Lab preview. Editable Blender and full generated batches stay out of the active Git tree.
