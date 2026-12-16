"""Provisional cloak geometry fitting against owner's two locked studies.
This changes K_Cape geometry/shape targets only; no shared textures/rig.
"""
from argparse import ArgumentParser
import hashlib,json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari'),str(HERE.parent)]
import kg_common as C
import labcommon as L
sys.path.insert(0,str(HERE))
from channels import AIR_WINDOWS,floor_at

R2_BLEND="91e900d506220a572b6b1af7ec3de065fcebbfe6a0669a11871951cd9f2edb07"
R2_GLB="e288dc4c63bf32c91237f89f156eef7350faf00fcfa30fa0386d67236e4addb6"
NX,NY=43,31

def standing(u,t,source):
    """B: 4 lazily opening folds and a near-cuff side/lower rear hem."""
    l=C.smoothstep(.145,.43,t)
    w=.124+.222*t**.84
    fold=.66*math.sin(math.pi*(3.26*u+.17+.26*t)) + .34*math.sin(math.pi*(5.02*u-.14+.26*t))
    y=.16+.143*t+.032*math.sin(math.pi*t)+(.008+.057*t**1.25)*fold
    y-=.034*u*u*C.smoothstep(.17,.85,t)+.022*math.exp(-((t-.47)/.23)**2)
    hem=.363+.117*abs(u)**1.75-.021*math.cos(math.pi*(2.28*u+.09))+.013*u
    z=C.lerp(1.462,hem,t)
    shoulder_turn=math.exp(-((t-.237)/.094)**2)*C.smoothstep(.62,1.,abs(u))
    y+=.098*shoulder_turn+.043*C.smoothstep(.745,1.,t)
    b=Vector((w*u-.023*t*t+.007*t*math.sin(math.pi*u)-.058*u*shoulder_turn,y,z))
    return source.lerp(b,l)

def meridian(column,u,focus,pitch,extra=0.):
    """C: turn each longitudinal segment while preserving its rest length."""
    grid=[column[0].copy()]
    for j,(a,b) in enumerate(zip(column,column[1:]),start=1):
        t=(j-.5)/(len(column)-1)
        delta=b-a
        label=C.smoothstep(.105,.76,t)
        x=delta.x + u *focus*label/(len(column)-1)
        L=delta.length
        if abs(x)>.7*L:x=math.copysign(.7*L,x)
        # Bend ramp starts under the mantle, then gradually opens before
        # soft curls at the trailing hem (never a rigid horizontal sheet).
        base=math.atan2(delta.y,-delta.z)
        wing=pitch*(.95-.062*abs(u))*C.smoothstep(.095,.54,t)+extra*C.smoothstep(.58,.92,t)
        tight=.221*math.cos(math.pi*(2.28*u+.21*t))*C.smoothstep(.33,1,t)
        tip=-.13*C.smoothstep(.86,1,t)
        theta=base*(1-.37*label)+wing+tight+tip
        yz=math.sqrt(max(0,L*L-x*x))
        grid.append(grid[-1]+Vector((x,yz*math.sin(theta),-yz*math.cos(theta))))
    return grid

