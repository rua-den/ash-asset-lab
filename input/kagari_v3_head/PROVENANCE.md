# Kagari V3 anatomy sources

## Used in the three candidates

MakeHuman hm08 base OBJ and selected adult facial and demographic targets, MakeHuman Community, at commit `a8bc2d54ff0ac92e78ff71431b1023eda42bf482`. The OBJ header explicitly identifies the September 2020 CC0 release and lists Data Collection AB, Joel Palmius and Jonas Hauquier. The mesh and targets are assets. No MakeHuman application code is included. The accompanying CC0 legal text is in `LICENSE.txt`. [Official MakeHuman source](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482) · [Licensing split](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md)

Original OBJ SHA-256 `8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c`. The targets retain upstream values and relative names. Trailing whitespace is normalized and upstream notices remain. The renderer reads the OBJ directly. Skin, iris, hair maps and new hair and brow geometry are created in this Lab.

## Evaluated for the source board

The UMRAM-Bilkent static patient GLB was tested as a ready-made import. The original is a stylistic Quaternius model, with an adult male head, simplified controls and fused facial features. Its license is CC0. It appears only in the board and supplies no geometry or material to the V3 candidates. Revision `728f23ab5eb9d6cb2c8fb39acb3440bd81db0d3e`, static GLB SHA-256 `e0098c68b09fc10ec3e5bb29da8986de073c6915df29f14a99c3c22f99823b78`. [Official model](https://github.com/UMRAM-Bilkent/supine-human-model/tree/728f23ab5eb9d6cb2c8fb39acb3440bd81db0d3e) · [CC0 license](https://github.com/UMRAM-Bilkent/supine-human-model/blob/728f23ab5eb9d6cb2c8fb39acb3440bd81db0d3e/LICENSE)

The rejected Kagari reference remains the approved V2 checkpoint source for the unchanged body and costume. The original body, UAL animations and garment textures retain their existing provenance. [Lab source manifest](../../docs/ASSET_SOURCES.md)
