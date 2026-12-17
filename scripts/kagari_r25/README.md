# Kagari R25 • cleaner front portrait, same closed mesh

Open `godot_scratch/project.godot` in **Godot 4.7.2** on the
`work/kagari-viewport-face-review` branch and press **F5**.
No CMD, ZIP or external model picker. The 1920×1080 viewer is
unchanged. B/main is not part of this draft change.

- [Authoritative front: R21 | R25 | Goal V1.2](../../reports/kagari_r25/front.jpg).
- [Reversed light: R21 | R25](../../reports/kagari_r25/front-reversed.jpg) ·
  [¾ naturalness: R21 | R25](../../reports/kagari_r25/threeq.jpg) ·
  [Godot Motion Studio](../../reports/kagari_r25/godot.jpg).

The owner made the **left/front portrait** of the
[exact V1.2 detail sheet](../../docs/art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png)
the reference. Other angles check naturalness only. R25 reduces
the old orange/brown halo at the mouth and dark stains beneath
the nose. The same sealed mouth and scar read cleaner under both
key directions; this does **not** make cheeks rounder physically
or change the lip/muzzle topology. Estimated front match ~91%,
¾ and full figure remain ~91%. These are art estimates, not a
measurement or the 99% goal. The lip/cupid taper still needs a
clear improvement. R24 shape and two separate lip-color variants
were compared and rejected, not packaged.

## Exact scope and verification

- [Packer checks](../../reports/kagari_r25/scope.json) and
  [face author scope](../../reports/kagari_r25/author-scope.json):
  146,599 RGB pixels in one existing face base-color image, slot 26;
  no alpha/hand/nonface texel edits. 868 scar-core texels preserved.
  Only raw buffer view 11628 differs, out of 12,113. Geometry, normals,
  roughness, all other images, UVs, material factors, 65 joints,
  53 animations and 13 morphs are byte-identical to R21. Runtime +5,904 bytes.
- [Same-pose trace](../../reports/kagari_r25/pose-trace.json):
  rest plus 658 motion samples, zero new face or accessory pairs,
  zero aperture misses under five angles (645,822 R25 rays), zero
  added rim separation. The existing sleeve intersections in some
  motions are unchanged; this is not an animation fix.
- [Cold official Godot 4.7.2 runtime](../../reports/kagari_r25/independent.md):
  Linux/X11 1920×1080, rebuilt exact GLB, 53 default clips and 8 Studio
  controls verified. [Exact logs](../../reports/kagari_r25/independent-godot.txt)
  and [stream parity](../../reports/kagari_r25/stream-parity.json).
  Not a Windows/FPS benchmark.

## Reproduction audit (optional; not required for F5)

Astra 6.3 Extra High author, orchestrator and independent reviewer.
The face pass was authored in Blender 4.3.2 GUI using Blender MCP.
It fits low-frequency native skin reflectance and keeps high-frequency
detail. The reference only informs relative skin/lip chroma; it does
not supply painted shadows, lighting, or copied pixels.

Open a new, empty Blender MCP scene. The [replay callback](replay.py)
calls the [authored paint recipe](paint.py) against the exact R21 runtime
from [draft checkpoint 295bcce](https://github.com/rua-den/ash-asset-lab/commit/295bcce8d9b54fd4ad3b8166ef635f6524f21e63).
Pass source GLB, this script folder, and two new output filenames to
`replay(source, folder, control, native)`. The separate control native
verifies that the scene data is unchanged before packaging the image.

```sh
python -I texture_transfer.py R21.glb R25-control.glb R25-native.glb R25.glb
```

- R21 source: `cea5dfcf3879be76942a227b727bec6e9966763138ae22843ae68496c2350134`.
- Native control: `03b65e33331933ec8d088bfb3a40db0c0228fb10bef618b9fd17c853bcceb8ba`.
- Native R25: `cc6f0750183b2e3131168155021e33f5b110a5f9057a12975fd6e61a7357196a`.
- Packed/F5 R25: `41cd1612b9e2ce7bacad67f1aa5420a20f3abd0e75d84f28ea557c2355b242cc`.

[Replay and comparison log](../../reports/kagari_r25/replay.txt).
The packer copies the one already-authored PNG. It does not paint or
modify the mesh. For a separate exact-pose audit, use `pose_exact.py`
on a fresh candidate reimport with `R21_EXACT_GLB` set to the exact
source, `R25_CASE` a unique run name and `R25_APERTURE=True`.
