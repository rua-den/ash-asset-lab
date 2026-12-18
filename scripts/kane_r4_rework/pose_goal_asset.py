"""Isolated reusable custom FK stance; do not add a 46th action to the game asset."""
import sys,bpy,math,hashlib,json
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);sys.path.insert(0,str(Path(__file__).resolve().parent));from goal_pose import pose_to_goal as custom_neutral
r=bpy.data.objects['Armature'];r.data.pose_position='POSE';custom_neutral(r);basis={p.name:p.matrix_basis.copy() for p in r.pose.bones};ad=r.animation_data;a=bpy.data.actions.new('Kane RW | Goal Stance Refined');ad.action=a
for b in r.pose.bones:
 b.matrix_basis=basis[b.name];b.rotation_mode='QUATERNION'
 for prop in ['location','rotation_quaternion','scale']:
  b.keyframe_insert(data_path=prop,frame=1,group=b.name)
a.asset_mark();a.use_fake_user=True;a.asset_data.description='Standing front / profile / back based on Kane owner neutral Goal. Separate, non-destructive presentation pose.';a.asset_data.tags.new('Kane');a.asset_data.tags.new('standing')
out=root/'delivery/Kane-Goal-Stance-Refined.blend';bpy.data.libraries.write(str(out),{a},fake_user=True,compress=True)
print('POSE_ASSET',a.name,len(basis),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
