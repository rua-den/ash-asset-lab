import bpy,math,os
from pathlib import Path
from mathutils import Vector,Euler
sc=bpy.context.scene
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100;sc.view_settings.look='None';sc.view_settings.exposure=0.;sc.render.engine='BLENDER_EEVEE_NEXT'
arm=bpy.data.objects['Armature']
area=max((x for x in bpy.context.screen.areas if x.type=='VIEW_3D'),key=lambda x:x.width)
sp=area.spaces.active
sp.overlay.show_overlays=False
sp.shading.type='SOLID'
sp.shading.color_type='TEXTURE'
sp.shading.light='STUDIO'
sp.shading.studio_light='paint.sl'
sp.shading.show_cavity=True
sp.shading.cavity_type='WORLD'
sp.shading.curvature_ridge_factor=.55
sp.shading.curvature_valley_factor=.55
sp.shading.show_object_outline=False
sc.view_settings.view_transform='Standard'
def pose(n=None,v=.25):
 targets=[arm]+[o.data.shape_keys for o in sc.objects if o.type=='MESH' and o.data.shape_keys]
 for ob in targets:
  if not ob.animation_data:continue
  ob.animation_data.action=None
  for tr in ob.animation_data.nla_tracks:tr.mute=(tr.name!=n)
  if ob!=arm:
   for k in ob.key_blocks[1:]:k.value=0.
 if n:
  t=arm.animation_data.nla_tracks[n]
  t.mute=False
  s=t.strips[0]
  f=s.frame_start+v*(s.frame_end-s.frame_start)
  sc.frame_set(int(f),subframe=f-int(f))
 else:
  for b in arm.pose.bones:b.matrix_basis.identity()
  sc.frame_set(1)
 bpy.context.view_layer.update()
def view(az=0.,front=.92,scale=2.1,y=0.,el=0.,x=0.):
 r=sp.region_3d;r.view_perspective='ORTHO'
 r.view_location=(x,y,front)
 r.view_distance=scale*area.width/area.height/1.28
 r.view_rotation=Euler((math.radians(90-el),0,math.radians(az)),'XYZ').to_quaternion()
 area.tag_redraw()
def shot(name):
 sc.render.filepath=str(Path.cwd()/'shots'/(name+'.png'))
 sc.render.image_settings.file_format='PNG'
 with bpy.context.temp_override(area=area,region=next(r for r in area.regions if r.type=='WINDOW')):
  assert 'FINISHED' in bpy.ops.render.opengl(write_still=True,view_context=True)
 print(name,sc.render.filepath)
