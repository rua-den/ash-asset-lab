"""Near-eye rig check in the approved original expressions, not a pixel-likeness score."""
from pathlib import Path
import hashlib,bpy,sys,ctypes,json,numpy as np
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1];stamp=A[2] if len(A)>2 else tag
s=bpy.context.scene;r=bpy.data.objects['Armature'];r.data.pose_position='REST';r['Helmet']=0
o=bpy.data.objects['16 • Kane face'];keys=o.data.shape_keys.key_blocks
for m in o.modifiers:
 if m.type=='SUBSURF':m.show_viewport=False
C=json.loads((R/'work'/f'probe-{tag}.json').read_text())['cameras']
mask=ctypes.CDLL(str(R/'work/raster.so')).mask;mask.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*5+[ctypes.c_int]
top=512;states={'rest':{},'blink_right_half':{'Blink.R':.5},'blink_left_half':{'Blink.L':.5},'blink_right':{'Blink.R':1},
'blink_left':{'Blink.L':1},'both_closed':{'Blink.R':1.,'Blink.L':1.},'brow_right':{'Brow Lift.R':1.},'brow_left':{'Brow Lift.L':1.},'half_smile':{'Half Smile':1.}}
s.frame_set(2);matrix=np.asarray(o.matrix_world)
r.animation_data.use_nla=False
out={}
for stamp_key,K in states.items():
 for a in list(keys)[1:]:a.value=K.get(a.name,0)
 o.data.update();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();z=o.evaluated_get(dg)
 for n,x in K.items():assert abs(z.data.shape_keys.key_blocks[n].value-x)<1.e-5,(n,x)
 m=z.to_mesh();assert len(m.vertices)==len(o.data.vertices)
 V=np.empty(3*len(m.vertices),'f4');m.vertices.foreach_get('co',V);V=V.reshape(-1,3)@matrix[:3,:3].T+matrix[:3,3]
 m.calc_loop_triangles();ntri=len(m.loop_triangles);tris=np.empty(ntri*3,'i4');m.loop_triangles.foreach_get('vertices',tris)
 mat=np.empty(ntri,'i4');m.loop_triangles.foreach_get('material_index',mat);mt=mat+1;z.to_mesh_clear()
 out[stamp_key]={}
 for cam in ('Face Front','Face Side'):
  c=C['RW Goal | '+cam];p=V@np.asarray(c['basis'])+np.asarray(c['origin']);p[:,0]*=top;p[:,1]=(1-p[:,1])*top;p=np.ascontiguousarray(p,'f4')
  d=np.full((top,top),100.,'f4');rgb=np.zeros((top,top),'u1')
  mask(top,top,ntri,p.ctypes.data,tris.ctypes.data,mt.ctypes.data,d.ctypes.data,rgb.ctypes.data,0)
  Y,X=np.where(rgb==2);ap=[int((X<255).sum()),int((X>=255).sum())] if cam=='Face Front' else [len(X)]
  out[stamp_key][cam]={'amber_material_visible_raster_px':ap,'native_glint_material_visible_px':int(np.sum(rgb==3)),'median_lid_iris_boundary_y':float(np.median(Y)) if Y.size else None}
tag_in=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
(R/'work'/f'native-face-motion-{stamp}.json').write_text(json.dumps({'source_sha256':tag_in,'values':out,'scope':'Nine extra real Blender key poses, F5-equivalent face cage, no translucency, no hair occluders, skin/iris semantic contour proxy only. Not a screenshot or browser.'},indent=2))
print('Loaded native expressions',list(states), 'mesh vertices', len(o.data.vertices))
