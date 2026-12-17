"""Named, registered, in-place orthographic camera backgrounds + optional editable image empties."""
from pathlib import Path
import bpy,math
from mathutils import Vector
REF={
 'Face Front':('Head-Front',0,.322,(.001,-.015,1.6984),1.0),
 'Face Side':('Head-Side',90,.322,(.001,-.015,1.6900),1.0),
 'Body Front':('Body-Front',0,1.985,(.001,-.005,.922),2/3),
 'Body Side':('Body-Side',90,1.985,(.001,-.005,.922),2/3),
 'Body Back':('Body-Back',180,1.985,(.001,-.005,.922),2/3)}
def camname(key):return 'RW Goal | '+key
def refname(key):return 'RW Plane | '+key
def apply_references():
 s=bpy.context.scene
 coll=bpy.data.collections.get('RW | Goal registration') or bpy.data.collections.new('RW | Goal registration')
 if coll.name not in s.collection.children:s.collection.children.link(coll)
 for key,(file,ang,size,target,aspect) in REF.items():
  cam=bpy.data.objects.get(camname(key))
  if cam is None:
   cd=bpy.data.cameras.new(camname(key));cam=bpy.data.objects.new(camname(key),cd);coll.objects.link(cam)
  target=Vector(target);angle=math.radians(ang);direct=Vector((math.sin(angle),-math.cos(angle),0))
  cam.location=target+3.5*direct;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cd=cam.data;cd.type='ORTHO';cd.ortho_scale=size;cd.show_background_images=True
  im=bpy.data.images['Kane-R3-'+file+'.png']
  bg=cd.background_images[0] if cd.background_images else cd.background_images.new();bg.source='IMAGE';bg.image=im;bg.alpha=.38;bg.display_depth='FRONT';bg.frame_method='FIT';bg.show_background_image=True
  cam['Source']='Owner-supplied canonical Goal / packed original';cam['Frame aspect']=aspect;cam['Goal height m']=size;cam['Opacity']=.38
  e=bpy.data.objects.get(refname(key))
  if e is None: e=bpy.data.objects.new(refname(key),None);coll.objects.link(e)
  e.empty_display_type='IMAGE';e.data=im;e.empty_display_size=size;e.location=target-.25*direct;e.rotation_euler=cam.rotation_euler;e.color=(1,1,1,.38);e.use_empty_image_alpha=True
  e.empty_image_depth='FRONT';e.show_empty_image_orthographic=True;e.show_empty_image_perspective=False;e.hide_render=True;e.hide_set(True)
  e['Registration']='Optional in-scene reference plane; hidden to avoid stacking with camera backdrop; unhide this OR the camera background, not both.'
 s.camera=bpy.data.objects[camname('Face Front')];s.render.resolution_x=740;s.render.resolution_y=740;s.render.resolution_percentage=100
 bpy.data.objects['Armature'].data.pose_position='REST'
 for w in bpy.data.workspaces:
  if w.name not in ('04 Compare','01 Sculpt'):continue
  for scr in w.screens:
   for ar in scr.areas:
    if ar.type=='VIEW_3D':
     sp=ar.spaces.active;sp.use_local_camera=False;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=9;sp.overlay.show_extras=False
    elif ar.type=='IMAGE_EDITOR':ar.spaces.active.image=bpy.data.images['Kane-R3-Head-Front.png']
 s['RW reference usage']='Use camera RW Goal | Face Front or Face Side, Num0. In Camera Data > Background Images toggle opacity 0–1. Restore rig from REST to POSE for animation; portrait body refs use 2:3.'
 return {k:{'camera':camname(k),'packed':bool(bpy.data.images['Kane-R3-'+v[0]+'.png'].packed_file),'image':v[0],'angle':v[1],'scale':v[2],'target':list(v[3]),'aspect':v[4],'opacity':float(bpy.data.objects[camname(k)].data.background_images[0].alpha)} for k,v in REF.items()}
def proof_plane(cam,im,aspect,alpha):
 # Runtime verification: headless Cycles excludes camera background plates by design.
 # Re-create the same camera-aligned translucent plane in world space for an actual rendered comparison.
 size=cam.data.ortho_scale;w=size*min(1.,aspect);h=size*min(1.,1/aspect)
 mesh=bpy.data.meshes.new('Proof plate geometry');mesh.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]);mesh.update()
 uv=mesh.uv_layers.new(name='Owner reference rect');uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);ob=bpy.data.objects.new('Proof | in-camera source on plane',mesh);bpy.context.scene.collection.objects.link(ob);ob.rotation_euler=cam.rotation_euler;ob.location=cam.location+cam.rotation_euler.to_quaternion()@Vector((0,0,-.75));ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False;ob.visible_transmission=False
 m=bpy.data.materials.new('Proof | calibrated Goal overlay');m.use_nodes=True;n=m.node_tree.nodes;n.clear();link=m.node_tree.links.new
 out=n.new('ShaderNodeOutputMaterial');mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=alpha;tx=n.new('ShaderNodeTexImage');tx.image=im;emit=n.new('ShaderNodeEmission');transparent=n.new('ShaderNodeBsdfTransparent')
 link(tx.outputs['Color'],emit.inputs[0]);link(transparent.outputs[0],mix.inputs[1]);link(emit.outputs[0],mix.inputs[2]);link(mix.outputs[0],out.inputs[0]);ob.data.materials.append(m);return ob
