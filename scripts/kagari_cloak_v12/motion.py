"""Direct Blender footage from periodic cloak and actual body tracks.
For a deterministic 10-cycle loop encode each phase once; runtime verifies
10 real consecutive loops separately, so the video replay is not the test.
"""
from argparse import ArgumentParser
from math import ceil
from pathlib import Path
import sys
import bpy
from mathutils import Matrix

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_cloak_v11'))
from render import setup,look

def main():
    ap=ArgumentParser()
    ap.add_argument('--blend',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--mode',choices=('loop','transition'),required=True)
    ap.add_argument('--clip',default='Jog_Fwd_Loop')
    ap.add_argument('--w',type=int,default=1920)
    ap.add_argument('--h',type=int,default=1080)
    ap.add_argument('--samples',type=int,default=9)
    ap.add_argument('--pilot',action='store_true')
    ap.add_argument('--eevee',action='store_true')
    ap.add_argument('--workbench',action='store_true')
    ap.add_argument('--resume',action='store_true',help='Reuse already captured exact frames if present')
    ap.add_argument('--audit-only',action='store_true',help='Measure evaluated contacts instead of rendering')
    ap.add_argument('--preview-rate',action='store_true',help='Half-rate transition and one frame per canonical run pose')
    p=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    p.out.mkdir(parents=True,exist_ok=p.resume)
    import hashlib
    bind=p.out/'input-sha256.txt'
    h=hashlib.sha256(p.blend.read_bytes()).hexdigest()
    if bind.exists():assert bind.read_text().strip()==h
    else:bind.write_text(h+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(p.blend.resolve()))
    sc,cam=setup(p.w,p.h,p.samples)
    if p.eevee:
        sc.render.engine="BLENDER_EEVEE"
        sc.eevee.taa_render_samples=16
    if p.workbench:
        sc.render.engine='BLENDER_WORKBENCH'
        vp=sc.display.shading
        vp.light='STUDIO';vp.color_type='TEXTURE'
        vp.show_cavity=True;vp.cavity_type='BOTH'
        vp.show_shadows=False;vp.show_specular_highlight=False
        vp.background_type='WORLD'
        sc.world.color=(.145,.145,.145)
        sc.display.render_aa='FXAA'
    look(sc,cam,129.,3.,.858,2.10)
    c=bpy.data.objects['K_Cape'];arm=c.parent
    keys=c.data.shape_keys
    by={t.name:t for t in arm.animation_data.nla_tracks}
    by_c={t.name:t for t in keys.animation_data.nla_tracks}
    def reset(name,t):
        for bank in (by,by_c):
            for x in bank.values():x.is_solo=False
            for k,x in bank.items():x.mute=k!=name
            bank[name].is_solo=True
        i=int(t)
        sc.frame_set(i,subframe=t-i)
        bpy.context.view_layer.update()
    audit_rows=[]
    def capture(i):
        if p.audit_only:
            from audit import CONTACT_PARTS,surface,self_hits
            dg=bpy.context.evaluated_depsgraph_get()
            cloak=surface(c,dg)
            hits={name:len(cloak.tree.overlap(surface(bpy.data.objects[name],dg).tree))
                  for name in CONTACT_PARTS if bpy.data.objects.get(name)}
            audit_rows.append({'frame':i,'contacts':hits,'self_pairs':self_hits(cloak)})
            return
        path=(p.out/('frame_%04d.png'%i)).resolve()
        if p.resume and path.exists() and path.stat().st_size>1024:return
        sc.render.filepath=str(path)
        assert bpy.ops.render.render(write_still=True)=={'FINISHED'} and path.stat().st_size>1024
        print('CLOAK_MOVIE_FRAME',i,flush=True)
    if p.mode=='loop':
        # Canonical frame-domain data. The last frame at exactly length is
        # not duplicated at the seam. Adjust step uniformly to cover cycle
        # once while keeping video playback rate exactly 24 fps.
        span=by[p.clip].strips[0].frame_end-1
        n=ceil(span)*(1 if p.preview_rate else 4)
        stride=span/n
        notes={'clip':p.clip,'phase_frames':n,'source_period_frames':span,'playback_fps':24}
        subset=range(n) if not p.pilot else [0,n//8,n//2,n-1]
        for i in subset:
            reset(p.clip,1.+i*stride)
            capture(i)
    else:
        # Preview an ordinary pose crossfade, not a new production clip.
        # Blend the source channels transiently on identical skeleton; no
        # keyframe is inserted or exported. Separate Godot run validates
        # its animation mixer with unchanged body tracks.
        baseline='Idle_Loop'; motion='Sprint_Loop'
        for i in range(0,91,2 if p.preview_rate else 1) if not p.pilot else [0,13,28,53,62,76,88]:
            if i<11:reset(baseline,1.+i)
            elif 21<=i<54:reset(motion,1.+((i-11)%16))
            elif i>=64:reset(baseline,1.+((i-54)%60))
            else:
                x=(i-11)/10. if i<21 else 1.-(i-54)/10.
                reset(baseline,1.+(i%60 if i<21 else (i-54)%60))
                b_pose=[pb.matrix_basis.decompose() for pb in arm.pose.bones]
                b_weights=[k.value for k in keys.key_blocks]
                reset(motion,1.+((i-11)%16))
                r_pose=[pb.matrix_basis.decompose() for pb in arm.pose.bones]
                r_weights=[k.value for k in keys.key_blocks]
                for bank in (by,by_c):
                    for track in bank.values():track.is_solo=False;track.mute=True
                for pb,p0,p1 in zip(arm.pose.bones,b_pose,r_pose):
                    p0o,p0q,p0s=p0;p1o,p1q,p1s=p1
                    pb.matrix_basis=Matrix.LocRotScale(p0o.lerp(p1o,x),p0q.slerp(p1q,x),p0s.lerp(p1s,x))
                for j,k in enumerate(keys.key_blocks):k.value=(1-x)*b_weights[j]+x*r_weights[j]
                bpy.context.view_layer.update()
            capture(i//2 if p.preview_rate and not p.pilot else i)
        notes={'clip':'idle -> sprint -> idle','phase_frames':46 if p.preview_rate else 91,'playback_fps':12 if p.preview_rate else 24,'blend_seconds':10./24}
    import json
    if p.audit_only:notes['body_contact_audit']=audit_rows
    (p.out/'receipt.json').write_text(json.dumps(notes,indent=2)+'\n')
if __name__=='__main__':
    main()

