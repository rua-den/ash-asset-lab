"""View-ray skin coverage calibration, read-only mesh test for a live Kagari import.
The guarded central cuff/dorsum bands deliberately omit most distal finger openings.
Counts of projected visible sample faces are not total coverage percentages.
"""
from pathlib import Path
from collections import Counter
import bpy, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert not bpy.app.background and bpy.types.blendermcp_server.running
out=globals().get('GLV_VIS_FILE','glove-rays.json')
label=globals().get('GLV_LABEL','current_import')
O=bpy.data.objects
arm=O['Armature']
S=O['Superhero_Female'];G=O['K_Gloves'];W=O['K_Wraps']
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
space={ob:[ob.matrix_world@v.co for v in ob.data.vertices]for ob in (S,G,W)}
def getfaces(ob,side):
 sign=+1 if side=='L'else -1
 return [tuple(f.vertices)for f in ob.data.polygons if sign*(sum(space[ob][v].x for v in f.vertices)/3)>.588]
def center(vs,tri):
 return sum((vs[i]for i in tri),Vector())/3.
def rest_region(p):
 # Narrow hand bands agreed with bind geometry & original viewport; keep a symmetric
 # guard interval between wrist and central dorsum; exclude distal fingers.
 x=abs(p.x)
 if .601<x<.642:return 'cuff_core'
 if .649<x<.684 and .009<p.y<.092:return 'palm_core'
 return ''
geom={}
for side in 'LR':
 f={o:getfaces(o,side)for o in (S,G,W)}
 p=[center(space[S],t)for t in f[S]]
 r=[rest_region(q)for q in p]
 geom[side]=f,r,p
def evalpose():
 dg.update()
 ps={}
 for ob in (S,G,W):
  obj=ob.evaluated_get(dg)
  ps[ob]=[obj.matrix_world@v.co for v in obj.data.vertices]
 ans={}
 for side in 'LR':
  faces,where,bp=geom[side]
  sface=faces[S]
  bv={o:BVHTree.FromPolygons(ps[o],faces[o],all_triangles=True)for o in (S,G,W)}
  view=arm.pose.bones['hand_'+side.lower()].matrix @ arm.data.bones['hand_'+side.lower()].matrix_local.inverted()
  sign=1 if side=='L'else -1
  a={}
  for name,vec in [('dorsal',(.22*sign,-.47,.87)),('palm',(.18*sign,.50,-.85)),('edge',(.18*sign,-.95,-.30)),('ulnar',(.25*sign,.98,.05))]:
   d=(view.to_3x3()@Vector(vec)).normalized()
   cases=[];covered=set();core=Counter();seen=Counter()
   for i,t in enumerate(sface):
    region=where[i]
    if not region:continue
    vs=[ps[S][j]for j in t]
    n=(vs[1]-vs[0]).cross(vs[2]-vs[0]).normalized()
    if n.dot(d)<.26:continue
    c= sum(vs,Vector())/3.
    eligible=False;visible=False
    for p in [c]+[c.lerp(v,.48)for v in vs]:
     origin=p+d*.20
     s_hit=bv[S].ray_cast(origin,-d,.20025)
     if s_hit[0]is None or s_hit[2]!=i or (s_hit[0]-p).length>.00035:continue
     eligible=True
     g_hit=bv[G].ray_cast(origin,-d,.1997)
     w_hit=bv[W].ray_cast(origin,-d,.1997)
     if g_hit[0]is None and w_hit[0]is None:visible=True
    if eligible:core[region]+=1
    if visible:seen[region]+=1;cases.append([region,[round(x,5)for x in bp[i]],t])
   a[name]={'total_exterior_central_skin_faces':dict(core),'visible_faces':dict(seen),'bind_landmarks':cases}
  ans[side]=a
 return ans
p0={p.name:p.matrix_basis.copy()for p in arm.pose.bones}
f0=(sc.frame_current,sc.frame_subframe)
ks=[o.data.shape_keys for o in sc.objects if o.type=='MESH' and o.data.shape_keys]
ad=[o.animation_data for o in [arm]+ks if o.animation_data]
saved=[(a,a.action,[t.mute for t in a.nla_tracks])for a in ad]
values=[(b,b.value)for x in ks for b in x.key_blocks[1:]]
rows=[(None,0),('Idle_Loop',.12),('Walk_Loop',.35),('Jog_Fwd_Loop',.5),('Sprint_Loop',.20),('Jump_Loop',.43),('Roll',.4),('KGR_Slash_Diag_LR_V1',.41),('KGR_Bow_Fire_V1',.52),('KGR_Slash_Diag_LR_V1',.3125),('KGR_Slash_Diag_LR_V1',.375),('KGR_Bow_Fire_V1',.6875)]
res=[]
try:
 for n,f in rows:
  for a in ad:
   a.action=None
   for t in a.nla_tracks:t.mute=(t.name!=n)
  for b,_ in values:b.value=0.
  for p in arm.pose.bones:p.matrix_basis.identity()
  if n:
   t=arm.animation_data.nla_tracks[n].strips[0];fr=t.frame_start+f*(t.frame_end-t.frame_start)
   sc.frame_set(math.floor(fr),subframe=fr-math.floor(fr))
  else:sc.frame_set(1)
  sc.view_layers[0].update()
  res.append(dict(name=n or 'rest',ratio=f,sides=evalpose()))
 Path(out).write_text(json.dumps({'label':label,'result':res,'method':'Source hand skin focused inward from four anatomically fixed directions per hand. Only outward-facing interior wrist/palm bands in bind coordinates; first source-skin intersection must be the sampled face itself, and a glove or wrap ray hit in front means covered. Reported visible face counts are per side/direction, not additive, and a visible face can include intentional edge exposure.'},indent=2)+'\n')
finally:
 for a,x,m in saved:
  a.action=x
  for t,b in zip(a.nla_tracks,m):t.mute=b
 for b,v in values:b.value=v
 for p in arm.pose.bones:p.matrix_basis=p0[p.name]
 sc.frame_set(f0[0],subframe=f0[1])
 bpy.context.view_layer.update()
