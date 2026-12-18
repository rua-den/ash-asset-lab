"""Independent alternate neutral-white diagnostic; no saved scene or camera edits."""
from pathlib import Path
from mathutils import Vector
import bpy,sys
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);name=A[1]
s=bpy.context.scene;arm=bpy.data.objects['Armature']; arm['Helmet']=0.;arm.update_tag();arm.data.pose_position='REST';s.frame_set(2)
out=R/'render'/('AshNeutral-'+name);out.mkdir(exist_ok=True)
# Review-only identical neutral white cards, unaffected by candidate state.
for ob in s.objects:
 if ob.type=='LIGHT':ob.hide_render=True
W=bpy.data.worlds.new('QA • fixed white');W.use_nodes=True
bg=W.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.18,.18,.18,1);bg.inputs['Strength'].default_value=.4;s.world=W
for label,power,pos,size in [('key',35.,(-.43,-.66,2.14),.51),('fill',17.,(.48,-.40,1.63),.54),('rim',14.,(.14,.46,2.0),.37)]:
 L=bpy.data.lights.new('QA '+label,type='AREA');L.energy=power;L.color=(1,1,1);L.size=size
 o=bpy.data.objects.new(L.name,L);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector((0,-.028,1.787))-o.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=5;s.cycles.use_denoising=True;s.render.use_persistent_data=True;s.cycles.max_bounces=5
s.render.resolution_percentage=100;s.render.resolution_x=s.render.resolution_y=512;s.render.use_border=True;s.render.use_crop_to_border=False
s.render.image_settings.file_format='PNG'
for k in ('Side','Front'):
 c=bpy.data.objects['RW Goal | Face '+k];assert c.data.background_images[0].image.packed_file;s.camera=c
 s.render.border_min_x=.103;s.render.border_max_x=.943;s.render.border_min_y=.40;s.render.border_max_y=1.
 s.render.filepath=str(out/(k+'.png'))
 if Path(s.render.filepath).is_file() and Path(s.render.filepath).stat().st_size>4096: continue
 bpy.context.view_layer.update();bpy.ops.render.render(write_still=True);print('Actual Blender alternate 512',name,k,flush=True)