def run():
    ap=ArgumentParser()
    ap.add_argument('--baseline',required=True,type=Path)
    ap.add_argument('--glb-lock',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--fast',action='store_true')
    p=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    for f,sha in ((p.baseline,R2_BLEND),(p.glb_lock,R2_GLB)):
        assert hashlib.sha256(f.read_bytes()).hexdigest()==sha, f.name
    p.out.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(p.baseline.resolve()))
    assert bpy.app.version[0]==5
    ob=bpy.data.objects['K_Cape']
    keys=ob.data.shape_keys
    basis=keys.key_blocks['Basis']
    old={s.name:[x.co.copy() for x in s.data] for s in keys.key_blocks}
    assert len(basis.data)==NX*NY
    us=[i/(NX-1)*2-1 for i in range(NX)]
    rest=[standing(us[i],j/(NY-1),old['Basis'][j*NX+i]) for j in range(NY) for i in range(NX)]
    # Upper tab correction measured against actual assigned limb transforms.
    # It vanishes on the attachment and lower train and is applied equally
    # to all morph positions so no new pose-dependent discontinuity is added.
    bias=[]
    for j in range(NY):
        t=j/(NY-1)
        for u in us:
            w=C.smoothstep(.07,.157,t)*math.exp(-((t-.205)/.117)**2)*C.smoothstep(.47,1.,abs(u))
            bias.append(Vector((-math.copysign(.030*w,u),.035*w,0.)))
    basis.data.foreach_set('co',[x for a,d in zip(rest,bias) for x in a+d])
    for idx,v in enumerate(ob.data.vertices):
        v.co=rest[idx]+bias[idx]
    pitch=.845
    # Rehydrate a soft opening against C without stretching down the fabric.
    fold_run=[meridian(rest[i::NX],u,.288,pitch) for i,u in enumerate(us)]
    hem_release=[meridian(rest[i::NX],u,.288,pitch,extra=.54) for i,u in enumerate(us)]
    for key in list(keys.key_blocks)[1:]:
        dest=[]
        for k,b in enumerate(rest):
            i,j=k%NX,k//NX
            t=j/(NY-1)
            old_delta=old[key.name][k]-old['Basis'][k]
            if key.name=='AirLoad':
                dest.append(fold_run[i][j])
            elif key.name=='BrakeLift':
                dest.append(b+hem_release[i][j]-fold_run[i][j])
            else:
                dest.append(b+old_delta*(.70 if key.name.startswith('Long') else .78))
        key.data.foreach_set('co',[x for v,d in zip(dest,bias) for x in v+d])
    # Jog needs more rear lift than the first fitting at its two high
    # trailing-foot poses. Keep all frame positions, loop endpoints and
    # the 65-bone rig. Only the AirLoad cape channel's amplitude changes.
    for tr in keys.animation_data.nla_tracks:
        for channel in L.action_fcurves(tr.strips[0].action):
            is_air=channel.data_path=='key_blocks["AirLoad"].value'
            is_clear=channel.data_path=='key_blocks["BrakeLift"].value'
            if not is_air and not (is_clear and (tr.name=='Jog_Fwd_Loop' or tr.name.startswith('Sword_Attack'))):continue
            if is_air and tr.name in AIR_WINDOWS:
                # Neutral clips may only have two endpoint keys; add authored
                # AirLoad samples within the *unchanged* existing clip domain.
                coords=[(float(k.co.x),float(k.co.y)) for k in channel.keyframe_points]
                boundaries={round(x,5) for x,_ in coords}
                left=min(x for x,_ in coords)
                right=max(x for x,_ in coords)
                new_points=[(x,float(channel.evaluate(x))) for x in
                            range(math.ceil(left),math.floor(right)+1)
                            if round(x,5) not in boundaries]
                for x,y in new_points:
                    k=channel.keyframe_points.insert(x,y,options={'FAST'})
                    k.interpolation='LINEAR'
            for frame in channel.keyframe_points:
                old=frame.co.y
                if tr.name=='Jog_Fwd_Loop':
                    if is_air:
                        new=.875+.37*(old-.66)
                    else:
                        # Two authored, periodic heel-clearance pulses.
                        # Both authored endpoints evaluate identically.
                        phase=((frame.co.x-1.)/22.)%1.
                        d=lambda center: min(abs(phase-center),1.-abs(phase-center))
                        new=.93*max(math.exp(-((d(.043))/.107)**4),
                                    math.exp(-((d(.529))/.109)**4))
                elif tr.name.startswith('Sword_Attack'):
                    new=.145+.52*old if is_air else max(old,.87*math.exp(-((frame.co.x-24.)/2.38)**4))
                elif is_air and tr.name in AIR_WINDOWS:
                    new=max(old,floor_at(tr.name,frame.co.x))
                else:continue
                frame.co.y=new
                frame.handle_left.y+=new-old
                frame.handle_right.y+=new-old
            channel.update()
    ob.data.update()
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    out=p.out/'KAGARI_CLOAK_V1_1.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    print('CLOAK_FIT',out.name,len(ob.data.vertices),flush=True)
    if not p.fast:
        for tracks in (ob.parent.animation_data.nla_tracks,keys.animation_data.nla_tracks):
            for track in tracks:track.mute=False
        glb=p.out/'native_blender5.glb'
        bpy.ops.export_scene.gltf(filepath=str(glb.resolve()),export_format='GLB',
             export_apply=False, export_skins=True, export_animations=True,
             export_animation_mode='NLA_TRACKS', export_morph=True, export_morph_normal=True,
             export_image_format='AUTO', use_visible=True,use_selection=False)
        print('CLOAK_NATIVE_GLTF',glb.stat().st_size,flush=True)

if __name__=='__main__':
    run()

