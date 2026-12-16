"""Tailor the verified Kagari R1 cape and bake secondaries into the stock clips.
No dynamic modifier, extra joint, Godot-only shader, or change to authored joint keys.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import struct

import bpy
from mathutils import Vector
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_r1'),str(HERE.parent/'kagari'),str(HERE.parent)]
import cloth
import kg_common as C
import kg_anim as A
import kg_materials as KM
import labcommon as L

R1_SHA='13da4c7b1bc19dd43f7951839823542c0da5591e367c05c3ab1971dd7eb52c45'
TAU=math.tau
SS=C.smoothstep
lerp=C.lerp
sin,cos,pi=math.sin,math.cos,math.pi
KEYS=('AirLoad','LongLagPos','LongLagNeg','CurlPos','CurlNeg','BrakeLift')
# (mean lift, wave amplitude, curl amplitude, discrete waves/locomotion cycle)
LOOPS={'Idle_Loop': (.0,.052,.046,1),
       'Walk_Loop': (.19,.38,.27,1),'Walk_Formal_Loop': (.13,.29,.22,1),
       'Jog_Fwd_Loop':(.74,.72,.56,1),'Sprint_Loop':(1.0,.91,.79,1),
       'Crouch_Fwd_Loop':(.29,.35,.25,1),'Crouch_Idle_Loop':(.17,.09,.07,1)}
ONESHOTS={'Sword_Attack','Sword_Attack_RM','Jump_Start','Jump_Land'}

def cape_fitting(u,t):
    """Calf-length scalloped V hem. Broad return at the shoulders hidden by yoke."""
    w=.126+.272*t**.88
    v=u + .086*t*(1-u*u)
    band=(.51*sin(v*3.86*pi+.18)+.34*sin(v*6.15*pi+1.4*t)+.15*sin(v*9.0*pi-2.3*t))
    d=(.008+.044*t**1.55)*band
    hem=SS(.64,1,t)
    y=.158+.127*t+.062*sin(pi*t)*SS(.0,.25,t)+d
    y-=.043*u*u*SS(.14,.9,t)
    y=lerp(.164-.023*u*u,y,SS(0,.18,t))
    z=lerp(1.462,.394,t)+hem*(.098*abs(u)**1.7-.036*cos(u*pi*2.0)+.025*u)
    # +42 mm of rear drop at the lowest curve, selected against the idle boot sweeps.
    y+=.042*SS(1.18,.39,z)
    return Vector((w*u-.030*t*t + .010*t*sin(u*pi),y,z))

def cape_shape(index,u,t,basis):
    # Seam anchored. Wave phase changes down length: tip response is 0.31
    # cycles later than the upper third, yielding a travelling bend.
    mass=SS(.06,.44,t)*t**.80
    side=abs(u)
    dphase=t*1.89+.20*u
    if index==0:
        # Swing from fabric top rather than stretch its tip: z rises as the
        # same arc is swept backward. Curl and skid remain separate channels.
        return Vector((u*.038*mass, .43*mass*(1-.17*side), (.141+.045*side)*mass))
    if index in (1,2):
        return (1 if index==1 else -1)*Vector((
            (.062*cos(dphase)+.026*sin(dphase+u*pi))*mass,
            (.059*cos(dphase+u*pi*.9)+.019*sin(2.2*u))*mass,
            .073*sin(dphase+.69*u)*mass))
    if index in (3,4):
        skew=sin(dphase+pi*.5)
        return (1 if index==3 else -1)*Vector((
            (.069*skew+.013*u)*mass,
            (.073*sin(1.65*pi*u+dphase)+.027*skew)*mass,
            (.067*cos(1.2*pi*u+dphase)+.016*u)*mass))
    return Vector((-.025*u*mass, .142*mass,.074*mass*(.70+.30*side)))

def mesh_cape(arm):
    old=bpy.data.objects['K_Cape']
    mats=list(old.data.materials)
    old_data=old.data
    bpy.data.objects.remove(old,do_unlink=True)
    bpy.data.meshes.remove(old_data)
    nx,ny=43,31
    coords=[(i/(nx-1)*2-1,j/(ny-1)) for j in range(ny) for i in range(nx)]
    n=nx*ny
    front=[cape_fitting(u,t) for u,t in coords]
    faces=[];slots=[]
    def face(verts,slot):
        faces.append(verts);slots.append(slot)
    for j in range(ny-1):
        for i in range(nx-1):
            a=j*nx+i
            quad=(a,a+1,a+1+nx,a+nx)
            face(quad,0)
    # One two-sided sheet: keeping two offset sheets at this thickness
    # flashes dark pinholes where the inner surface turns through the hem.
    # The hem has the texture welt (colour+normal), not an overlapping mesh.
    me=bpy.data.meshes.new('K_Cape_R2_Seamed')
    me.from_pydata(front,[],faces)
    me.update()
    name='K_Cape'
    ob=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(ob)
    assert not mats[0].use_backface_culling
    me.materials.append(mats[0])
    x0,x1,y0,y1=cloth.UV['train']
    uv=me.uv_layers.new(name='UVMap')
    for face_id,(face_,mat) in enumerate(zip(me.polygons,slots)):
        face_.material_index=mat
        face_.use_smooth=True
        for i in face_.loop_indices:
            u,t=coords[me.loops[i].vertex_index%n]
            k=(u+1)*.5
            uv.data[i].uv=(lerp(x0,x1,k),lerp(y0,y1,t)) if mat==0 else (k*1.16,t*2.1)
    ob.parent=arm
    md=ob.modifiers.new('Armature','ARMATURE');md.object=arm
    chain=[(.95,'pelvis'),(1.065,'spine_01'),(1.22,'spine_02'),(1.37,'spine_03')]
    C.write_weights(ob,[C.blend_chain(front[i%n].z,chain) for i in range(n)])
    basis=ob.shape_key_add(name='Basis')
    for idx,name in enumerate(KEYS):
        key=ob.shape_key_add(name=name)
        key.slider_min=0.;key.slider_max=1.
        for j,vertex in enumerate(key.data):
            u,t=coords[j%n]
            vertex.co=basis.data[j].co+cape_shape(idx,u,t,basis.data[j].co)
    return ob

def bake(cloak,arm):
    keys=cloak.data.shape_keys
    source={A.clip_name(track.name):track.strips[0] for track in arm.animation_data.nla_tracks}
    shapes=[keys.key_blocks[name] for name in KEYS]
    result={}
    def value(name,t):
        if name in LOOPS:
            wind,amp,curl,cycles=LOOPS[name]
            phase=TAU*(t*cycles+.12)
            a=amp*sin(phase)
            b=curl*cos(phase)
            lift=wind*(.94+.06*cos(phase*2))
            return (lift,max(0,a),max(0,-a),max(0,b),max(0,-b),0.0)
        if name.startswith('Sword_Attack'):
            # Wind-up → wrap outward → settle. No new sword or combat key.
            envelope=SS(.12,.34,t)*SS(.88,.50,t)
            theta=TAU*(t*.61-.13)
            a=.57*envelope*sin(theta)
            b=.45*envelope*cos(theta)
            return (.28*envelope,max(0,a),max(0,-a),max(0,b),max(0,-b),.38*envelope)
        if name=='Jump_Start':
            return (.11*t,0.,0.,.24*t,0.,.32*t)
        if name=='Jump_Land':
            bump=sin(pi*t)**2
            return (.14*bump,.28*bump,0.,.14*bump,0.,.43*bump)
        return (0.,)*len(KEYS)
    for name in sorted(source):
        strip=source[name]
        start=float(strip.frame_start)
        # Blender 4.3 samples at original integer frame positions. Use the
        # same inclusive interval so this channel cannot lengthen the clip.
        end=math.floor(strip.frame_end+1e-5)
        assert end>start
        frames=range(int(start),end+1) if name in LOOPS or name in ONESHOTS else (int(start),end)
        for frame in frames:
            t=(frame-start)/(end-start)
            if name in LOOPS and frame==end:t=0.
            for key,v in zip(shapes,value(name,t)):
                key.value=v
                key.keyframe_insert(data_path='value',frame=frame)
        data=keys.animation_data;action=data.action
        action.name='Cape_'+name
        for channel in L.action_fcurves(action):
            for key in channel.keyframe_points:key.interpolation='LINEAR'
        slot=getattr(data,'action_slot',None)
        data.action=None
        track=data.nla_tracks.new();track.name=name
        bend=track.strips.new(name,int(start),action)
        if slot is not None:bend.action_slot=slot
        track.mute=True
        result[name]=[int(start),end]
    for key in shapes:key.value=0.
    bpy.context.view_layer.update()
    return result

def fit_pouch():
    pouch=bpy.data.objects['K_Pouch']
    for vertex in pouch.data.vertices:
        p=vertex.co
        w=SS(1.088,1.005,p.z)
        p.x+=(.007-.23*(p.x+.198))*w
        p.y+=(.028-.16*(p.y-.070))*w
    pouch.data.update()

def dye(out):
    # Wine fabric is shared with the hood. Only touch the train UV island.
    m=bpy.data.materials['K_Wine']
    node=cloth.grab(m,'Base Color')
    im=node.image;w,h=im.size
    arr=np.empty((h,w,4),'f');im.pixels.foreach_get(arr.ravel())
    srgb=arr[...,:3]
    x0,x1,y0,y1=cloth.UV['train']
    # Fold-aware shade variations still show in the direct Godot lighting.
    slab=srgb[int(y0*h)-7:int(y1*h)+7,int(x0*w)-7:int(x1*w)+7]
    red,green,blue=np.moveaxis(slab,-1,0)
    thread_care=np.clip((green-.49*red)*10.,0.,1.)
    damp=1.-thread_care
    slab[:]*=1.+damp[...,None]*np.array((-.077,-.111,-.053),'f')
    node.image=KM.save_image('R2_Wine_SelectiveDye',np.clip(arr,0,1),str(out),'sRGB')
    if im.users==0:bpy.data.images.remove(im)

def seal_rest_weights(path):
    # Blender's NLA stack can seed mesh.weights from the last unmuted track.
    # Keep static import neutral. Only JSON default morph values are changed.
    raw=path.read_bytes()
    length,kind=struct.unpack_from('<II',raw,12)
    assert raw[:4]==b'glTF' and kind==0x4e4f534a
    d=json.loads(raw[20:20+length])
    selected,=[m for m in d['meshes'] if 'weights' in m]
    assert selected['extras']['targetNames']==list(KEYS)
    selected['weights']=[0.]*len(KEYS)
    payload=json.dumps(d,separators=(',',':')).encode()
    payload+=b' '*((-len(payload))%4)
    binary=raw[20+length:]
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(payload)+len(binary),len(payload),kind)+payload+binary)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--r1-blend',type=Path,required=True)
    p.add_argument('--r1-glb',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--preview',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    r1=args.r1_blend.resolve(); glb=args.r1_glb.resolve()
    assert hashlib.sha256(glb.read_bytes()).hexdigest()==R1_SHA, 'R1 GLB is not the verified baseline'
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(r1))
    bpy.context.preferences.filepaths.save_version=0
    A.pose(bpy.data.objects['K_Cape'].parent,None,1)
    scene=bpy.context.scene
    for ob in list(scene.objects):
        if ob.type in ('CAMERA','LIGHT'):bpy.data.objects.remove(ob,do_unlink=True)
    for collection in list(scene.collection.children):
        if collection.name.startswith('R1') and not collection.all_objects:
            bpy.data.collections.remove(collection)
    scene.frame_start=1;scene.frame_end=120
    arm=bpy.data.objects['K_Cape'].parent
    before=L.skeleton_fingerprint(arm)
    assert len(arm.data.bones)==65 and len(arm.animation_data.nla_tracks)==45
    cloak=mesh_cape(arm)
    fit_pouch()
    tracks=bake(cloak,arm)
    assert L.skeleton_fingerprint(arm)==before
    dye(out/'textures')
    for i in bpy.data.images:
        if i.type!='IMAGE':continue
        assert i.packed_file and all(i.size)
        i.filepath_raw='//textures/'+bpy.path.clean_name(i.name)+'.png'
    bpy.ops.file.pack_all()
    scene.name='Kagari R2'
    title='Kagari_R2'
    counts={o.name:C.tri_count(o) for o in scene.objects if o.type=='MESH' and o.name not in ['_ProxyBody','Icosphere']}
    total=sum(counts.values())
    assert total<=40000, counts
    note={'errors':[],'base_glb_sha256':R1_SHA,'blender':bpy.app.version_string,'cape_tracks':tracks,
          'clips':[A.clip_name(t.name) for t in arm.animation_data.nla_tracks],
          'skeleton_unchanged_in_blender':True,'triangles':total,'triangles_costume':sum(n for k,n in counts.items() if k.startswith('K_')),
          'triangles_body_remaining':counts['Superhero_Female'],'triangles_eyes_brows':counts['Eyes']+counts['Eyebrows']}
    print('R2 TRIANGLES',total,'CAPE TRACKS',tracks,flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(title+'.blend')),compress=True)
    if not args.preview:
        A.unmute_all(arm)
        for track in cloak.data.shape_keys.animation_data.nla_tracks:track.mute=False
        bpy.ops.export_scene.gltf(filepath=str(out/(title+'.glb')),export_format='GLB',export_apply=False,
             export_skins=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_morph=True,
             export_morph_normal=True,export_image_format='AUTO',use_visible=True,use_selection=False)
        seal_rest_weights(out/(title+'.glb'))
        note['glb_sha256']=hashlib.sha256((out/(title+'.glb')).read_bytes()).hexdigest()
    (out/'build.json').write_text(json.dumps(note,indent=2)+'\n')
    print('R2_BUILD_OK',note.get('glb_sha256'),flush=True)
if __name__=='__main__':
    main()
