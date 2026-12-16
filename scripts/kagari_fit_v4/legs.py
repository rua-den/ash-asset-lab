"""Lower-body-only refit of the eight exact K game motions."""
from pathlib import Path
import math,json,sys
import bpy
from mathutils import Vector as V,Quaternion
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_goal_combat'),str(HERE.parent/'kagari'),str(HERE.parent)]
import author as A
import labcommon as L
from choreography import MOVES

NAMES={n+'_'+s for s in ('l','r') for n in ('thigh','calf','foot','ball','ball_leaf')}
FLOOR=-.017
STILL={'l':(.159,-.128,.089),'r':(-.167,.187,.089)}
KICK_POS={
'r':[(0,(-.167,.187,.089),0.,-10.,0.),
     (4,(-.173,.119,.101),4.,-10.,0.),
     (9,(-.129,-.018,.305),-17.,-8.,0.),
     (12,(-.127,-.183,.568),-13.,-6.,0.),
     (16,(-.141,-.859,.882),-13.,-7.,1.),
     (18,(-.136,-.822,.879),-10.,-6.,1.),
     (23,(-.142,-.183,.545),-14.,-7.,0.),
     (27,(-.152,-.005,.244),-9.,-8.,0.),
     (31,(-.164,.144,.118),-4.,-10.,0.),
     (35,(-.167,.187,.089),0.,-10.,0.)],
'l':[(0,(.159,-.128,.089),0.,9.,0.),
     (5,(.149,-.138,.123),2.,13.,0.),
     (11,(.256,-.221,.451),-12.,24.,0.),
     (15,(.485,-.182,.702),-9.,53.,0.),
     (19,(.828,-.109,.883),-7.,79.,1.),
     (21,(.813,-.104,.860),-8.,78.,1.),
     (26,(.392,-.186,.56),-15.,44.,0.),
     (31,(.226,-.162,.284),-9.,27.,0.),
     (36,(.159,-.130,.119),-2.,13.,0.),
     (39,(.159,-.128,.089),0.,9.,0.)]}

def vector(v):return [round(float(x),8)for x in v]
def boot_indices(o):
    hit={}
    for s,k in [('l',1.),('r',-1.)]:
        data=[v for v in o.data.vertices if v.co.x*k>.016 and v.co.z<.026]
        assert len(data)>80
        heel=[v.index for v in data if v.co.y>.052]
        ball=[v.index for v in data if v.co.y<-.060]
        assert len(heel)>10 and len(ball)>10
        hit[s]=(heel,ball)
    return hit

def sole(ob,index):
    dg=bpy.context.evaluated_depsgraph_get()
    out={}
    ev=ob.evaluated_get(dg)
    me=ev.to_mesh()
    for s,rr in index.items():
        pos=[[(ev.matrix_world@me.vertices[i].co)for i in row]for row in rr]
        data=[sorted(z.z for z in v) for v in pos]
        out[s]=[min(a)for a in data]
    ev.to_mesh_clear()
    return out

def rot(pelvis,angle,pitch,roll):
    z=Quaternion((0,0,1),math.radians(angle))
    x=Quaternion((1,0,0),math.radians(pitch))
    y=Quaternion((0,1,0),math.radians(roll))
    return z@x@y@pelvis

def align_segment(p,along,x):
    rest=p.bone.matrix_local.to_quaternion()
    a=rest@V((0,1,0))
    local_x=rest.inverted()@V((1,0,0))
    q=a.rotation_difference(along)@rest
    shift=q@local_x
    shift-=along*shift.dot(along)
    want=x-along*x.dot(along)
    if shift.length>.01 and want.length>.01:
        shift.normalize();want.normalize()
        q=Quaternion(along,math.atan2((shift.cross(want)).dot(along),shift.dot(want)))@q
    A.put_global(p,q)

def two_joint(p,s,target,pole,footq):
    fem,tib,foot=(p[n+'_'+s]for n in ('thigh','calf','foot'))
    head=fem.head.copy()
    l1=(tib.head-head).length
    l2=(foot.head-tib.head).length
    d=target-head;n=d.normalized()
    distance=min(l1+l2-.010,max(abs(l1-l2)+.030,d.length))
    forward=pole-n*pole.dot(n)
    if forward.length<1e-4:forward=n.orthogonal()
    forward.normalize()
    proj=(l1*l1-l2*l2+distance*distance)/(2*distance)
    elbow=head+n*proj+forward*math.sqrt(max(0,l1*l1-proj*proj))
    end=head+n*distance
    a=(elbow-head).normalized()
    b=(end-elbow).normalized()
    lateral=forward.cross(n).normalized()
    # For normal nearly vertical legs this is anatomical +X. A swing
    # angle beyond 45 uses the planted ankle basis instead of inheriting
    # the old exported calf's axial roll.
    lateral0=footq@(foot.bone.matrix_local.to_quaternion().inverted()@V((1.,0,0)))
    if lateral.dot(lateral0)<0:lateral=-lateral
    lateral=lateral.lerp(lateral0,.37).normalized()
    align_segment(fem,a,lateral)
    align_segment(tib,b,lateral)
    A.put_global(foot,footq)
    for key in ('ball','ball_leaf'):
        b=p[key+'_'+s]
        b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion()
    bpy.context.view_layer.update()

