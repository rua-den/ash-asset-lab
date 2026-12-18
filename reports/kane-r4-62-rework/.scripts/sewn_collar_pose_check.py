import bpy,sys,numpy as np,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1];mode=A[2]
s=bpy.context.scene;r=bpy.data.objects['Armature'];r.data.pose_position='POSE';ad=r.animation_data;ad.action=None;ad.use_nla=True
sc=bpy.data.objects['04 • Oath outer roll study'];names=['01 • Vesper helm','02 • Blackened cuirass','07 • Spaulder.l','07 • Spaulder.r','08 • Rerebrace.l','08 • Rerebrace.r','16 • Kane face','17 • Ash hair','18 • Hair strands','20 • Loose hair','04 • Oath scarf'];obs=[sc]+[bpy.data.objects[k] for k in names]
T={}
for o in s.objects:
 if o.type=='MESH':
  for m in o.modifiers:
   if m.type=='SUBSURF':m.show_viewport=False
for o in obs:o.data.calc_loop_triangles();T[o.name]=[list(p.vertices) for p in o.data.loop_triangles]
def points(o,dg):
 obj=o.evaluated_get(dg);m=obj.to_mesh();n=len(o.data.vertices);assert n==len(m.vertices);V=np.empty(n*3,'f4');m.vertices.foreach_get('co',V);M=np.asarray(obj.matrix_world);obj.to_mesh_clear();return V.reshape((-1,3))@M[:3,:3].T+M[:3,3]
def tree(o,v):return BVHTree.FromPolygons(v.tolist(),T[o.name],all_triangles=True,epsilon=.000018)
defs=['Idle_Loop','Walk_Loop','Sprint_Loop','Sword_Attack','Punch_Cross','Jump_Start','Jump_Land','Roll','Pistol_Aim_Down','Death01','Sitting_Exit']
G=[('full',sorted(a.name for a in bpy.data.actions),[.14,.50,.86]),('dense',defs,np.linspace(.025,.975,9))] if mode=='full' else [('scout',['Idle_Loop','Sprint_Loop','Sword_Attack','Roll','Death01'],[.14,.50,.86])]
data=[];stat={};anchor=[]
for helmet in (False,True):
 r['Helmet']=float(helmet);r.update_tag()
 for lab,actions,ts in G:
  for n in actions:
   tr=next(t for t in ad.nla_tracks if any(z.action and z.action.name==n for z in t.strips))
   for t in ad.nla_tracks:t.is_solo=False;t.mute=t!=tr
   start,end=tr.strips[0].frame_start,tr.strips[0].frame_end
   for u in ts:
    f=round(start+(end-start)*u,3);s.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();assert sc.hide_viewport==helmet and sc.hide_render==helmet
    if helmet:
     # Verify the true visibility driver/scene state and unchanged stock collar, NOT 'zero-capacity geo tests of invisible thing'.
     assert len(bpy.data.objects['04 • Oath scarf'].data.vertices)==1789
     data.append([int(helmet),n,f,{'HELMET': 'existing scarf; experimental separate rim correctly hidden'}]);continue
    v=points(sc,dg);lo=v.min(0);hi=v.max(0);B=tree(sc,v);issues={}
    for o in obs[1:]:
     if o.name.startswith('01 ') and not helmet:continue
     p=points(o,dg)
     if np.any(p.min(0)>hi) or np.any(p.max(0)<lo):continue
     if o==obs[-1]:
      e=np.linalg.norm(v[-2:]-p[[1640,1605]],axis=1);anchor.append([n,f,float(e[0]),float(e[1])])
     count=B.overlap(tree(o,p))
     if count:
      ids=np.unique([i for t,j in count for i in T[sc.name][t]])
      issues[o.name]=[len(count),list(map(int,ids))]
      stat[o.name]=stat.get(o.name,0)+1
    data.append([int(helmet),n,f,issues])
   (R/'work'/(tag+'-crescent.progress')).write_text(f'{len(data)} {n}')
(R/'work'/(tag+'-'+mode+'-contacts.json')).write_text(json.dumps({'mode':mode,'frames':len(data),'summary':stat,'weld_distance_m':anchor,'native_frames':data},separators=(',',':')))
print('NATIVE',len(data),stat)
