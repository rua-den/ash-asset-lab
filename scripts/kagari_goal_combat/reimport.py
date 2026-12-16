"""Fresh-process Blender import: check own saved deliverable, not author memory."""
import bpy,json,sys,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from choreography import MOVES
import labcommon as L

def main(glb,expected,out):
    assert hashlib.sha256(glb.read_bytes()).hexdigest()==expected
    assert bpy.app.version[:3]==(5,0,1)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(glb))
    arm,=[x for x in bpy.context.scene.objects if x.type=='ARMATURE']
    cape,=[x for x in bpy.context.scene.objects if x.type=='MESH' and x.data.shape_keys and 'V12_FastCurtain' in x.data.shape_keys.key_blocks]
    assert len(arm.data.bones)==65 and len(cape.data.shape_keys.key_blocks)==10
    clips={t.name:t for t in arm.animation_data.nla_tracks}
    assert len(clips)==53 and set(clips)=={t.name for t in cape.data.shape_keys.animation_data.nla_tracks}
    results={}
    for name,spec in MOVES.items():
        if name not in clips:
            with_suffix=[k for k in clips if k.startswith(name+'_')]
            assert len(with_suffix)==1,(name,list(clips))
            item=clips[with_suffix[0]]
        else:item=clips[name]
        z,=item.strips
        frames=z.action_frame_end-z.action_frame_start
        # Factory import uses 24 fps. Verify elapsed seconds rather than assuming scene's fps.
        sc=bpy.context.scene
        seconds=frames*sc.render.fps_base/sc.render.fps
        assert abs(seconds-spec['end']/30.)<3e-5,(name,seconds)
        results[name]=seconds
    receipt={'candidate_sha256':expected,'Blender':bpy.app.version_string,
        'bones':len(arm.data.bones),'clips':len(clips),'new_duration_s':results,
        'embedded_image_count':sum(bool(x.packed_file) for x in bpy.data.images)}
    out.write_text(json.dumps(receipt,indent=2)+'\n')
    print('KGR_BLENDER_REIMPORT_OK',len(clips),len(results),expected,flush=True)

if __name__=='__main__':
    p,s,o=sys.argv[sys.argv.index('--')+1:]
    main(Path(p),s,Path(o))
