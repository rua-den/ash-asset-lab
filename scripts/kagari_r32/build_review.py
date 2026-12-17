"""Rebuild the packed 20-camera R32 inspection scene after running F5."""
import hashlib
from math import cos, radians, sin
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "docs/art/characters/kagari/reference-v1.2"
GLB = ROOT / "output/kagari_d_preview/KAGARI_VIEWPORT_FACE.glb"
# Later checkpoints reuse the exact camera, pose and lighting setup.
REVISION, SHA, BASE = globals().get("REVIEW", (
    "R32",
    "f43ec698aba2c7c1d3239c54af62cac9de5fec453fa4880b41e4f7a893e73fcf",
    "e664a93855e2c83d1fc35f6c37134441c471bbf5",
))
DEST = ROOT / f"output/kagari_{REVISION.lower()}/Kagari_{REVISION}.blend"

if not bpy.app.background:
    raise RuntimeError("Run in Blender background mode in a separate process")
if not GLB.is_file() or hashlib.sha256(GLB.read_bytes()).hexdigest() != SHA:
    raise ValueError(f"Press F5 in godot_scratch to assemble Kagari {REVISION} first")
if DEST.exists():
    raise FileExistsError(f"Move the existing review scene before rebuilding: {DEST}")
DEST.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(GLB), import_pack_images=True)
arm=bpy.data.objects['Armature']

def pose(name,frame=0):
    for ob in list(bpy.data.objects)+list(bpy.data.shape_keys):
        ad=ob.animation_data
        if ad is None:
            continue
        for tr in ad.nla_tracks:
            tr.mute=True
        if name and name in ad.nla_tracks:
            strip=ad.nla_tracks[name].strips[0]
            ad.action=strip.action
            if strip.action_slot:
                ad.action_slot=strip.action_slot
        else:
            ad.action=None
            if hasattr(ob,'key_blocks'):
                for k in list(ob.key_blocks)[1:]:
                    k.value=0
    scene.frame_set(frame)
    bpy.context.view_layer.update()

def stand():
    pose(None)
    for bone in arm.pose.bones:
        bone.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()

    def turn(name,axis,angle):
        bone=arm.pose.bones[name]
        M=bone.matrix.copy()
        m=Matrix.Rotation(radians(angle),4,axis)@M
        m.translation=M.translation
        bone.matrix=m
        bpy.context.view_layer.update()
    for s,side in [(1,'l'),(-1,'r')]:
        turn('upperarm_'+side,'Y',s*75)
        turn('upperarm_'+side,'X',-4)
        turn('lowerarm_'+side,'Y',s*6)
        turn('lowerarm_'+side,'X',-10)
        turn('hand_'+side,'Y',s*7)
        turn('foot_'+side,'Z',s*8)
        turn('thigh_'+side,'Y',-s*1.4)
        for i,digit in enumerate(['index','middle','ring','pinky']):
            turn(digit+'_01_'+side,'Y',s*(6+i*2))
            turn(digit+'_02_'+side,'Y',s*(12+i*3))
            turn(digit+'_03_'+side,'Y',s*(9+i*2))

scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=2
scene.cycles.use_adaptive_sampling=True
scene.view_settings.view_transform='Standard'
scene.view_settings.exposure=0
scene.render.image_settings.file_format='PNG'
scene.render.resolution_percentage=100
world=scene.world=bpy.data.worlds.new('Ash | slate')
world.use_nodes=True
nw=world.node_tree
back=nw.nodes.get('Background')
back.inputs[0].default_value=(.86,.79,.79,1)
back.inputs[1].default_value= .285
cameraBG=nw.nodes.new('ShaderNodeBackground')
cameraBG.inputs[0].default_value=(.051,.039,.037,1)
mix=nw.nodes.new('ShaderNodeMixShader')
nw.links.new(nw.nodes.new('ShaderNodeLightPath').outputs[0],mix.inputs[0])
nw.links.new(back.outputs[0],mix.inputs[1])
nw.links.new(cameraBG.outputs[0],mix.inputs[2])
nw.links.new(mix.outputs[0],nw.nodes.get('World Output').inputs['Surface'])

