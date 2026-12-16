"""Blender GUI/MCP read-only glove fit probe; execute on a clean imported Kagari GLB.
Input is the current Blender scene. Output is JSON at probe_output (relative path).
Uses evaluated skin and accessory surfaces. No mesh/material/animation data edits.
Temporarily isolates NLA tracks and clears dormant shape weights; then restores state.
"""
from pathlib import Path
from collections import Counter, defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import combinations
import json,math
import bpy
import numpy as np

probe_output=globals().get("GLV_PROBE_FILE","glove-probe.json")
label=globals().get("GLV_PROBE_LABEL","current_import")
assert not bpy.app.background and bpy.types.blendermcp_server.running
scene=bpy.context.scene
arm=bpy.data.objects['Armature']
g=bpy.data.objects['K_Gloves']
s=bpy.data.objects['Superhero_Female']
assert len(arm.data.bones)==65 and len(arm.animation_data.nla_tracks)==53
assert all(len(p.vertices)==3 for o in (g,s) for p in o.data.polygons)
graph=bpy.context.evaluated_depsgraph_get()
def group(o,v):
 w={}
 for k in o.data.vertices[v].groups:
  name=o.vertex_groups[k.group].name
  w[name]=w.get(name,0.)+k.weight
 return w
def rest_verts(o):return [o.matrix_world@v.co for v in o.data.vertices]
g0=rest_verts(g);s0=rest_verts(s)
tri={o:[tuple(f.vertices)for f in o.data.polygons]for o in (g,s)}
def center(verts,face):return sum((verts[i]for i in face),Vector())/3.
def is_digit(name):
 return name.startswith(('thumb_', 'index_', 'middle_', 'ring_', 'pinky_'))
def classify(face,side):
 weights=Counter()
 for i in face:weights.update(group(s,i))
 # Region definitions are anatomical in bind space, independent of crossed-arm poses.
 co=center(s0,face);x=abs(co.x)
 if x<.649:return 'wrist_cuff'
 if x>.699:return 'finger_opening'
 n=max(weights,key=weights.get) if weights else ''
 if is_digit(n):return 'thumb_opening' if 'thumb_' in n else 'finger_opening'
 return 'palm_or_dorsum'
def q(v):return tuple(round(x,5)for x in v)
params={}
for side,sign in [('L',1),('R',-1)]:
 gf=[f for f in tri[g] if sign*center(g0,f).x>.59]
 sf=[f for f in tri[s] if sign*center(s0,f).x>.589]
 zones=[classify(f,side)for f in sf]
 # Weld seam-identical bind points for finding true open boundaries.
 keys={}
 edge=Counter()
 for f in gf:
  for u,v in combinations(f,2):
   uu,vv=q(g0[u]),q(g0[v]);k=tuple(sorted((uu,vv)))
   if uu!=vv:edge[k]+=1;keys[k]=(u,v)
 # Remove actual face normals whose rest radial orientation is ambiguous, e.g. top-stitch pin end caps.
 orientation=[]
 for face in gf:
  a,b,c=(g0[v]for v in face)
  nv=(b-a).cross(c-a).normalized()
  h=center(g0,face)
  radial=Vector((0.,h.y-.046,h.z-1.414)).normalized()
  align=nv.dot(radial)
  orientation.append(1 if align>.19 else -1 if align<-.19 else 0)
 params[side]=(gf,sf,zones,orientation,[keys[e]for e,n in edge.items()if n==1])
def eval_points(o):
 ob=o.evaluated_get(graph)
 return [ob.matrix_world@v.co for v in ob.data.vertices]
