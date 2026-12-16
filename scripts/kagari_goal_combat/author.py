"""Kagari additive preview actions, animation staging and Blender evidence."""
from pathlib import Path
import hashlib, json, math, sys
from bisect import bisect_right

import bpy
from mathutils import Matrix, Vector as V, Quaternion

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari'),str(HERE.parent),str(HERE)]
import kg_anim as A
import labcommon as L
from choreography import MOVES
import shoulder_clearance as CL

BASE='6011de3e735705ac4ebd76c292a07646e1d3d959c7078c36a676404b4a26f8b6'
FPS=30
BLENDER_FPS=24
ARM='Armature'
CAPE='K_Cape'
I=Matrix.Identity(4)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def sampled(rows,f,cubic=True):
    i=min(len(rows)-2,max(0,bisect_right([k[0] for k in rows],f)-1))
    a,b=rows[i],rows[i+1]
    x=(f-a[0])/(b[0]-a[0])
    cl=[0.,min(1.,max(0.,x)),1.]
    t=cl[1]
    # Piecewise easing is appropriate for strong held phase beats, but preserve
    # smoothly sweeping sword/foot paths across adjacent strike waypoints.
    def fblend(j,a_,b_):
        if isinstance(a_,tuple):
            return tuple(fblend(j,x_,y_) for x_,y_ in zip(a_,b_))
        if not cubic:return a_+(b_-a_)*t
        pm=rows[i-1][j] if i>0 else a[j]
        pp=rows[i+2][j] if i+2<len(rows) else b[j]
        # Tuples use the same C1 interpolant but at most a 10% in-interval overshoot.
        if isinstance(pm,tuple):
            h=t*t*(3-2*t)
            return a_+(b_-a_)*h
        def tangent(d,e):
            if d*e<=0:return 0.
            return 2*d*e/(d+e)
        m0=tangent(a_-pm,b_-a_)
        m1=tangent(b_-a_,pp-b_)
        return (2*t**3-3*t**2+1)*a_+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*b_+(t**3-t**2)*m1
    return [fblend(j,x,y) for j,(x,y) in enumerate(zip(a[1:],b[1:]),1)]

def channels(arm):
    return {p.name:(p.location.copy(),p.rotation_quaternion.copy(),p.scale.copy()) for p in arm.pose.bones}
def set_pose(arm,data):
    for n,(l,q,s) in data.items():
        p=arm.pose.bones[n];p.rotation_mode='QUATERNION'
        p.location=l;p.rotation_quaternion=q;p.scale=s
    bpy.context.view_layer.update()

def stage(arm,cap,name,f):
    for t in cap.data.shape_keys.animation_data.nla_tracks:t.mute=t.name!=name
    for t in arm.animation_data.nla_tracks:t.mute=t.name!=name
    for ob in ('K_Mantle','K_Outfit'):
        shape=bpy.data.objects[ob].data.shape_keys
        if shape and shape.animation_data:
            for t in shape.animation_data.nla_tracks:t.mute=t.name!=name
            if name not in MOVES:
                for v in shape.key_blocks:
                    if v.name!='Basis':v.value=0.
    bpy.context.scene.frame_set(math.floor(f),subframe=f-math.floor(f))
    bpy.context.view_layer.update()

def isolate(arm,cap):
    for o in (arm,cap.data.shape_keys):
        for t in o.animation_data.nla_tracks:t.mute=True;t.is_solo=False
        o.animation_data.action=None
    bpy.context.view_layer.update()

def put_global(p,q):
    rot=Matrix.Rotation(0,4,'X')
    rot=q.to_matrix().to_4x4()
    cur=p.matrix
    quat=cur.to_quaternion()
    delta=(q @ quat.inverted()).to_matrix().to_4x4()
    delta=delta @ cur
    delta.translation=cur.translation
    old_l,old_s=p.location.copy(),p.scale.copy()
    p.matrix=delta
    p.location=old_l;p.scale=old_s
    bpy.context.view_layer.update()

