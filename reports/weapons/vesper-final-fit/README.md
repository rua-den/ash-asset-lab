# Vesper • Blueprint Final Fit

**Asset Lab review only.** This is a non-production successor to [Update 1](../vesper-update-1/README.md), whose original assets and history are unchanged. No game repo integration.

![The native Blender candidate and in-game equipped screenshot](Vesper-Final-Fit-Preview.jpg)

[GLB](../../../input/weapons/vesper-final-fit/Vesper-Blueprint-Final-Fit.glb) · [SHA-256](../../../input/weapons/vesper-final-fit/SHA256SUMS) · [Provenance](../../../input/weapons/vesper-final-fit/PROVENANCE.txt) · [Measured comparison](fit-delta.json)

| Sector, same camera and segmentation | Update 1 | Final Fit |
|---|---:|---:|
| Broadside silhouette IoU | 85.815% | 88.357% |
| Edge silhouette IoU | 85.174% | 94.516% |
| Upper aperture IoU | 56.874% | 85.618% |
| Lower aperture IoU | 50.480% | 87.991% |
| Guard and ferrule edge envelope mean absolute error | 2.267 px | 1.779 px |

Upper and lower apertures were traced independently instead of using the previous near-symmetric slots. The guard back and ferrule shoulders have a tighter, rounder edge profile. Leather fold rhythm follows the reference's peaks; rear fold shape and material response remain inferred, not literal pixel matches. The broadside mask also sees small blue-white bevel reflections as holes; none of these metrics is an overall likeness score.

Exact previous BLEND was reopened in Blender 5.0.1 via the scoped MCP. Original Model, Mesh and Tip transforms, +0.95 m tip and the six named materials remain unchanged. Final single mesh: 3,094 triangles, zero degenerate triangles, no open/nonmanifold edges, no textures. This is +540 vs earlier 2,554 to reproduce the asymmetric guard and still below approved r02 test geometry at 3,772. Actual hardware FPS is not asserted.

The exact exported GLB passed the standalone Asset Lab validator and **176/176** fitted Linux Godot 4.8 assertions. Native equipped idle, strike and recovery were captured on the original Ronin rig. Blade tip and trail tip coincide in all three. No Windows playtest, full-motion clearance or production approval implied. The Board uses the same violet-material sandbox binding as Update 1, not a gameplay patch.

The native BLEND and self-contained review HTML with both overlays were delivered privately. The original Goal, registered video crops, and overlays are not part of this public branch.