def probe():
 graph.update()
 gp=eval_points(g);sp=eval_points(s);out={}
 for side,(gf,sf,zones,orientation,bd) in params.items():
  gb=BVHTree.FromPolygons(gp,gf,all_triangles=True)
  sb=BVHTree.FromPolygons(sp,sf,all_triangles=True)
  occ=gb.overlap(sb)
  hits=Counter(zones[j]for i,j in occ)
  upper=defaultdict(float)
  flagged=Counter()
  landmarks=[]
  B=np.asarray([[gp[a][:],gp[b][:]]for a,b in bd],dtype=float).reshape((-1,2,3))
  x=B[:,0];d=B[:,1]-x
  dd=np.maximum(np.sum(d*d,axis=1),1e-12)
  for fi in sorted(set(j for i,j in occ)):
   zone=zones[fi]
   if zone not in ('wrist_cuff','palm_or_dorsum'):continue
   verts=[sp[k]for k in sf[fi]]
   c=sum(verts,Vector())/3.
   points=[c]+[c.lerp(p,.58)for p in verts]
   inside=False
   for p in points:
    near,norm,idx,r=gb.find_nearest(p,.020)
    if near is None or not orientation[idx]:continue
    v=np.array(near)-x
    if len(v):
     t=np.clip(np.sum(v*d,axis=1)/dd,0,1)
     if np.min(np.linalg.norm(v-d*t[:,None],axis=1))<.0034:continue
    protrudes=(p-near).dot(norm)*orientation[idx]
    if protrudes>0.0:
     upper[zone]=max(upper[zone],protrudes)
     inside|=protrudes>.0017
     if protrudes>.0017:
      landmarks.append((round(1000*protrudes,3),zone,tuple(round(float(x),5)for x in center(s0,sf[fi])),tuple(sf[fi])))
   if inside:flagged[zone]+=1
  out[side]={'triangle_pairs':len(occ),'skin_triangles':len({j for _,j in occ}),'by_skin_bind_region':dict(hits),'interior_proxy_face_count':dict(flagged),'max_proxy_mm':{k:round(v*1000,3)for k,v in upper.items()},'landmarks_mm_region_bindXYZm_skinVertexIds':sorted(landmarks,reverse=True)[:8]}
 return out
pose_state={p.name:p.matrix_basis.copy()for p in arm.pose.bones}
frame=(scene.frame_current,scene.frame_subframe)
shape_keys=[o.data.shape_keys for o in scene.objects if o.type=='MESH' and o.data.shape_keys]
ad=[o.animation_data for o in [arm]+shape_keys if o.animation_data]
snapshot=[(a,a.action,[t.mute for t in a.nla_tracks])for a in ad]
values=[(p,p.value)for sk in shape_keys for p in sk.key_blocks[1:]]
def choose(n=None,f=0.):
 for a in ad:
  a.action=None
  for t in a.nla_tracks:t.mute=t.name!=n
 for p,_ in values:p.value=0.
 for p in arm.pose.bones:p.matrix_basis.identity()
 if n:
  strip=arm.animation_data.nla_tracks[n].strips[0]
  at=strip.frame_start+f*(strip.frame_end-strip.frame_start)
  scene.frame_set(math.floor(at),subframe=at-math.floor(at))
 else:scene.frame_set(1)
 bpy.context.view_layer.update()
keyframes=[('Idle_Loop',.12),('Walk_Loop',.35),('Jog_Fwd_Loop',.50),('Sprint_Loop',.20),('Jump_Loop',.43),('Roll',.40),('KGR_Slash_Diag_LR_V1',.41),('KGR_Bow_Fire_V1',.52)]
additional=['KGR_Punch_Lead_V1','KGR_Slash_Diag_LR_V1','KGR_Slash_Diag_RL_V1','KGR_Slash_Rising_V1','KGR_Bow_Fire_V1','Sword_Attack','Walk_Loop','Sprint_Loop','Jump_Land','Roll']
d={'label':label,'method':'Per-side BVH triangle pair overlaps, source skin only. L = + bind X. Regions use rest X and strongest bone. 3.4 mm welded-open-edge exclusion and 1.7 mm signed normal stretch proxy on palm/cuff skin triangle center and 3 interior samples; only candidate clip, not proof of mesh volume or visual severity. Tri lattice and material splits affect counts; compare only matched topology. Finger/thumb edge pair counts are intentionally retained, not classified defects.','major':{},'clips':{}}
try:
 choose()
 d['rest']=probe()
 for n,f in keyframes:
  choose(n,f);d['major'][n]={'ratio':f,'sides':probe()}
 for n in additional:
  rows=[]
  fs=sorted(set(i/16 for i in range(16))|({.41}if n=='KGR_Slash_Diag_LR_V1'else {.52}if n=='KGR_Bow_Fire_V1'else set()))
  for f in fs:
   choose(n,f);rows.append({'ratio':f,'sides':probe()})
  d['clips'][n]=rows
 Path(probe_output).write_text(json.dumps(d,indent=2)+'\n')
 print(json.dumps({'label':label,'rest':d['rest'],'major':d['major'],'samples':1+len(d['major'])+sum(len(x)for x in d['clips'].values())}))
finally:
 for a,action,mutes in snapshot:
  a.action=action
  for t,m in zip(a.nla_tracks,mutes):t.mute=m
 for p,v in values:p.value=v
 for p in arm.pose.bones:p.matrix_basis=pose_state[p.name]
 scene.frame_set(frame[0],subframe=frame[1])
 bpy.context.view_layer.update()
