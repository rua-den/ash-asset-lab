# Vesper • Blueprint Update 1

**Asset Lab review candidate, not equipment in ASH REQUIEM production.**

![Native Blender views and actual Linux Godot equipped preview](Vesper-Update-1-Preview.jpg)

[GLB](../../../input/weapons/vesper-update-1/Vesper-Blueprint-Update-1.glb) · [Checksums](../../../input/weapons/vesper-update-1/SHA256SUMS) · [Provenance](../../../input/weapons/vesper-update-1/PROVENANCE.txt)

- Three Blender MCP passes on 5.0.1: straight double-bevel blade, swept open guard, purple crystal and four-point star on both faces, narrow grip wrap, lower crystal/collar depth on the final edge-on pass. No Goal texture or reference bytes in the BLEND, GLB or this folder.
- Original grip pivot, rig fitting, relative scale, and +0.95 m tip preserved. Native reopened Blender has one mesh, 2,554 triangles, six material slots, zero degenerate triangles and zero open/nonmanifold edges. GLB validator independently passes. Prior Vesper r02 test mesh: 3,772 triangles.
- The actual final GLB equipped on Ronin with stock KatanaRig and trail in an isolated Linux Godot 4.8 proof. The proof keeps official gameplay untouched and adds only a violet baseline for the gem's material in the preview. **176/176** attachment/visual regression checks passed; idle, light strike and recovery captured natively. These samples do not prove full-animation clearance or FPS on physical hardware.
- The silhouette metrics are approximate 2D pixel intersection/union in their two registered views, not a 3D fidelity score. Reference depth, finish under varying light, and exact wrap material are inferred. The editable BLEND and owner-only offline HTML are delivered privately. This repository intentionally excludes native .blend files and the private reference and overlays.
- No release integration, Windows acceptance or change to either repository's main.
