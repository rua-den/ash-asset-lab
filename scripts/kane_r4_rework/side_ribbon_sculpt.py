"""More organic side crown/nape silhouette using contributor IDs from the actual registered owner profile."""
import bpy,sys,hashlib,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);name=A[1];amp=float(A[2]);sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='d749676f57ab928f7b8c8834d5f790cfd8fe4327e6a15680db9d404677e50179'
s=bpy.context.scene;cam=bpy.data.objects['RW Goal | Face Side'];assert cam.data.background_images[0].image.packed_file and abs(cam.data.background_images[0].alpha-.38)<.00001
o=bpy.data.objects['17 • Ash hair'];sca=bpy.data.objects['16 • Kane face']; V=base(o)
U=list(range(len(V)))
def f(x):
 while x!=U[x]:U[x]=U[U[x]];x=U[x]
 return x
for e in o.data.edges:a,b=e.vertices;U[f(a)]=f(b)
J={}
for i in range(len(V)):J.setdefault(f(i),[]).append(i)
T=[np.array(v) for v in sorted(J.values(),key=lambda a:a[0])]
assert len(T)==153 and len(T[0])==1154
# Direct traced contour from the genuine packed owner Side illustration, not inferred art.
A=json.loads((R/'work'/'side-ribbon-probe-FringeHybrid.json').read_text())
votes=np.asarray([[r['y'],r['goal'][1]] for r in A['native_rightmost_side_margin']])
p2m=.322/512.
def high(v):
 x,y,z=v.T;row=256-(z-1.690)/p2m
 ownerX=np.interp(row,votes[:,0],votes[:,1])
 delta=np.maximum(0.,y+.015-(ownerX-256)*p2m-.0017)
 w=sm(1.817,1.835,z)*sm(.046,.086,y)
 change=-np.minimum(delta*.64,.0146)*w
 h=-.0022*sm(1.826,1.846,z)*sm(.045,.085,y)
 return np.column_stack((np.zeros(len(x)),change,h))*amp
shape=V+high(V)
# The outline is not uniformly excessive: this refreshes the measured middle/dorsal gaps.
S={
 42:lambda y,z: (-.0038*g(z,1.835,.014)+.0034*g(z,1.786,.019)*sm(.054,.088,y)),
 46:lambda y,z: (.0062*g(z,1.792,.020)*sm(.045,.094,y)),
 49:lambda y,z: (.0043*g(z,1.781,.025)*sm(.050,.094,y)),
 23:lambda y,z: (.0050*g(z,1.723,.025)*sm(.060,.094,y)),
 19:lambda y,z: (.0046*g(z,1.711,.019)*sm(.061,.094,y)),
 31:lambda y,z: (-.00462*g(z,1.660,.009)*sm(.047,.080,y)),
 33:lambda y,z: (.0074*g(z,1.632,.010)*sm(.047,.063,y)*sm(1.656,1.641,z)),
}
noted={}
for j,S0 in S.items():
 ids=T[j];n=(len(ids)-2)//10;assert len(ids)==n*10+2
 i=ids[:-2].reshape(n,10);w=shape[i];c=w.mean(1);t=np.linspace(0,1,n)
 d=S0(c[:,1],c[:,2])*amp
 # Lift isolated blade-like mid tips; the real roots still intersect the native cap.
 d*=.20+.80*sm(0,.32,t) if j not in [42,46] else .60+.40*sm(0,.4,t)
 shrink=1-(.11 if j in (31,42) else .06)*np.sin(t*np.pi)*amp
 out=c[:,None]+(w-c[:,None])*np.column_stack((np.ones(n),shrink,np.ones(n)))[:,None,:]
 out[:,:,1]+=d[:,None];shape[i.ravel()]=out.reshape(-1,3)
 shape[ids[-2],1]+=d[0];shape[ids[-1],1]+=d[-1]
 noted[j]={'controlled_vertices':len(ids),'followed_profile_centerline_y_mm_max':float(np.max(abs(d))*1000)}
ids=T[0];x,y,z=V[ids].T;shape[ids,1]-=.0026*amp*sm(.070,.106,y)*g(z,1.668,.014)
B=base(sca);G=sca.vertex_groups['Edit | Skull'].index
skin={v.index for v in sca.data.vertices if any(a.group==G for a in v.groups)}
near=BVHTree.FromPolygons([Vector(q) for q in B],[list(p.vertices) for p in sca.data.polygons if all(i in skin for i in p.vertices)])
def protect(orig,out,mm):
 checked=0; clamped=0
 for i in np.where((orig[:,1]>.040)&(np.linalg.norm(orig-out,axis=1)>.0001))[0]:
  p=orig[i];q=out[i];a=near.ray_cast(Vector((p[0],.29,p[2])),Vector((0,-1,0)),.28)[0];b=near.ray_cast(Vector((q[0],.29,q[2])),Vector((0,-1,0)),.28)[0]
  if not (a and b and p[1]-a.y>.0021):continue
  checked+=1
  if q[1]<b.y+mm:q[1]=b.y+mm;clamped+=1
 return [checked,clamped]
check={o.name:protect(V,shape,.0027)};change=shape-V;follow=change-high(V)
K=KDTree(len(V))
for j,v in enumerate(V):K.insert(Vector(v),j)
K.balance()
deltas={o.name:modstats(change)};apply(o,change)
for nm in ('18 • Hair strands','20 • Loose hair'):
 x=bpy.data.objects[nm];v=base(x);q=v+high(v)
 for i in np.where((v[:,1]>.033)&(v[:,2]>1.615))[0]:
  hits=K.find_n(Vector(v[i]),6); inds=np.array([k[1] for k in hits]);d=np.asarray([k[2] for k in hits]);w=1/(d+.0018)**2;w/=w.sum()
  q[i]+=np.sum((w*(1-sm(.0023,.013,d)))[:,None]*follow[inds],axis=0)
 check[nm]=protect(v,q,.0027);deltas[nm]=modstats(q-v);apply(x,q-v)
finish(R,name,{'source':'FringeHybrid exact published', 'mode':'Native crown and nape ribbon profile correction guided by projected surface IDs, no change to frontal silver geometry, no repaint of source.', 'groups':noted,'support_clearance_checks':check,'deltas':deltas,'amount':amp},'Kane-R3-Head-Side.png')
