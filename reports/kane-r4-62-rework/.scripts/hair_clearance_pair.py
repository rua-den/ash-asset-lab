"""Fast full old/new compare at actual evaluated Blender poses, using exact pre/post native hair rest vectors."""
import bpy,sys,numpy as np,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);sel=A[1] if len(A)>1 else 'both';out=R/'work'
old=A[2] if len(A)>2 else 'FringeHybrid';new=A[3] if len(A)>3 else 'SideWave';file_tag=f'pair-{new}' if old!='FringeHybrid' or new!='SideWave' else 'pair'
P0=np.load(out/f'probe-{old}.npz');P1=np.load(out/f'probe-{new}.npz')
J0=json.loads((out/f'probe-{old}.json').read_text())
s=bpy.context.scene;r=bpy.data.objects['Armature']
assert s.get('Rework milestone')=='Goal'+new
r['Helmet']=0;r.data.pose_position='POSE';N=r.animation_data;N.action=None;N.use_nla=True
# Test the same artist-mesh resolution exported in glTF (no Blender-only subdiv), without saving.
bpy_only_subsurf=[]
for o0 in s.objects:
 if o0.type!='MESH':continue
 for q0 in o0.modifiers:
  if q0.type=='SUBSURF' and q0.show_viewport:
   bpy_only_subsurf.append((o0.name,q0.name));q0.show_viewport=False
bpy.context.view_layer.update()

hair=['17 • Ash hair','18 • Hair strands','20 • Loose hair']
hair=[k for k in hair if np.max(np.linalg.norm(P0[k]-P1[k],axis=1))>9.9e-5]
assert hair
body=['02 • Blackened cuirass','04 • Oath scarf','07 • Spaulder.l','07 • Spaulder.r']
if '04 • Oath outer roll study' in P0.files and '04 • Oath outer roll study' in P1.files:
 body.append('04 • Oath outer roll study')
assert all(np.array_equal(P0[k],P1[k]) for k in body)
U={n:bpy.data.objects[n] for n in hair+body};P={};I={};Md={};Di={}
for k,o in U.items():
 t=o.data;o.data.calc_loop_triangles()
 vec=np.empty(3*len(t.vertices),np.float32); t.vertices.foreach_get('co',vec); vec=vec.reshape(-1,3)
 if k in hair:
  assert np.array_equal(P1[k],vec)
  assert o.matrix_world==Matrix(J0['objects'][k]['matrix'])
  h=o.vertex_groups['Head'].index;bone_names={b.name for b in r.data.bones if b.use_deform}
  exact=np.array([any(g.group==h and abs(g.weight-1.)<1.e-7 for g in v.groups) and all(g.group==h or o.vertex_groups[g.group].name not in bone_names or abs(g.weight)<1e-8 for g in v.groups) for v in t.vertices])
  d=P0[k]-P1[k];diff=np.linalg.norm(d,axis=1);changed=diff>9.9e-5;Md[k]=int(changed.sum())
  T=[(tuple(u.vertices),u.polygon_index) for u in t.loop_triangles if any(changed[i] for i in u.vertices)]
  use=sorted(set(i for u,_ in T for i in u));assert exact[use].all(),k
  Di[k]=np.ascontiguousarray(d[use],np.float32);I[k]=np.asarray(use)
  mods=[m.type for m in o.modifiers if m.show_viewport];assert mods==['ARMATURE'],(k,mods)
  assert o.modifiers[0].object==r and o.modifiers[0].use_vertex_groups
 else:
  T=[(tuple(u.vertices),u.polygon_index) for u in t.loop_triangles]
  use=range(len(t.vertices));I[k]=slice(None)
 shift={n:i for i,n in enumerate(use)}
 P[k]=[[tuple(shift[w] for w in u) for u,_ in T],[z for _,z in T]]
