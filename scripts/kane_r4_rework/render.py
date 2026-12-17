import bpy,math,sys,os
from mathutils import Vector,Matrix
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]; root=Path(argv[0]);label,mode=argv[1:3];spec=argv[3].split(',');side=int(argv[4]);samples=int(argv[5]) if len(argv)>5 else 8
out=root/'render'/label;out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;r=bpy.data.objects['Armature'];r['Helmet']=0
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.preview_samples=4;s.cycles.max_bounces=5;s.render.use_persistent_data=True;s.render.film_transparent=False
# fixed stage, no correction changes between revisions
s.render.resolution_x=side;s.render.resolution_y=side;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
cam=bpy.data.objects['Kane | Front'].copy();cam.data=cam.data.copy();s.collection.objects.link(cam);cam.data.type='ORTHO';s.camera=cam
if mode=='clay':
 # Detail proof. Surface tint only; identical lights before/after. Use selected neutral materials for skin, eye/brow, hair and cloth.
 for o in s.objects:
  if o.type!='MESH' or not o.name[:2].isdigit():continue
  for sl in o.material_slots:
   if not sl.material: continue
   mat=sl.material;col=(.32,.29,.27); 
   if o.name[:2] in ('17','18','19','20') or 'Amber' in mat.name: col=(.10,.095,.09)
   if o.name[:2]=='04':col=(.20,.19,.18)
   m=bpy.data.materials.get('Clay '+str(col))
   if not m:
    m=bpy.data.materials.new('Clay '+str(col));m.diffuse_color=(*col,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1);n.inputs['Roughness'].default_value=.8
   sl.material=m
track_original={tr.name:tr.mute for tr in r.animation_data.nla_tracks}
def custom_neutral():
 # A separate presentation pose, not an authored/baked runtime animation.
 from mathutils import Quaternion
 ad=r.animation_data;ad.action=None;ad.use_nla=False
 for pb in r.pose.bones:pb.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update()
 def rotate(n,axis,degrees):
  b=r.pose.bones[n];pivot=b.head.copy();b.matrix=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(degrees),4,axis)@Matrix.Translation(-pivot)@b.matrix;bpy.context.view_layer.update()
 for limb,sg in [('l',1),('r',-1)]:
  rotate('upperarm_'+limb,'Y',77*sg);rotate('upperarm_'+limb,'X',-1.5)
  rotate('lowerarm_'+limb,'X',-9)
  rotate('hand_'+limb,'Y',-5*sg)
  for finger in ['index','middle','ring','pinky']:
   for j,deg in [(1,4),(2,8),(3,5)]:
    b=r.pose.bones[f'{finger}_0{j}_{limb}'];b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion((0,0,1),math.radians(sg*deg))
 bpy.context.view_layer.update()
for view in spec:
 body=view.startswith('b');threeq=view.startswith('p');keys=view.split('@');angle=float(keys[0][1:]);r.data.pose_position='POSE' if body or threeq else 'REST'
 if len(keys)>1:
  if keys[1]=='GoalStance':s.frame_set(2);custom_neutral()
  else:
   r.animation_data.action=None;r.animation_data.use_nla=True
   for tr in r.animation_data.nla_tracks:tr.is_solo=False;tr.mute=tr.name!=keys[1]
   if not any(not tr.mute for tr in r.animation_data.nla_tracks):raise ValueError(keys[1])
   s.frame_set(int(keys[2]))
 else:
  r.animation_data.use_nla=True
  for tr in r.animation_data.nla_tracks:tr.mute=track_original[tr.name]
  s.frame_set(2)
 if body:
  t=(0,-.005,.92);scale=1.94;s.render.resolution_x=int(side*(1.05 if '@Sword_Attack@' in view or '@Jump_Start@' in view else .70));s.render.resolution_y=side
 else:
  t=(.001,-.015,1.6984 if abs(angle)%180!=90 else 1.6900);scale=.322;s.render.resolution_x=side;s.render.resolution_y=side
 theta=math.radians(angle);target=Vector(t);cam.location=target+Vector((3.5*math.sin(theta),-3.5*math.cos(theta),0.00));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 s.render.filepath=str(out/(view+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
 print('FRAME',s.render.filepath,flush=True)
