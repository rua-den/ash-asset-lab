"""Framebuffer of the exact registered stance from eight extra fixed body orbit angles."""
import bpy,math,sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]; D=Path(args[0]); O=D/'render'/args[1]
O.mkdir(parents=True,exist_ok=True)
r=bpy.data.objects['Armature'];s=bpy.context.scene
sys.path.insert(0,str(Path(__file__).resolve().parent));from goal_pose import pose_to_goal
r['Helmet']=0;r.data.pose_position='POSE';s.frame_set(2);pose_to_goal(r);bpy.context.view_layer.update()
raw=bpy.data.objects['RW Goal | Body Front'];c=raw.copy();c.data=raw.data.copy();c.data.background_images.clear()
s.collection.objects.link(c);s.camera=c;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=4;s.cycles.max_bounces=5;s.cycles.use_denoising=True;s.render.use_persistent_data=True
s.render.resolution_x=341;s.render.resolution_y=512;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
t=Vector((0,.01,.922))
for a in (0,45,90,135,180,225,270,315):
 ph=math.radians(a);c.location=t+Vector((math.sin(ph)*3.5,-math.cos(ph)*3.5,0));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(O/f'Kane-Body-{a:03d}.png');bpy.ops.render.render(write_still=True);print('OWNER STANCE / ACTUAL TURN ARMORED',a,flush=True)