def collection(name):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

def obj(c,d):
    o=bpy.data.objects.new(d.name,d)
    c.objects.link(o)
    return o
lights=collection('STUDIO  /  light')
cameras=collection('GOAL  /  cameras')

def area(name,l,n,size,power,rgb):
    d=bpy.data.lights.new(name,'AREA')
    o=obj(lights,d)
    o.location=l
    o.rotation_euler=(Vector(n)-o.location).to_track_quat('-Z','Y').to_euler()
    d.energy=power
    d.shape='DISK'
    d.size=size
    d.color=rgb
area('01  Key',(.74,-1.45,2.14),(0,0,1.4),0.96,36,(1,.88,.82))
area('02  Fill',(-1.29,-1.15,1.72),(0,0,1.52),1.22,16,(.87,.89,1))
area('03  Rim',(.85,.53,1.98),(0,0,1.42),.66,27,(1,.69,.50))
area('04  Edge',(-.76,.47,2.28),(0,0,1.44),.51,46,(1,.68,.59))
area('05  Full',(-.12,-1.48,.82),(0,0,.6),1.12,9,(1,.93,.89))
area('06  Back',(.09,1.95,1.5),(0,0,1.3),1.5,28,(1,.85,.78))

def cam(name,ang,alt,ctr,dist,length,hshift=0,vshift=0,ortho=False):
    d=bpy.data.cameras.new(name)
    o=obj(cameras,d)
    yaw,pitch=radians(ang),radians(alt)
    vec=Vector((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))
    o.location=Vector(ctr)+dist*vec
    o.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
    d.type='ORTHO' if ortho else 'PERSP'
    d.ortho_scale=length
    d.sensor_fit='VERTICAL'
    d.sensor_height=36
    d.lens=36/length
    d.shift_x=hshift
    d.shift_y=vshift
    d.clip_start=.01
    d.display_size=.1
    d.passepartout_alpha=1
    return o

def portrait(name,a,el,ctr=(0,0,1.596),dist=1.476,hh=1024/3423.72,sx=-11/1024,sy=4/1024):
    return cam(name,a,el,ctr,dist,hh,sx,sy)
cams={'front':portrait('01  Face   /   0',0,0),'three':portrait('02  Face   /   scar',-37,-7,(0,-.029,1.595),1.446,1024/3340,-.084,-.004),'other':portrait('03  Face   /   reverse',37,-7,(0,-.029,1.595),1.446,1024/3340,.084,-.004),'profile':portrait('04  Face   /   side',-90,0,(0,0,1.595),1.46,1024/3370,0,0)}
# Calibrate the two full-length profiles against the floor and head.
# Earlier revisions retain the framing used for their published previews.
profiles = globals().get('CALIBRATE_PROFILES', False)
for j,(name,a) in enumerate(zip(('body','quarter','side','back3','back','back3r','sider','quarterr'),(0,-40,-90,-140,180,140,90,40))):
    side_view = profiles and abs(a)==90
    shift = .016*(a/90) if side_view else 0
    height = .851 if side_view else .865
    cams[name]=cam('%02d  Standing   /   %+d'%(10+j,a),a,0,(0,0,height),4.6,1.958,shift,0,True)
bodykeys=list(cams)[4:]
for j,(name,a) in enumerate(zip(bodykeys,(0,-40,-90,-140,180,140,90,40))):
    span=(1.72,2.12,2.43,2.12,1.72,2.12,2.43,2.12)[j]
    sx=(-.047,-.212,-.16,-.187,.047,.212,.16,.187)[j]/span
    if profiles and abs(a)==90:
        span = 2.78
        sx = .008*(a/90)/span
    cams['run_'+name]=cam('%02d  Sprint   /   %+d'%(20+j,a),a,0,(0,.052,.889),4.6,span,sx,0,True)

# Separate inspection pose. All NLA source clips remain muted and intact.
def grab():
    return ([b.matrix_basis.copy() for b in arm.pose.bones],[[k.value for k in a.key_blocks] for a in bpy.data.shape_keys])