def rotate(p,yaw,lean,bank):
    q=Quaternion((0,0,1),math.radians(yaw)) @ Quaternion((1,0,0),math.radians(lean))
    q=q @ Quaternion((0,1,0),math.radians(bank))
    put_global(p,q @ p.matrix.to_quaternion())

def steer(p,c,aim):
    a=(c.head-p.head).normalized()
    b=(aim-p.head).normalized()
    if a.length>.5 and b.length>.5:put_global(p,a.rotation_difference(b) @ p.matrix.to_quaternion())

def two_bone(p,e,w,target,pole):
    """World-space endpoint; preserve bone lengths and choose bend via pole."""
    s=p.head.copy()
    a=(e.head-s).length
    b=(w.head-e.head).length
    delta=target-s
    dist=delta.length
    f=delta.normalized()
    d=min(a+b-.006,max(abs(a-b)+.022,dist))
    k=pole-s
    k-=f*k.dot(f)
    if k.length<1e-4:k=f.orthogonal()
    k.normalize()
    x=(a*a+d*d-b*b)/(2*d)
    elbow=s+f*x+k*math.sqrt(max(0,a*a-x*x))
    endpoint=s+f*d
    steer(p,e,elbow)
    steer(e,w,endpoint)
    return w.head.copy()

def basis(x,y):
    x=V(x).normalized();y=V(y)-x*V(y).dot(x)
    if y.length<.02:y=x.orthogonal()
    y.normalize()
    return Matrix((x,y,x.cross(y).normalized())).transposed().to_quaternion()

def offset(p,offset_):
    m=p.matrix.copy();m.translation+=V(offset_);p.matrix=m
    bpy.context.view_layer.update()

def arm_target(p,side,xyz,sword=None,leftbow=None):
    upper,lower,hand=(p[n+'_'+side] for n in ('upperarm','lowerarm','hand'))
    s=1 if side=='l' else -1
    shoulder=upper.head
    # Elbows stay to the actor's side and broadly below the shoulder, never
    # flip when arm extension follows through the centreline.
    pole=V((s*.58, .07, 1.01 if sword is None else 1.13))
    old=hand.matrix.to_quaternion()
    two_bone(upper,lower,hand,V(xyz),pole)
    if sword is not None:
        put_global(hand,basis(V(sword),(hand.head-lower.head).normalized()))
    elif leftbow is not None:
        put_global(hand,basis(V(leftbow),(hand.head-lower.head).normalized()))
    else:
        f=(hand.head-lower.head).normalized()
        yold=old@V((0,1,0))
        put_global(hand,yold.rotation_difference(f) @ old)
    return hand.matrix.copy()

def leg_target(p,side,xyz,q,pole):
    a,b,foot=(p[n+'_'+side] for n in ('thigh','calf','foot'))
    two_bone(a,b,foot,V(xyz),V(pole))
    put_global(foot,q)

def ordered(x):
    return [float(round(e,8)) for e in x]
def to_godot(v):
    # Conversion of coordinates used by Blender's official glTF exporter.
    return ordered((v[0],v[2],-v[1]))

def grip(hand,local=V((0.,.090,.010))):
    return hand @ local

def bone_data(action):
    return {f.data_path for f in L.action_fcurves(action)}

def nla(o,act,slot,name):
    d=o.animation_data_create()
    assert d.action==act
    d.action=None
    tr=d.nla_tracks.new();tr.name=name
    row=tr.strips.new(name,1,act);row.action_slot=slot
    row.blend_type='REPLACE';row.extrapolation='NOTHING';tr.mute=True
    return tr

