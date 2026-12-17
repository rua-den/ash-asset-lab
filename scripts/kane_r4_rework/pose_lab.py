import bpy,math
from mathutils import Matrix
def custom_neutral(r):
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
