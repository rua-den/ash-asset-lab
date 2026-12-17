import bpy,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);tag=args[1];sel=args[2].split(',') if len(args)>2 else ['Face Front','Face Side'];alpha=float(args[3]) if len(args)>3 else .38;wire=len(args)>4 and args[4]=='wire'
sys.path.insert(0,str(Path(__file__).resolve().parent));from reference_lab import *
s=bpy.context.scene;arm=bpy.data.objects['Armature'];arm['Helmet']=0;arm.data.pose_position='REST';s.frame_set(2);s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.max_bounces=5;s.cycles.use_denoising=False;s.render.use_persistent_data=True
out=root/'render'/tag;out.mkdir(exist_ok=True,parents=True)
if wire:
 for m in list(bpy.data.materials):
  if not m.use_nodes or not ('Complexion' in m.name or 'Ash hair' in m.name):continue
  n=m.node_tree.nodes;link=m.node_tree.links.new;outn=next(n0 for n0 in n if n0.type=='OUTPUT_MATERIAL');surf=outn.inputs['Surface'];old=surf.links[0].from_socket
  ed=n.new('ShaderNodeWireframe');ed.use_pixel_size=True;ed.inputs['Size'].default_value=.53;ink=n.new('ShaderNodeEmission');ink.inputs['Color'].default_value=(.02,.75,.60,1);ink.inputs['Strength'].default_value=.6
  mix=n.new('ShaderNodeMixShader');link(ed.outputs[0],mix.inputs[0]);link(old,mix.inputs[1]);link(ink.outputs[0],mix.inputs[2]);link(mix.outputs[0],surf)
for key in sel:
 if key=='Back detail':
  aspect=1.;cam=bpy.data.objects['RW Goal detail | Back from Body-Back'];bg=cam.data.background_images[0];assert bg.image.name=='OWNER DETAIL | crop of Body-Back'
 else:
  img,ang,scale,target,aspect=REF[key];cam=bpy.data.objects[camname(key)];bg=cam.data.background_images[0];assert bg.image.name=='Kane-R3-'+img+'.png' and bg.show_background_image
 if key.startswith('Body'):
  from pose_lab import custom_neutral
  arm.data.pose_position='POSE';custom_neutral(arm)
 else:arm.data.pose_position='REST'
 s.camera=cam;s.render.resolution_x=round(620*min(aspect,1));s.render.resolution_y=round(620*min(1/aspect,1));s.render.resolution_percentage=100
 plate=proof_plane(cam,bg.image,aspect,alpha) if alpha else None
 s.render.filepath=str(out/(key.replace(' ','-')+'.png'));bpy.ops.render.render(write_still=True);print('REAL BLENDER FRAME',key,alpha,wire,cam.name)
 if plate:bpy.data.objects.remove(plate,do_unlink=True)