def bake(arm,cap,specs,dest):
    sc=bpy.context.scene
    p=arm.pose.bones
    assert sc.render.fps==BLENDER_FPS and abs(sc.render.fps_base-1.)<1e-8
    shawl,shirt=CL.install()
    old=list(t.name for t in arm.animation_data.nla_tracks)
    shape=cap.data.shape_keys
    morph={b.name:b for b in shape.key_blocks if b.name!='Basis'}
    assert len(old)==45 and len(p)==65 and len(morph)==9
    stage(arm,cap,'Punch_Jab',1)
    guard=channels(arm)
    feet={s:p['foot_'+s].head.copy()+V((0,0,.014)) for s in ('l','r')}
    feet['r'].z=.0895;feet['l'].z=.0895
    footbasis={s:p['foot_'+s].matrix.to_quaternion() for s in ('l','r')}
    stage(arm,cap,'Sword_Attack',12)
    sword_fingers=channels(arm)
    stage(arm,cap,'Punch_Cross',8)
    fist_fingers=channels(arm)
    props={}; receipts={}
    prev={}
    for name,spec in specs.items():
        samples=[]; ckeys=[]; shoulder_weights=[]
        for f in range(spec['end']+1):
            data=None;c={k:0. for k in morph};row={}
            if spec['kind']=='retarget':
                sf,=sampled(spec['time'],f,False)
                stage(arm,cap,spec['source'],sf)
                data=channels(arm)
                c={k:b.value for k,b in morph.items()}
                # "New" means authored 30-Hz timing/exact posed stream derived
                # from the credited canonical source, not an unrelated new punch.
                side='l' if 'Lead' in name else 'r'
                row['strike_hand']=to_godot(p['hand_'+side].head)
            else:
                isolate(arm,cap);set_pose(arm,guard)
                a,b,yaw,lean,trans,bank=sampled(spec['keys'],f)
                offset(p['pelvis'],trans)
                rotate(p['pelvis'],yaw*.36,lean*.18,bank*.25)
                rotate(p['spine_01'],yaw*.39,lean*.38,bank*.38)
                rotate(p['spine_02'],yaw*.39,lean*.35,bank*.40)
                rotate(p['Head'],-yaw*.32,-lean*.26,-bank*.26)
                if spec['kind']=='bow':
                    hold=max(0.,min(1.,(f-7)/19.,(60-f)/21.))
                    rotate(p['Head'],45.*hold,3.*hold,-2.*hold)
                for s in ('l','r'):
                    xx=1 if s=='l' else -1
                    free=spec['kind']=='kick' and spec['side']==s
                    target=(V(a)+V((0.,0.,.0145))) if free else feet[s]
                    q=footbasis[s]
                    if free:
                        ang=-(b*.84)
                        if s=='l':q=Quaternion((0,1,0),math.radians(b*.85)) @ Quaternion((0,0,1),math.radians(-b*1.13)) @ q
                        else:q=Quaternion((1,0,0),math.radians(ang)) @ q
                    knee=(xx*.28,-.63,.52)
                    if free and s=='l':knee=(.76,-.5,.69)
                    if free and s=='r':knee=(-.14,-.86,.81)
                    leg_target(p,s,target,q,knee)
                    row['foot_'+s]=to_godot(p['foot_'+s].head)
                    if not free:
                        row['plant_error_'+s]=round((p['foot_'+s].head-target).length,7)
                if spec['kind']=='sword':
                    wrist=arm_target(p,'r',a,sword=b)
                    non=(.25+.095*abs(yaw)/28, -.25+.08*math.sin(math.radians(yaw*3)),1.21-abs(lean)*.005)
                    arm_target(p,'l',non)
                    center=grip(wrist)
                    h=wrist.to_3x3().col[0].normalized()
                    row.update(grip=to_godot(center),blade_dir=to_godot(h),tip=to_godot(center+h*.735))
                elif spec['kind']=='bow':
                    aim=(V(a)-V(b)).normalized()
                    if aim.length<.3:aim=V((1,-.18,.06)).normalized()
                    launch=V((.986,-.159,-.034)).normalized()
                    ready=V((.90,-.29,.18)).normalized()
                    # Once set, keep a consistent aim through the draw/release.
                    blend=min(1.,max(0.,(f-7.)/12.))
                    launch=ready.lerp(launch,blend).normalized()
                    north=V((0,0,1))
                    w0=arm_target(p,'l',a,leftbow=north)
                    w1=arm_target(p,'r',b)
                    ar=grip(w0);dt=grip(w1,V((0,.072,.009)))
                    row.update(grip=to_godot(ar),draw=to_godot(dt),aim=to_godot(launch),
                               release=spec['release'])
                else:
                    y=-.20-max(0.,-lean)*.005
                    arm_target(p,'l',(.14-max(0.,yaw)*.002,y,1.353+abs(bank)*.002))
                    arm_target(p,'r',(-.23-max(0.,bank)*.006,y+.05,1.321-abs(bank)*.001))
                sample=sword_fingers if spec['kind']=='sword' else fist_fingers
                for n in p.keys():
                    if n.split('_')[0] in ('index','middle','pinky','ring','thumb'):
                        p[n].rotation_quaternion=sample[n][1]
                bpy.context.view_layer.update()
                data=channels(arm)
                envelope=math.sin(math.pi*f/spec['end'])**2
                e=.285 if spec['kind']=='kick' else .105
                if spec['kind']=='bow':e=.335
                if 'Diag_RL' in name:e=.235
                c['AirLoad']=.48+e*envelope
                c['LongLagPos']=max(0,yaw)/36*.11*envelope
                c['LongLagNeg']=max(0,-yaw)/36*.11*envelope
                c['V12_UpperGuard']=.25*envelope if spec['kind']=='bow' else .10*envelope
            samples.append(data);ckeys.append(c);shoulder_weights.append(CL.at_pose(arm));row['frame']=f
            for side in ('l','r'):
                for m in ('hand','foot'):
                    row[m+'_'+side]=to_godot(p[m+'_'+side].head)
            row['t']=round(f/FPS,9)
            props.setdefault(name,[]).append(row)
        isolate(arm,cap)
        act=bpy.data.actions.new(name);act.use_fake_user=True
        ad=arm.animation_data;ad.action=act
        for f,data in enumerate(samples):
            for p_ in arm.pose.bones:
                n=p_.name;l,q,s=data[n]
                if (name,n) in prev and prev[name,n].dot(q)<0:q=-q
                prev[name,n]=q.copy()
                p_.rotation_mode='QUATERNION'
                p_.location=l;p_.rotation_quaternion=q;p_.scale=s
                for field in ('location','rotation_quaternion','scale'):
                    p_.keyframe_insert(data_path=field,frame=1.+f*BLENDER_FPS/FPS,group=n)
        slot=ad.action_slot
        for fc in L.action_fcurves(act):
            for k in fc.keyframe_points:k.interpolation='LINEAR'
        assert len(bone_data(act))==65*3
        nla(arm,act,slot,name)
        action=bpy.data.actions.new(name+'_Cape');action.use_fake_user=True
        shape.animation_data.action=action
        for f,k in enumerate(ckeys):
            for n,b in morph.items():
                b.value=k[n];b.keyframe_insert(data_path='value',frame=1.+f*BLENDER_FPS/FPS)
        for fc in L.action_fcurves(action):
            for k in fc.keyframe_points:k.interpolation='LINEAR'
        nla(shape,action,shape.animation_data.action_slot,name)
        for tag,asset,keys in [('Shoulders',shawl,CL.KEYS),('Sleeves',shirt,CL.SLEEVE)]:
            act_=bpy.data.actions.new(name+'_'+tag);act_.use_fake_user=True
            ad_=asset.animation_data_create();ad_.action=act_
            for f,k in enumerate(shoulder_weights):
                for src_key,dst_key in zip(CL.KEYS,keys):
                    node=asset.key_blocks[dst_key];node.value=k[src_key]
                    node.keyframe_insert(data_path='value',frame=1.+f*BLENDER_FPS/FPS)
            for fc in L.action_fcurves(act_):
                for k in fc.keyframe_points:k.interpolation='LINEAR'
            nla(asset,act_,ad_.action_slot,name)
        receipts[name]={k:v for k,v in spec.items() if k not in ('keys','time')}
        print('KGR_ACTION_BUILT',name,spec['end']+1,flush=True)
    manifest={'fps':FPS,'facing':'Blender -Y / Godot +Z / anatomical left +X',
        'clips':receipts,'sample_data':props,'existing':old,
        'props_are_non_gameplay_previews':True}
    (dest/'motion.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest

def prepare_native(arm,cap):
    shape=cap.data.shape_keys
    for o in (arm,shape,bpy.data.objects['K_Mantle'].data.shape_keys,bpy.data.objects['K_Outfit'].data.shape_keys):
        ad=o.animation_data
        ad.action=None
        for t in list(ad.nla_tracks):
            if t.name not in MOVES:
                ad.nla_tracks.remove(t);continue
            t.mute=False;t.is_solo=False
            st,=t.strips
            end=MOVES[t.name]['end']+1
            for fc in L.action_fcurves(st.action):
                for k in fc.keyframe_points:
                    k.co.x=round((k.co.x-1)*FPS/BLENDER_FPS)+1
                fc.update()
            st.action_frame_start=1.;st.action_frame_end=float(end)
            st.frame_start=1.;st.frame_end=float(end);st.scale=1.
            assert abs(st.action_frame_end-st.frame_end)<1e-6
    sc=bpy.context.scene;sc.render.fps=FPS
    sc.frame_start=1;sc.frame_end=max(x['end'] for x in MOVES.values())+1
    sc.frame_set(1)

def native(arm,cap,filename):
    prepare_native(arm,cap)
    result=bpy.ops.export_scene.gltf(filepath=str(filename),export_format='GLB',
        export_apply=False, export_skins=True,export_animations=True,
        export_animation_mode='NLA_TRACKS',export_optimize_animation_size=False,
        export_morph=True,export_morph_normal=True,export_image_format='AUTO',
        export_texcoords=True,use_visible=True,use_selection=False)
    assert 'FINISHED' in result and filename.stat().st_size>1_000_000

def main():
    import argparse
    a=argparse.ArgumentParser()
    a.add_argument('baseline',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--look',action='store_true')
    args=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    origin=args.baseline.resolve();dest=args.out.resolve()
    assert digest(origin)==BASE and bpy.app.version[:3]==(5,0,1)
    dest.mkdir(parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(origin))
    sc=bpy.context.scene;arm=bpy.data.objects[ARM];cap=bpy.data.objects[CAPE]
    if args.look:
        import look
        look.apply(dest)
    bake(arm,cap,MOVES,dest)
    stage(arm,cap,'Idle_Loop',1.)
    sc.frame_start=1;sc.frame_end=61
    bpy.context.preferences.filepaths.save_version=0
    txt=bpy.data.texts.new('START HERE // KAGARI BASIC MOTION SET')
    txt.write('''Kagari model & basic game animations. Asset Lab only.
Original timeline stays 24fps. New source tracks key at 0.8 Blender frames
per sample; the export samples the exact same intended timings at 30Hz.
Mute Idle and select the same KGR_* NLA track on Armature and K_Cape / K_Mantle / K_Outfit keys to edit.
Motion JSON gives game-view prop staging. Props are separate scratch assets,
not gameplay or automatically visible in every model action.
''')
    for i in bpy.data.images:
        if i.type=='IMAGE' and i.size[0] and not i.packed_file:i.pack()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/'KAGARI_GOAL_COMBAT_V1.blend'),compress=True)
    native(arm,cap,dest/'native.glb')

if __name__=='__main__':main()