pose('Sprint_Loop',8)
sprint=grab()
stand()
standing=grab()
for ob in [arm]+list(bpy.data.shape_keys):
    ad=ob.animation_data_create()
    ad.action=None
    for tr in ad.nla_tracks:
        tr.mute=True
for frame,data in [(1,standing),(12,standing),(13,sprint),(20,sprint)]:
    for bone,mat in zip(arm.pose.bones,data[0]):
        bone.matrix_basis=mat
        for field in ['location','rotation_quaternion','scale']:
            bone.keyframe_insert(data_path=field,frame=frame,group=bone.name)
    for a,arr in zip(bpy.data.shape_keys,data[1]):
        for k,value in zip(list(a.key_blocks)[1:],arr[1:]):
            k.value=value
            k.keyframe_insert(data_path='value',frame=frame)
for ob in [arm]+list(bpy.data.shape_keys):
    if ob.animation_data.action:
        ob.animation_data.action.name=REVISION+' • Review • '+ob.name
scene.frame_start=1
scene.frame_end=20
scene.name=f'Kagari {REVISION} • Goal review'
scene.render.resolution_x=960
scene.render.resolution_y=1280
scene.cycles.samples=32
scene.render.use_persistent_data=False
scene.render.filepath='//review/Kagari_'
scene.render.fps=24
scene['Source']='rua-den/ash-asset-lab • '+BASE
scene['Runtime SHA-256']=SHA

def refpath(pattern):
    files = sorted(REF.glob(pattern))
    if len(files) != 1:
        raise ValueError(f"Expected one Goal image for {pattern}")
    return str(files[0].resolve())

def original(pattern,label):
    im=bpy.data.images.load(refpath(pattern),check_existing=True)
    im.name=label
    im.use_fake_user=True
    if not im.packed_file:
        im.pack()
    return im
goal=original('00_Goal/KAGARI_VISUAL_GOAL_V1.webp','00 • Original Goal V1')
original('03_Details/02_Mantle_Hem_Heel.png','00 • Mantle, hem and heel')
original('03_Details/01_Face_Hood_Clasp.png','00 • Face, hood and clasp')
# Store the two columns separately as packed camera guides. No guide is a renderable plane.
sources={}

