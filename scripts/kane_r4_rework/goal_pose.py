"""Separate owner-compare posing tool; never saves over any of the 45 original clips."""
import bpy,math
from mathutils import Matrix,Quaternion
def pose_to_goal(r):
 ad=r.animation_data;ad.action=None;ad.use_nla=False
 for pb in r.pose.bones:pb.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update()
 def rotate(n,axis,degrees):
  b=r.pose.bones[n];pivot=b.head.copy();b.matrix=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(degrees),4,axis)@Matrix.Translation(-pivot)@b.matrix;bpy.context.view_layer.update()
 for limb,sg in [('l',1),('r',-1)]:
  # Keep armature's original relation intact; adjust only compare pose: hands hang relaxed, boot stance wider.
  rotate('upperarm_'+limb,'Y',73.7*sg);rotate('upperarm_'+limb,'X',-.9)
  rotate('lowerarm_'+limb,'X',-7.8);rotate('lowerarm_'+limb,'Y',1.2*sg)
  rotate('hand_'+limb,'Y',-3.5*sg);rotate('hand_'+limb,'Z',-7.*sg)
  h=r.pose.bones['thigh_'+limb].head.x; sign=1 if h>0 else -1
  rotate('thigh_'+limb,'Y',-4.35*sign);rotate('foot_'+limb,'Y',4.35*sign)
  rotate('foot_'+limb,'Z',3.1*sign)
  side=-1 if limb=='l' else 1
  for j,finger in enumerate(['index','middle','ring','pinky']):
   for i,deg in [(1,16),(2,22),(3,12)]:
    b=r.pose.bones[f'{finger}_0{i}_{limb}'];b.rotation_mode='QUATERNION'
    b.rotation_quaternion=Quaternion((0,0,1),math.radians(sg*(deg+j*2.7)))
 bpy.context.view_layer.update()
