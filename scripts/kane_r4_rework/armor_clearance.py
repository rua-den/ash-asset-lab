"""A deterministic screen/publish-independent check of possible hard-armor crossings in original clips."""
import sys,json,bpy,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);lab=argv[1];schedule=argv[2] if len(argv)>2 else 'core';mode=argv[3] if len(argv)>3 else '';guide=mode in ('guard','contacts')
s=bpy.context.scene;r=bpy.data.objects['Armature'];r.data.pose_position='POSE';r['Helmet']=0;ad=r.animation_data;ad.action=None;ad.use_nla=True
doc={q.name:q for q in s.objects if q.type=='MESH' and q.name[:2].isdigit()}
by_code={}
for k,o in doc.items():by_code.setdefault(k[:2],[]).append(o)
pairs=[]
def add(x,y,kind):
 a,b=doc[x],doc[y];pairs.append((a,b,kind))
for side in ['r','l']:
 for c,C in [('07','Spaulder'),('08','Rerebrace'),('09','Couters'),('10','Vambrace'),('11','Gauntlet')]:
  key=c+' • '+C+'.'+side
  if c in ('07','08','09','10'):
   for other in ('02 • Blackened cuirass','03 • Sliding plackart','04 • Oath scarf'):
    add(key,other,'cross_part')
  if c=='10':
   add(key,'05 • Sword belt','cross_part')
   add(key,'12 • Cuisses.'+side,'cross_part')
   add(key,'07 • Spaulder.'+side,'cross_part')
   add(key,'11 • Gauntlet.'+side,'hinge_mate')
  if c=='09':add(key,'10 • Vambrace.'+side,'hinge_mate')
  if c=='08':add(key,'09 • Couters.'+side,'hinge_mate')
  if c=='07':
   add(key,'08 • Rerebrace.'+side,'hinge_mate')
   add(key,'16 • Kane face','cross_part')
add('10 • Vambrace.r','10 • Vambrace.l','cross_part')
cases=['Idle_Loop','Walk_Loop','Sprint_Loop','Sword_Idle','Sword_Attack','Sword_Attack_RM','Hit_Chest','Punch_Cross','Punch_Jab','Jump_Start','Jump_Loop','Jump_Land','Roll','Crouch_Fwd_Loop']
if schedule=='full':cases=[a.name for a in bpy.data.actions]
elif schedule=='focus':cases=['Sword_Attack','Punch_Jab','Death01','Pistol_Aim_Down','Pistol_Aim_Neutral','Pistol_Shoot','Push_Loop','Sitting_Exit']
elif schedule!='core':raise ValueError(schedule)
percentages={'core':[.06,.24,.50,.74,.94],'full':[.14,.50,.86],'focus':[float(q) for q in np.linspace(.015,.985,15)]}[schedule]
ids={o.name:o for a,b,_ in pairs for o in [a,b]}
series={}
tracked={o.name for pair in pairs for o in pair[:2] if o.name[:2] in ('07','08','09','10')}
mind={k:np.full(len(doc[k].data.vertices),.12,dtype='f4') for k in tracked} if guide else {}
hits={k:np.zeros(len(doc[k].data.vertices),bool) for k in tracked} if guide else {}
global_motion={}

for act in cases:
 T=next((t for t in ad.nla_tracks if any(p.action and p.action.name==act for p in t.strips)),None)
 if not T:raise ValueError(('Missing original clip',act))
 for t in ad.nla_tracks:t.is_solo=False;t.mute=t!=T
 start,end=float(T.strips[0].frame_start),float(T.strips[0].frame_end)
 times=[round(start+(end-start)*p,3) for p in percentages]
 for frame in times:
  s.frame_set(int(frame),subframe=frame-int(frame));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  rows={};bvh={};P={}
  global_motion[act+'@'+str(frame)]=[list(r.pose.bones[k].head) for k in ['hand_l','hand_r','clavicle_l','clavicle_r']]
  for k,o in ids.items():
   p=o.evaluated_get(dg);m=p.to_mesh();m.calc_loop_triangles();v=[p.matrix_world@a.co for a in m.vertices]
   tri=[tuple(t.vertices) for t in m.loop_triangles];pol=[t.polygon_index for t in m.loop_triangles]
   bb=[tuple(min(vv[d] for vv in v) for d in range(3)),tuple(max(vv[d] for vv in v) for d in range(3))]
   bvh[k]=(BVHTree.FromPolygons(v,tri,all_triangles=True,epsilon=.00002),pol,bb)
   if guide and k in tracked:
    assert len(v)==len(mind[k])
    P[k]=np.asarray([tuple(t) for t in v],dtype='f4')
   p.to_mesh_clear()
  for a,b,k in pairs:
   A,ap,ab=bvh[a.name];B,bp,bb=bvh[b.name]
   n=0;raw=[]
   if not any(ab[1][j]<bb[0][j] or bb[1][j]<ab[0][j] for j in range(3)):
    raw=A.overlap(B);n=len({(ap[i],bp[j]) for i,j in raw})
   if guide and k=='cross_part':
    pairs_guard=[(a,B,bb,ap,0),(b,A,ab,bp,1)]
    for g,T,bounds,poly,idx in pairs_guard:
     if g.name not in tracked:continue
     # Margin also reserves the shape's potential displacement during an original excursion.
     q=P[g.name]
     bb0=np.asarray(bounds[0]);bb1=np.asarray(bounds[1])
     ii=np.where(((q>bb0-.072)&(q<bb1+.072)).all(1))[0]
     md=mind[g.name]
     if mode=='guard':
      for j in ii:
       v0,n0,index,length=T.find_nearest(Vector(q[j]), min(.073,float(md[j])))
       if v0 is not None and length<md[j]:md[j]=length
     if raw:
      for poly_id in {poly[pair[idx]] for pair in raw}:
       hits[g.name][list(g.data.polygons[poly_id].vertices)]=True
   rows[a.name+' / '+b.name]=[k,n]
  series[act+'@'+str(frame)]=rows
if guide:
 values={}
 for k in sorted(tracked):values[k]=mind[k];values[k+'#contact_polygons']=hits[k]
 np.savez_compressed(root/'work'/('armor-pose-clearance-field-'+lab+'.npz'),**values)
 (root/'work'/('armor-pose-clearance-field-'+lab+'.json')).write_text(json.dumps({k:{'min_distance_max_sample_m':float(mind[k].max()),'any_contact_vertices':int(hits[k].sum()),'vertex_count':len(hits[k])} for k in sorted(tracked)},indent=2))
print('COLLISION SAMPLES',len(series),len(pairs),'groups per sampled frame; existing authored intersections are expected')
(root/'work'/('armor-clearance-'+lab+'.json')).write_text(json.dumps({'schedule':schedule,'cases':cases,'frames':series,'world_joint_heads':global_motion,'source_milestone':s.get('Rework milestone'),'method':'evaluated per-frame Blender triangles, canonical polygon-ID overlap count; seam mates separately distinguished. Does not prove continuous motion.'},indent=1))
