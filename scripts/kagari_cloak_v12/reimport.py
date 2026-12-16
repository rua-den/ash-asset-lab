"""Read the byte-locked V1.2 GLB into a separate empty Blender 5 scene."""
from pathlib import Path
import bpy,hashlib,json,sys
p,want,out=sys.argv[sys.argv.index('--')+1:]
source=Path(p);res=Path(out)
assert hashlib.sha256(source.read_bytes()).hexdigest()==want
bpy.ops.wm.read_factory_settings(use_empty=True)
assert bpy.ops.import_scene.gltf(filepath=str(source.resolve()))=={'FINISHED'}
arm,=[x for x in bpy.context.scene.objects if x.type=='ARMATURE']
c,=[x for x in bpy.context.scene.objects if x.type=='MESH' and x.data.shape_keys and
    'V12_FastCurtain' in x.data.shape_keys.key_blocks]
names=[k.name for k in c.data.shape_keys.key_blocks]
body=[t.name for t in arm.animation_data.nla_tracks]
cloth=[t.name for t in c.data.shape_keys.animation_data.nla_tracks]
m=c.data.materials[0]
assert len(arm.data.bones)==65 and len(body)==len(cloth)==45 and len(names)==10
assert set(body)==set(cloth)
assert len(c.data.materials)==1 and m.name=='K_Cape_V12_Burgundy_Weave' and not m.use_backface_culling
assert any(x.type=='ARMATURE' and x.object==arm for x in c.modifiers)
packed=[a.name for a in bpy.data.images if a.packed_file]
res.write_text(json.dumps({'sha256':want,'bpy':bpy.app.version_string,'bones':65,'body_tracks':len(body),
          'cape_tracks':len(cloth),'shape_names':names,'cape_material':m.name,
          'two_sided_material':True,'packed_images':len(packed)},indent=2)+'\n')
print('V12_CLEAN_BLENDER_REIMPORT_OK',want,flush=True)
