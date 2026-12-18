"""Verify face-only edit against exact original cloth, hair and detachable helm over the unchanged library."""
import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);lane=A[1];s=bpy.context.scene;r=bpy.data.objects['Armature'];new=lane=='new';tag=A[2] if len(A)>2 else 'JawLipRim';only=A[3] if len(A)>3 else 'both'
assert s['Rework milestone']==('Goal'+tag if new else 'GoalRimSoft')
ad=r.animation_data;ad.action=None;ad.use_nla=True;r.data.pose_position='POSE'
sel=['16 • Kane face','04 • Oath scarf','17 • Ash hair','18 • Hair strands','19 • Brow strands','20 • Loose hair','01 • Vesper helm','02 • Blackened cuirass']
body={k:bpy.data.objects[k] for k in sel};O=np.load(R/'work'/'probe-EarWindowSoft.npz');N=np.load(R/'work'/('probe-'+tag+'.npz'))
assert set(O.files)==set(N.files);face=sel[0]
for k in O.files:
 if k==face:continue
 assert np.array_equal(O[k],N[k]),k
D=np.linalg.norm(N[face]-O[face],axis=1)
# Keep all artist-scoped vertices including far tails of the field for the geometric guard.
changed=D>1.e-7
assert changed.sum()>1000 and np.array_equal(O[face][:194],N[face][:194])
for o in s.objects:
 if o.type=='MESH':
  for m in o.modifiers:
   if m.type=='SUBSURF':m.show_viewport=False
T={};I={}
for name,o in body.items():
 o.data.calc_loop_triangles()
 V,P=zip(*[(tuple(t.vertices),t.polygon_index) for t in o.data.loop_triangles if name!=face or any(changed[k] for k in t.vertices)])
 B=np.asarray(sorted(set(q for t in V for q in t)),dtype='i4');M={v:k for k,v in enumerate(B)}
 I[name]=B;T[name]=([[M[k] for k in v] for v in V],P)
def coords(k,dg):
 o=body[k];a=o.evaluated_get(dg);m=a.to_mesh();assert len(m.vertices)==len(o.data.vertices)
 X=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',X);X=X.reshape(-1,3)[I[k]];A=np.asarray(a.matrix_world);a.to_mesh_clear()
 return X@A[:3,:3].T+A[:3,3]
def tree(k,X):
 a,p=T[k];return BVHTree.FromPolygons(X.tolist(),a,all_triangles=True,epsilon=.000018),p
focus=['Idle_Loop','Walk_Loop','Sprint_Loop','Sword_Attack','Punch_Cross','Jump_Start','Jump_Land','Roll','Pistol_Aim_Down','Death01','Sitting_Exit']
rows={}
for H,FU in [(False,True),(False,False),(True,True),(True,False)]:
 if only=='exposed' and H:continue
 r['Helmet']=float(H);r.update_tag();res={}
 acts=sorted(q.name for q in bpy.data.actions) if FU else focus
 ts=[.14,.5,.86] if FU else np.linspace(.025,.975,9)
 for act in acts:
  track=next(t for t in ad.nla_tracks if any(sp.action and sp.action.name==act for sp in t.strips))
  for t in ad.nla_tracks:t.is_solo=False;t.mute=t!=track
  F,G=track.strips[0].frame_start,track.strips[0].frame_end
  for u in ts:
   z=round(F+float(u)*(G-F),3);s.frame_set(int(z),subframe=z-int(z));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   X=coords(face,dg);lo=X.min(0);hi=X.max(0);B,ip=tree(face,X);cs={}
   for k in sel[1:]:
    if (k.startswith('01') and not H) or (k.startswith(('17','18','19','20')) and H):continue
    E=coords(k,dg)
    if (E.max(0)<lo).any() or (E.min(0)>hi).any():continue
    Z,jp=tree(k,E);hit=sorted({(ip[i],jp[j]) for i,j in B.overlap(Z)})
    if hit:cs[k]=hit
   res[act+'@'+str(z)]=cs
 k=('helmet' if H else 'exposed')+('-full' if FU else '-dense');rows[k]=res
 print(k,len(res),flush=True)
(R/'work'/f'jawlip-pose-{tag}-{lane}-{only}.json').write_text(json.dumps({'candidate_face_vertices':int(changed.sum()),'resolution':'actual export-sized Blender cage sampled in original native NLA; not continuous', 'poses':rows},separators=(',',':')))