case_all=sorted(a.name for a in bpy.data.actions)
case_dense=['Idle_Loop','Walk_Loop','Sprint_Loop','Sword_Attack','Punch_Cross','Jump_Start','Jump_Land','Roll','Pistol_Aim_Down','Death01','Sitting_Exit']
b0=r.data.bones['Head'].matrix_local.inverted()
eps=1.6e-6;calibration={}
hot={'Roll':['f11.550','f16.775','f22.0'],'Sword_Attack':['f17.537'],'Idle_Loop':[.5],'Walk_Loop':[.5],'Jump_Land':[.24,.5],'Punch_Cross':[.5]}
loop_steps=[('full',case_all,[.14,.50,.86]),('dense',case_dense,np.linspace(.025,.975,9))]
if sel=='quick':loop_steps=[('quick',list(hot),[])]
for schedule,case,time in loop_steps:
 if sel!='both' and sel!=schedule:continue
 series={'old':{},'new':{}};witness=[]
 for act in case:
  t=next(t for t in N.nla_tracks if any(q.action and q.action.name==act for q in t.strips))
  for tr in N.nla_tracks:tr.is_solo=False;tr.mute=tr!=t
  a,b=t.strips[0].frame_start,t.strips[0].frame_end
  for u in (hot[act] if sel=='quick' else time):
   f=float(u[1:]) if isinstance(u,str) else round(a+(b-a)*u,3)
   assert a<=f<=b,(act,f,a,b)
   s.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   mat_arm=r.matrix_world @ r.pose.bones['Head'].matrix @ b0 @ r.matrix_world.inverted()
   arr={'old':{},'new':{}};bd={};body_x={}
   for k,o in U.items():
    E=o.evaluated_get(dg);M=E.to_mesh() if k in body else E.data
    assert len(M.vertices)==len(o.data.vertices),(k,len(M.vertices),len(o.data.vertices))
    subs=I[k];raw=np.empty(3*len(M.vertices),'f4');M.vertices.foreach_get('co',raw);raw=raw.reshape(-1,3)
    l=np.asarray(E.matrix_world,dtype=np.float64);new=raw[subs]@l[:3,:3].T+l[:3,3]
    b1=np.asarray(mat_arm@o.matrix_world,dtype=np.float64)
    if k in hair:
     static=P1[k][subs]@b1[:3,:3].T+b1[:3,3]
     error=float(np.max(abs(static-new)));assert error<eps,(k,act,f,error)
     calibration[k]=max(calibration.get(k,0.),error)
     old=new+Di[k]@b1[:3,:3].T
     arr['old'][k]=old;arr['new'][k]=new
    else:body_x[k]=new;E.to_mesh_clear()
   native={}
   def box(a):return a.min(0),a.max(0)
   def touching(a,b):
    x,q=a;y,r=b;return not(np.any(q<y)|np.any(r<x))
   bboxes={k:box(v) for k,v in body_x.items()}
   def tree(k,v):
    tri,pol=P[k]
    return BVHTree.FromPolygons(v.tolist(),tri,all_triangles=True,epsilon=.000018),pol
   for lane,points in arr.items():
    res={}
    for k,H in points.items():
     bb=box(H);scope=[q for q in body if touching(bb,bboxes[q])]
     if not scope:continue
     T,ids=tree(k,H)
     for q in scope:
      if q not in native:native[q]=tree(q,body_x[q])
      V,jj=native[q];v=sorted({(ids[aa],jj[bb]) for aa,bb in T.overlap(V)})
      if v:res[k+' / '+q]=v
    series[lane][act+'@'+str(f)]=res
  # A heartbeat used to avoid discarding real work when executing long stages.
  (out/f'{file_tag}-contact-{schedule}.progress').write_text(f'{len(series["old"])} sampled through {act}\n')
 for lane,values in series.items():
  receipt={'method':'actual evaluated native polygons at original NLA frames; independently verified head-only transforms for each changed vertex. Old rest positions from exact prior editable; same preserved weights, binding, object transforms and data topology.',
   'mesh_resolution':'exported pre-subdivision cage; disabled Blender-viewport subdivision only inside this unsaved proof process','tested_frames':len(values),'tracks':case,'counts':Md,'series':values,'max_head_rig_prediction_difference_m':calibration}
  (out/f'hair-clearance-{file_tag}-{lane}-{schedule}.json').write_text(json.dumps(receipt,separators=(',',':'))+'\n')
 print('Exact native both stages',schedule,len(series['old']),calibration)