def camera_guide(key,frame,pattern,idx,scale):
    camo=cams[key]
    if pattern not in sources:
        raw=bpy.data.images.load(refpath(pattern),check_existing=True)
        w,h=raw.size
        array=np.empty(w*h*4,dtype='f')
        raw.pixels.foreach_get(array)
        sources[pattern]=array.reshape(h,w,4)
    img=sources[pattern]
    sub=img[:,idx*img.shape[1]//2:(idx+1)*img.shape[1]//2].copy()
    h,w,_=sub.shape
    # Fit the photographed column in the vertical camera gate with a transparent margin.
    targetwidth=int(round(h*.75/scale))
    if targetwidth<w:
        targetwidth=w
    targetheight=int(round(targetwidth/.75))
    buff=np.zeros((targetheight,targetwidth,4),dtype='f')
    y0=(targetheight-h)//2
    x0=(targetwidth-w)//2
    buff[y0:y0+h,x0:x0+w]=sub
    new=bpy.data.images.new('Guide %02d • '%frame+key,width=targetwidth,height=targetheight,alpha=True,float_buffer=False)
    new.pixels.foreach_set(buff.ravel())
    new.update()
    new.pack()
    bg=camo.data.background_images.new()
    bg.image=new
    bg.alpha=.34
    bg.display_depth='FRONT'
    bg.frame_method='FIT'
    bg.show_background_image=True
    camo.data.show_background_images=True
    camo['Guide']=Path(refpath(pattern)).name+' / '+str(idx+1)
for f,(key,o) in enumerate(cams.items(),1):
    name=o.name.split('  ',1)[-1].strip()
    o.name=('%02d   '%f)+name
    o.data.name=o.name
    marker=scene.timeline_markers.new('%02d  '%f+name,frame=f)
    marker.camera=o
    if f<3:
        camera_guide(key,f,'03_Details/01_Face_Hood_Clasp.png',f-1,1)
    if f>=5:
        ix=(f-5)%8
        pair,half=((1,0),(2,0),(3,0),(4,1),(1,1),(4,0),(3,1),(2,1))[ix]
        scale=1 if f<13 else (.96,.81,.725,.81,.96,.81,.725,.81)[ix]
        if profiles and f in (15,19):
            # Preserve the original model-to-guide ratio in the wider gate.
            scale = .725*2.43/2.78
        camera_guide(key,f,('01_Standing' if f<=12 else '02_Running')+'/0'+str(pair)+'_*.png',half,scale)
scene.camera=cams['side' if profiles else 'front']
scene.frame_set(7 if profiles else 1)
bpy.context.view_layer.update()
for im in bpy.data.images:
    if im.source=='FILE' and im.users>0 and not im.packed_file and im.type=='IMAGE':
        if im.has_data:
            im.pack()
    if im.packed_file:
        im.filepath_raw='//packed/'+bpy.path.clean_name(im.name)+('.webp' if im==goal else '.png')
for ob in list(lights.objects)+list(cameras.objects)+[arm]:
    ob.hide_select=False
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=bpy.data.objects['Superhero_Female']
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active
            sp.overlay.show_overlays=profiles
            sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
            sp.shading.light='STUDIO';sp.shading.show_specular_highlight=False
            sp.shading.show_cavity=False
            sp.shading.background_type='WORLD'
            sp.camera=scene.camera
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=10
            sp.region_3d.view_location=(0,0,1.58)
            sp.region_3d.view_distance=.66
            sp.clip_start=.005
        if a.type=='IMAGE_EDITOR' and screen.name.startswith('UV'):
            a.spaces.active.image=goal
for m in bpy.data.materials:
    if not m.node_tree:
        continue
    for node in m.node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.image and node.image.colorspace_settings.name=='sRGB':
            m.node_tree.nodes.active=node
            break
note=bpy.data.texts.new(f'READ ME • KAGARI {REVISION}')
note.write(f"""KAGARI   /   {REVISION}     •     ASH ASSET LAB

Chọn khung hình trên Timeline để chuyển camera. Numpad 0 trở về camera.
01–02   Chính diện và ¾ phía sẹo. Ảnh chi tiết của Goal V1.2.
03–04   Góc đối diện và nhìn ngang để kiểm tra khối. Không có ảnh cận tương ứng.
05–12   Đứng, từ trước qua phía sẹo, vòng ra sau và sang phía còn lại.
13–20   Chạy, cùng thứ tự góc. Cùng một thời điểm của Sprint_Loop.

Nhấn biểu tượng hai vòng tròn để bật Viewport Overlays. Trong Object Data Properties của camera, chỉnh Background Images và Opacity để so hình. F12 render model với đèn studio. Ảnh nền chỉ dùng trong viewport.
Ảnh Goal V1 gốc đã được đóng gói trong Image Editor. Mỗi khung chạy là một góc nhìn của cùng một tư thế nên nhịp chân có thể lệch so với tranh.
Các action {REVISION} • Review chỉ dùng cho bảng góc này. 53 clip gốc nằm trong NLA. Dùng GLB riêng cho Godot để giữ các kênh animation của R31.
""")
if len(scene.timeline_markers) != 20 or sum(len(o.data.background_images) for o in cams.values()) != 18:
    raise RuntimeError(f"Incomplete {REVISION} camera setup")
if len(arm.data.bones) != 65 or len(arm.animation_data.nla_tracks) != 53:
    raise RuntimeError(f"Unexpected {REVISION} rig or clip count")
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,relative_remap=False)
print('wrote',len(scene.timeline_markers),'views',len(bpy.data.actions),'actions',len(bpy.data.images),'images')
if not DEST.is_file() or DEST.stat().st_size == 0:
    raise RuntimeError("Blender did not save the scene")
