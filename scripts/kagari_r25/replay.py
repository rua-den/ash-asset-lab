"""Optional authoring replay in a fresh visible Blender MCP GUI.

Required only if reproducing the authored source. F5 does not use this.
"""
from hashlib import sha256
from pathlib import Path
import bpy

R21='cea5dfcf3879be76942a227b727bec6e9966763138ae22843ae68496c2350134'

def replay(source, folder, control, native):
    assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
    assert bpy.app.version[:3]==(4,3,2)
    assert not bpy.data.filepath and not bpy.context.scene.objects,'Use a fresh Blender MCP scene'
    src,here,baseline,out=(Path(p).resolve() for p in (source,folder,control,native))
    assert src.is_file() and sha256(src.read_bytes()).hexdigest()==R21
    for dest in (baseline,out):assert not dest.exists() and dest.parent.is_dir() and dest.suffix=='.glb'
    bpy.data.orphans_purge(do_recursive=True)
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(src))
    s=bpy.context.scene
    s.name='R21N1_exact'
    a,=[o for o in s.objects if o.type=='ARMATURE']
    assert len(a.data.bones)==65 and len(a.animation_data.nla_tracks)==53
    def dump(target):
        a.hide_set(False);a.data.pose_position='POSE';a.animation_data.action=None
        for t in a.animation_data.nla_tracks:t.mute=True
        for b in a.pose.bones:b.matrix_basis.identity()
        for o in s.objects:
            if o.type=='MESH' and o.data.shape_keys:
                k=o.data.shape_keys
                if k.animation_data:
                    k.animation_data.action=None
                    for t in k.animation_data.nla_tracks:t.mute=True
                for k1 in k.key_blocks[1:]:k1.value=0.
            o.select_set(o.type in ('ARMATURE','MESH'))
        bpy.context.view_layer.objects.active=a;s.frame_set(1);bpy.context.view_layer.update()
        assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,
             export_apply=False,export_animations=False,export_morph=True,export_morph_normal=True,
             export_all_vertex_colors=True,export_skins=True)
        bpy.ops.object.select_all(action='DESELECT')
    s.name='R21_sealed_neutral'
    dump(baseline)
    s.name='R21N1_exact'
    g=here.parents[1]/'docs/art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png'
    c=(here/'paint.py').read_text(encoding='utf-8')
    exec(compile(c,'paint.py','exec'),{'__name__':'kagari_r25_author','R25_GOAL':g,
                                      'R25_RECEIPT':out.with_suffix('.surface-receipt.json')})
    dump(out)
    print('R25_NATIVE_CONTROL',sha256(baseline.read_bytes()).hexdigest())
    print('R25_NATIVE_CANDIDATE',sha256(out.read_bytes()).hexdigest())
