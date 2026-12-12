# Kagari V1 palette + V2 model recovery

This commit adds **working source for color/material iteration** and a **verified
installer for the actual V2 Blender model package**, without changing ASH gameplay.

The V2 modeling script and Git bundle from the previous local-only commit
`7591f77` were not present in the retained runtime. Therefore **this is a
new recovery commit, not a push of that historical commit**. The actual V2
assets (editable .blend, GLB, preview renders, validation reports) are preserved
in the user's ChatGPT file library as `Kagari_Visual_V2_Assets.zip`.

## 1. Apply color scheme to the existing POC-01 character

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup -P scripts\kagari_color_v1.py -- --input output\poc01\kagari_poc01.blend --output output\kagari_color_v1.blend
```

Inputs: the POC-01 .blend produced by the existing `poc01_costume.py`;
palette data: `docs/kagari_palette_v1.json`.
The operation changes only existing costume materials, keeping geometry/rig/
animations intact; this exact new script has not been tested in Blender 5.x.

## 2. Restore the generated V2 asset package locally

Download `Kagari_Visual_V2_Assets.zip` from the user's ChatGPT file library;
do not commit the 122 MB .blend file to git.

```powershell
python -I scripts\import_kagari_v2_package.py 'C:\path\Kagari_Visual_V2_Assets.zip'
python -I scripts\validate_glb.py output\kagari_visual_v2\kagari_visual_v2.glb
python -I scripts\validate_rig.py output\kagari_visual_v2\kagari_visual_v2.glb --original input\poc01\female\Superhero_Female_FullBody.gltf
```

SHA256 verification covers every manifest entry before extraction. Final model
was originally reported as 30,122 triangles, 65 bones and 45 clips. It is a
visual prototype, not yet Godot-integration tested or laptop-benchmarked.

This recovery code is not a replacement for the missing original V2 generator.
Future V2 edits can use the preserved editable .blend and new bpy scripts.
