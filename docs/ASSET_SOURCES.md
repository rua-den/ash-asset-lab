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

### Kagari R31 review

The [R31 viewer inputs](../scripts/kagari_r31/README.md) continue
the Lab's R28-V2, R29 and R30 work on the Quaternius and CC0 surfaces
documented above. The eyelid and lip patches use the project's existing
[Goal V1.2 face sheet](art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png).
The two iris charts and their catchlights are procedural. No new third-party
assets were introduced.

### Kagari R32 review

The [R32 viewer inputs](../scripts/kagari_r32/README.md) derive from
R31 and the same CC0 sources. The sculpt uses the existing project
[portrait reference](art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png)
for facial registration and local skin tones. Hair strands, brass rosettes
and textile detail are procedural. The standing and running reference
sheets are camera overlays in the local Blender scene only.

### Kagari R33 review

The [R33 viewer inputs](../scripts/kagari_r33/README.md) derive from
[R32](https://github.com/rua-den/ash-asset-lab/commit/fde318cff5d9f6aa20f7391d5c73d457ddf65b01).
The same project portrait sets the fringe and hood contours. The replacement
hood colour and normal maps use procedural twill, a centre seam and stitches.
The review page loads the existing V1 and V1.2 references from this checkout.

### Kagari R34 review

The [R34 viewer inputs](../input/kagari_d_preview/README.md) derive from
[R33](https://github.com/rua-den/ash-asset-lab/commit/ae625e615fed5716cd6a032d43a12fe3ee9f2dd0).
Only the long cape was reshaped, using the project's
[standing](art/characters/kagari/reference-v1.2/01_Standing/03_Profiles.png) and
[running](art/characters/kagari/reference-v1.2/02_Running/03_Profiles.png)
studies. The viewer uses the existing textures, skeleton and motion sources.

### Vesper Blueprint Update 1

[Single runtime interchange asset and authoring provenance](../input/weapons/vesper-update-1/PROVENANCE.txt): original ASH artwork reconstructed from the owner's reference and anchored to the accepted Vesper r02 fit. The owner-provided reference, its overlays, raw render batches and temporary Godot project are excluded from Git. The small final GLB is for isolated Asset Lab review only; no release integration. Existing Ronin geometry and animation visible in the [review board](../reports/weapons/vesper-update-1/README.md) use the already documented ASH CC0 inputs, not redistributed copies.

[Final Fit successor](../reports/weapons/vesper-final-fit/README.md): smaller independently traced apertures, edge-on guard and ferrule adjustment, and wrap registration. Original owner Goal and private review resources remain outside Git. Review only; original Update 1 GLB and evidence remain intact.
