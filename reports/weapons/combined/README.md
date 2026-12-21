# ASH REQUIEM · Combined weapon handoff

This is a review/integration input package. It neither changes the Asset Lab viewer defaults nor enables these assets in the production game. Only the two latest art candidates are included; prior weapon versions remain on their source branches.

| Weapon | Pinned source | Local asset | Joint test |
| --- | --- | --- | --- |
| Vesper Final Fit | [0233f98](https://github.com/rua-den/ash-asset-lab/commit/0233f9854442fbc400f9034327186b5fdbc255b9) | [GLB](../../../input/weapons/vesper-final-fit/Vesper-Blueprint-Final-Fit.glb) · [review](../../../reports/weapons/vesper-final-fit/README.md) | byte-identical |
| MOON R02 | [d84c97c](https://github.com/rua-den/ash-asset-lab/commit/d84c97c6a24707ce8670ca1949b2aaed1c099fb8) | [GLB](../../../input/weapons/moon-visual-correction-r02/MOON-r02.glb) · [review](../../../reports/weapons/moon-visual-correction-r02/README.md) | byte-identical |

## Test the exact pair

The [existing ASH REQUIEM test branch](https://github.com/rua-den/ash-requiem/commit/a8c971b4a13131f27517b4bc8c783bc45f282fcf) already contains both identical GLBs, so do not copy over game assets to try this bundle. In Godot 4.8 open the game project, press F5, choose **TRAINING → Ronin**, select **Requiem Blade** and **MOON**, then press **Tab** to switch.

Both canonical Asset Lab validators passed. A clean Linux export of the exact game test tree completed **462 assertions across 7 smoke suites**. [Machine report](validation.json) · [console checks](fresh-godot-smokes.txt) · [exact hashes and mapping](manifest.json). This is not a native Windows or FPS sign-off. MOON R02 is an accepted-for-prep candidate, not a claim of exact visual match; native R02 evidence still records contact in extreme landing poses.

## Verify the two files

At the Asset Lab repository root:

```sh
(cd input/weapons/vesper-final-fit && sha256sum --check SHA256SUMS)
python -I scripts/validate_glb.py input/weapons/vesper-final-fit/Vesper-Blueprint-Final-Fit.glb
(cd input/weapons/moon-visual-correction-r02 && sha256sum --check SHA256SUMS)
python -I scripts/validate_glb.py input/weapons/moon-visual-correction-r02/MOON-r02.glb --embedded-textures
```

Adjacent rights records document project-specific use only. No owner concept sheets, private Goal overlays, native BLEND or raw reference images are included. Public contact sheets show generated Blender/Godot renders only. No production files, combat rules, repository baseline, or roadmap are changed.
