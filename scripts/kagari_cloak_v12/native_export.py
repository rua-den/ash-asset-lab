"""Emit runtime-compatible Blender 5 morph/skin data without touching the BLEND."""
import bpy,sys
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert not out.exists()
c=bpy.data.objects['K_Cape']
for tracks in (c.parent.animation_data.nla_tracks,c.data.shape_keys.animation_data.nla_tracks):
    for t in tracks:t.mute=False;t.is_solo=False
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_apply=False,
    export_skins=True,export_animations=True,export_animation_mode='NLA_TRACKS',
    export_morph=True,export_morph_normal=True,export_image_format='AUTO',use_visible=True,use_selection=False)
assert out.stat().st_size>1000000
