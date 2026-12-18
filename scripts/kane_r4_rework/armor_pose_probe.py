"""Extract indexed, evaluated Blender skinned geometry in the exact canonical body review pose."""
import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);lab=argv[1]
sys.path.insert(0,str(Path(__file__).resolve().parent));from goal_pose import pose_to_goal;from common import base
s=bpy.context.scene;r=bpy.data.objects['Armature'];r['Helmet']=0;r.data.pose_position='POSE';s.frame_set(2);pose_to_goal(r)
deps=bpy.context.evaluated_depsgraph_get();s.render.resolution_x=341;s.render.resolution_y=512;s.render.resolution_percentage=100
data={};rec={};cams={}
for o in s.objects:
 if o.type!='MESH' or not o.name[:2].isdigit() or o.name.startswith('01'):continue
 if not any(m.type=='ARMATURE' for m in o.modifiers):continue
 ev=o.evaluated_get(deps);m=ev.to_mesh();m.calc_loop_triangles()
 v=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 tri=np.empty(len(m.loop_triangles)*3,'i4');m.loop_triangles.foreach_get('vertices',tri);z=tri.reshape(-1,3)
 mat=np.asarray(ev.matrix_world,'f4');actual=v@mat[:3,:3].T+mat[:3,3]
 data[o.name]=actual;data[o.name+'#tri']=z
 rec[o.name]={'vertices':len(v),'tris':len(z),'bbox':[actual.min(0).tolist(),actual.max(0).tolist()],'materials':[c.name if c else '' for c in m.materials]}
 ev.to_mesh_clear()
for a in ['Front','Side','Back']:
 cam=bpy.data.objects['RW Goal | Body '+a];im=cam.data.background_images[0];assert im.image.packed_file and .37<im.alpha<.39
 q=world_to_camera_view(s,cam,Vector((0,0,0)))
 M=[list(world_to_camera_view(s,cam,Vector(v))-q) for v in [(1,0,0),(0,1,0),(0,0,1)]]
 cams[a]={'camera':cam.name,'base':list(q),'A':M,'size':[341,512],'artwork':im.image.name,'alpha':float(im.alpha)}
bones={}
for n in [x+s for x in ('clavicle_','upperarm_','lowerarm_','hand_') for s in ['r','l']]:
 b=r.data.bones[n];p=r.pose.bones[n]
 bones[n]={'rest_head':list(b.head_local),'rest_tail':list(b.tail_local),'posed_head':list(p.head),'posed_tail':list(p.tail),'rest_matrix':[list(q) for q in b.matrix_local],'posed_matrix':[list(q) for q in p.matrix]}
np.savez_compressed(root/'work'/('armor-pose-'+lab+'.npz'),**data)
(root/'work'/('armor-pose-'+lab+'.json')).write_text(json.dumps({'fixture':'Goal Stance Refined (comparison only, no new action in source)', 'cameras':cams,'bones':bones,'geometry':rec,'scene':s.name,'source_milestone':s.get('Rework milestone')},indent=2))
print('SKINNED_PROJECTIONS',len(rec),[(v,q['camera']) for v,q in cams.items()])
