"""Optional fresh, visible Blender 4.3.2 MCP authoring replay; not needed by F5."""
from hashlib import sha256
from pathlib import Path
import bpy

R19='8c9cd725af1ac41b6edcef10c45b368713710253c8e9d05358fe93e7a924921e'

def replay(source, folder, native):
    assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
    assert bpy.app.version[:3]==(4,3,2)
    assert not bpy.data.filepath and not bpy.context.scene.objects, 'Use a fresh, empty scene'
    src,here,out=(Path(p).resolve()for p in (source,folder,native))
    assert not out.exists() and out.parent.is_dir() and out.suffix=='.glb'
    assert sha256(src.read_bytes()).hexdigest()==R19
    bpy.data.orphans_purge(do_recursive=True)
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(src))
    s=bpy.context.scene
    a,=[o for o in s.objects if o.type=='ARMATURE']
    assert len(a.data.bones)==65 and len(a.animation_data.nla_tracks)==53
    shape=[o.data.shape_keys for o in s.objects if o.type=='MESH' and o.data.shape_keys]
    for ob in [a,*shape]:
        ob.animation_data.action=None
        for t in ob.animation_data.nla_tracks:t.mute=True
        if ob!=a:
            for k in ob.key_blocks[1:]:k.value=0.
    s.frame_set(1);s.name='R19D4F_runtime'
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.update()
    c=(here/'author.py').read_text(encoding='utf-8')
    args={'__name__':'kagari_r21_native','R21_SRC_DIR':here,'R21_RECEIPT_DIR':out.parent}
    exec(compile(c,'author.py','exec'),args)
    for b in a.pose.bones:b.matrix_basis.identity()
    for o in s.objects:o.select_set(o.type in ('MESH','ARMATURE')and o.name!='Icosphere')
    bpy.context.view_layer.objects.active=a;s.frame_set(1);bpy.context.view_layer.update()
    result=bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_skins=True,
        export_morph=True,export_animations=False,export_morph_normal=True,export_apply=False,use_selection=True)
    assert 'FINISHED' in result and out.is_file()
    bpy.ops.object.select_all(action='DESELECT')
    print('R21_NATIVE',sha256(out.read_bytes()).hexdigest())
