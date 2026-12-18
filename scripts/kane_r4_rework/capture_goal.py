"""Genuine matched-camera Cycles proof for all owner artwork; no viewport emulation."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);out=root/'render'/argv[1];mode=argv[2];keys=argv[3].split(',');D=int(argv[4]) if len(argv)>4 else 560
sys.path.insert(0,str(Path(__file__).resolve().parent));from reference_lab import REF,camname,proof_plane;from goal_pose import pose_to_goal
out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;rig=bpy.data.objects['Armature'];rig['Helmet']=float(len(argv)>5 and argv[5]=='helmet-on');rig.update_tag()
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=4;s.cycles.max_bounces=5;s.cycles.use_denoising=mode!='wire';s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
def contrast(clay):
 for o in s.objects:
  if o.type!='MESH' or not o.name[:2].isdigit(): continue
  themes={'16':(.30,.27,.24),'17':(.115,.113,.112),'18':(.115,.113,.112),'20':(.115,.113,.112),'19':(.14,.13,.12),'04':(.155,.14,.13)}
  for slot in o.material_slots:
   if slot.material is None:continue
   color=themes.get(o.name[:2],(.236,.229,.218));name='Proof sculpt clay '+str(color)
   mat=bpy.data.materials.get(name)
   if not mat:
    mat=bpy.data.materials.new(name);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=.86;bs.inputs['Specular IOR Level'].default_value=.18
   slot.material=mat
def wire_all():
 for m in {slot.material for o in s.objects if o.type=='MESH' and o.name[:2].isdigit() for slot in o.material_slots if slot.material is not None}:
  if not m.use_nodes:continue
  nt=m.node_tree;n=nt.nodes; surf=next((z for z in n if z.type=='OUTPUT_MATERIAL' and z.is_active_output),None)
  if surf is None or not surf.inputs[0].is_linked:continue
  l=nt.links.new;old=surf.inputs[0].links[0].from_socket;w=n.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.34
  e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(.09,.76,.58,1.);e.inputs[1].default_value=.47
  b=n.new('ShaderNodeMixShader');l(w.outputs[0],b.inputs[0]);l(old,b.inputs[1]);l(e.outputs[0],b.inputs[2]);l(b.outputs[0],surf.inputs[0])
def portrait_plane(c,im):
 # For a real perspective camera, place a plane on the camera frustum (including the solved film shift).
 dist=.42;v=[p*(dist/(-p.z)) for p in c.data.view_frame(scene=s)]
 v=sorted(sorted(v,key=lambda q:q.y)[:2],key=lambda q:q.x)+sorted(sorted(v,key=lambda q:q.y)[2:],key=lambda q:q.x,reverse=True)
 # Same standard transparent 38% proof shader as the orthographic algebra.
 ob=proof_plane(c,im,1.,.38)
 for vert,p in zip(ob.data.vertices,v):vert.co=p
 ob.location=c.location;return ob
stash=[(slot,slot.material) for o in s.objects if o.type=='MESH' and o.name[:2].isdigit() for slot in o.material_slots]
skip_ready=mode=='resume'
modes=['clean','clay','wire'] if mode in ('all','resume') else [mode]
for mode in modes:
 for slot,original in stash:slot.material=original
 if mode=='clay':contrast(True)
 if mode=='wire':contrast(True);wire_all()
 s.cycles.use_denoising=mode!='wire'
 s.cycles.samples=7 if mode=='wire' else 5
 stage=out/mode;stage.mkdir(exist_ok=True,parents=True)
 for key in keys:
  raster_path=stage/(key.replace(' ','-')+'.png')
  if skip_ready and raster_path.is_file() and raster_path.stat().st_size>4096:
   print('Same-artifact persisted frame:', key,mode,flush=True);continue
  if key in REF:
   c=bpy.data.objects[camname(key)];ratio=REF[key][-1]
  elif key=='Portrait':
   c=bpy.data.objects['RW Study | Owner portrait perspective fit'];ratio=1122/1402
  elif key=='Rear detail':
   c=bpy.data.objects['RW Goal detail | Back from Body-Back'];ratio=1.
  else:raise ValueError(key)
  bg=c.data.background_images[0];assert bg.image.packed_file and bg.show_background_image
  s.camera=c;s.render.resolution_x=round(D*min(1,ratio));s.render.resolution_y=round(D*min(1,1/ratio))
  s.frame_set(2)
  if key.startswith('Body'):
   rig.data.pose_position='POSE';pose_to_goal(rig)
  else:rig.data.pose_position='REST'
  bpy.context.view_layer.update()
  ob=(portrait_plane(c,bg.image) if key=='Portrait' else proof_plane(c,bg.image,ratio,bg.alpha)) if mode=='wire' else None
  s.render.filepath=str(stage/(key.replace(' ','-')+'.png'));bpy.ops.render.render(write_still=True);print('Actual Cycles framebuffer:',key, mode, s.render.resolution_x, s.render.resolution_y,flush=True)
  if ob:bpy.data.objects.remove(ob,do_unlink=True)