def measure(p,boot,index):
    datum={}
    phases=sole(boot,index)
    for s in ('l','r'):
        hip,knee,ankle,toe=(p[a+'_'+s].head for a in ('thigh','calf','foot','ball'))
        datum[s]={'ankle':vector(ankle),'knee':vector(knee),'toe':vector(toe),
                  'knee_flex_deg':round(math.degrees((knee-hip).angle(ankle-knee)),4),
                  'sole_z':phases[s]}
    return datum

def bake(arm,cape,manifest):
    scene=bpy.context.scene
    boot=bpy.data.objects['K_Boots'];index=boot_indices(boot)
    p=arm.pose.bones
    start_pose={s:arm.data.bones['foot_'+s].matrix_local.to_quaternion() for s in ('l','r')}
    receipts={}
    for name,sp in MOVES.items():
        tr=arm.animation_data.nla_tracks[name]
        action=tr.strips[0].action
        records=[];stage_before=[];vals=[]
        for f in range(sp['end']+1):
            time=1.+.8*f
            A.stage(arm,cape,name,time)
            initial=A.channels(arm)
            stage_before.append(measure(p,boot,index))
            expected={b.name:b.matrix.copy() for b in p if b.name not in NAMES and b.name!='root'}
            tr.mute=True
            A.set_pose(arm,initial)
            envelope=math.sin(math.pi*f/sp['end'])**2
            high=.054+.025*envelope if sp['kind']=='kick' else .040
            A.offset(p['pelvis'],(0,0,high))
            stages={}
            for s,k in [('l',1.),('r',-1.)]:
                pos=V(STILL[s]);yaw=9.5*k;pitch=roll=0.
                plant=True
                if sp['kind']=='kick' and sp['side']==s:
                    pos,pitch,yaw,e=A.sampled(KICK_POS[s],f)
                    pos=V(pos);plant=f in (0,sp['end'])
                    if e>.01:
                        hip=p['thigh_'+s].head
                        direction=(pos-hip).normalized()
                        # Clear extension without hyperextending the knee.
                        pos=pos.lerp(hip+direction*.854,e*.96)
                elif sp['kind']=='retarget' and s=='r' and 'Rear' in name:
                    lift=.021*math.sin(math.pi*min(1.,max(0.,(f-4)/18)))**2
                    pos.z+=lift;pitch=math.degrees(lift/.15)
                    yaw-=8.*lift/.021
                    plant=False if lift>.003 else True
                toe_forward=V((math.sin(math.radians(yaw)),-math.cos(math.radians(yaw)),0))
                if sp['kind']=='kick' and sp['side']==s:
                    pole=(toe_forward+V((0,0,.32+max(0.,pos.z-.4)*.75))).normalized()
                else:
                    pole=(toe_forward+V((.045*k,0,.04))).normalized()
                q=rot(start_pose[s],yaw,pitch,roll)
                two_joint(p,s,pos,pole,q)
                stages[s]=(plant,pos,pole,q)
            for _ in range(2):
                samples=sole(boot,index)
                for s,(plant,pos,pole,q)in stages.items():
                    if not plant:continue
                    z=min(samples[s])
                    error=FLOOR-z
                    if abs(error)>.0004:
                        pos.z+=error
                        two_joint(p,s,pos,pole,q)
            out=measure(p,boot,index)
            for s,row in out.items():
                row['planned_plant']=bool(stages[s][0])
            max_delta=0.
            for n,old in expected.items():
                mat=p[n].matrix
                delta=mat.translation-old.translation-V((0,0,high))
                max_delta=max(max_delta,delta.length, (mat.to_3x3()-old.to_3x3()).col[0].length)
            assert max_delta<4e-5,(name,f,max_delta)
            row=manifest['sample_data'][name][f]
            for k in ('grip','tip','draw','hand_l','hand_r','strike_hand'):
                if k in row:row[k][1]=round(row[k][1]+high,8)
            for s in ('l','r'):row['foot_'+s]=A.to_godot(p['foot_'+s].head)
            vals.append(A.channels(arm))
            records.append(out)
        changes=0
        prev={}
        for fc in L.action_fcurves(action):
            d=fc.data_path
            if not d.startswith('pose.bones["'):continue
            n=d.split('"')[1]
            kind=d.rsplit('.',1)[-1]
            if n not in NAMES and not (n=='pelvis' and kind=='location'):continue
            if n in NAMES and kind!='rotation_quaternion':continue
            assert len(fc.keyframe_points)==len(vals),(name,n,kind,len(fc.keyframe_points),len(vals))
            col=fc.array_index
            for f,k in enumerate(fc.keyframe_points):
                assert abs(k.co.x-(1+.8*f))<8e-5
                # Keep each quaternion in the previous sample's hemisphere.
                q=vals[f][n][1]
                if kind=='rotation_quaternion':
                    if (n,f) not in prev:
                        old=prev.get((n,f-1))
                        prev[n,f]=(-q if old is not None and old.dot(q)<0 else q)
                    k.co.y=prev[n,f][col]
                else:
                    k.co.y=vals[f][n][0][col]
            fc.update();changes+=1
        assert changes==len(NAMES)*4+3,(name,changes)
        receipts[name]={'before':stage_before,'after':records,'changed_fcurves':changes}
        print('KGR_LEGS',name,'frame_count',len(records),flush=True)
    manifest['rig_rebake']={'original_upper_rotations_and_timing':True,
          'pelvis_extra_vertical_support_motion_only':True,'floor_m':FLOOR}
    return receipts
