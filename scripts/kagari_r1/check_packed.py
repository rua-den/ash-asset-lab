"""Open the deliverable independently; reject unpacked textures or lost tracks."""
import bpy,sys,json,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'kagari'),str(here.parent)]
import kg_anim as A
base=Path(bpy.data.filepath);out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
arm=bpy.data.objects['K_Cape'].parent
tracks=arm.animation_data.nla_tracks
assert len(arm.data.bones)==65 and len(tracks)==45
assert [t.name for t in tracks if not t.mute]==['Idle_Loop']
assert bpy.context.scene.camera is not None
textures=[]
for image in bpy.data.images:
    if image.type!='IMAGE':continue
    assert image.packed_file and all(image.size) and max(image.size)<=2048, image.name
    textures.append(dict(name=image.name,size=list(image.size),bytes=len(image.packed_file.data)))
assert len(textures)>=27
report=dict(sha256=hashlib.sha256(base.read_bytes()).hexdigest(),bytes=base.stat().st_size,
       packed_textures=textures,clips=len(tracks),joints=len(arm.data.bones),idle_unmuted=True)
(out/'packed.json').write_text(json.dumps(report,indent=2))
print('PACKED_OK',len(textures))
sc=bpy.context.scene
sc.cycles.samples=12
sc.render.resolution_percentage=50
sc.render.filepath=str(out/'startup.png')
bpy.ops.render.render(write_still=True)
assert (out/'startup.png').stat().st_size>2048
A.unmute_all(arm)
bpy.ops.export_scene.gltf(filepath=str(out/'roundtrip.glb'),export_format='GLB',
    export_apply=False,export_skins=True,export_animations=True,
    export_animation_mode='NLA_TRACKS',export_image_format='AUTO',
    use_visible=True,use_selection=False)
