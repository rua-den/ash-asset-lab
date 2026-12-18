"""Diagnostic: actual repeated Roll poses with the real face-tracking camera and body/cloth visible."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1];s=bpy.context.scene;r=bpy.data.objects['Armature']
r['Helmet']=0.;r.update_tag();r.data.pose_position='POSE';ad=r.animation_data;ad.action=None;ad.use_nla=True
z=next(t for t in ad.nla_tracks if t.name=='Roll')
for t in ad.nla_tracks:t.is_solo=False;t.mute=t!=z
pb=next(p for p in r.pose.bones if p.name.lower()=='head')
P=R/'render'/tag/'roll';P.mkdir(parents=True,exist_ok=True)
cams={k:bpy.data.objects['RW Goal | Face '+k] for k in ('Front','Side')}
fixed={k:o.matrix_world.copy() for k,o in cams.items()}
RIG=r.matrix_world.copy()
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.render.use_persistent_data=True
s.render.resolution_x=s.render.resolution_y=400;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for frame,views in [(11.55,['Front']), (16.775,['Front','Side'])]:
 s.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update()
 # Only the diagnostic camera follows the existing head transform, the same on old and new.
 M=RIG@pb.matrix@pb.bone.matrix_local.inverted()@RIG.inverted()
 for name in views:
  cm=cams[name];cm.matrix_world=M@fixed[name];s.camera=cm;bpy.context.view_layer.update()
  s.render.filepath=str(P/(f'{name}-{frame:.3f}.png'));bpy.ops.render.render(write_still=True)
  print('ACTUAL ROLL FRAME',frame,name,'with camera tracked to the stock head bone, not altered animation',flush=True)
