"""Re-groom existing forelock ribbons in real skinned geometry against current packed owner front/profile."""
import bpy,sys,numpy as np,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);N=A[1];amp=float(A[2]) if len(A)>2 else .88;hybrid=len(A)>3 and A[3]=='hybrid'
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
assert bpy.context.scene.get('Rework milestone')=='GoalArmorPlay'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='92b83e451e4b8cc912018c4d3acc35ae39683dd84990d8087b1e8a58e2ef0aed'
O=bpy.data.objects['17 • Ash hair'];F=bpy.data.objects['16 • Kane face'];Q=base(O)
J={}
for n in ['Face Front','Face Side','Portrait']:
 cam=bpy.data.objects['RW Study | Owner portrait perspective fit' if n=='Portrait' else 'RW Goal | '+n];bg=cam.data.background_images[0]
 assert bg.image.packed_file and abs(bg.alpha-.38)<.00001
 J[n]={'image':bg.image.name,'alpha':float(bg.alpha),'camera':cam.name}
def groups(o):
 up=list(range(len(o.data.vertices)))
 def find(x):
  while up[x]!=x:up[x]=up[up[x]];x=up[x]
  return x
 for e in o.data.edges:a,b=e.vertices;up[find(a)]=find(b)
 X={}
 for j in range(len(up)):X.setdefault(find(j),[]).append(j)
 return [np.array(k) for k in sorted(X.values(),key=lambda q:q[0])]
G=groups(O);assert len(G)==153 and len(G[121])==132 and len(G[123])==102
dst=Q.copy();notes={}
# Curls were fitted in the same native Front/Side reference coordinates; the hard tuft in the older visual
# is partly a curved silver-highlight mismatch. Progressively rotate over the brow, not straight across skin.
for j in [121,123,126,143]:
 ids=G[j];n=(len(ids)-2)//10;assert len(ids)==n*10+2
 k=ids[:-2].reshape(n,10);b=Q[k];C=b.mean(1);lag=b-C[:,None];p=np.linspace(0,1,n);v=C.copy();w=sm(.12,.37,p)*g(p,.48,.255);tail=sm(.55,1,p)
 gain=np.full(n,amp,dtype=float)
 if hybrid:
  if j in (121,123):
   gain=np.interp(p,[0,.30,.45,.64,.80,1.0],[.81,.82,.83,1.03,1.145,1.17])
  else:
   gain=np.interp(p,[0,.35,.62,1.0],[.85,.90,.995,1.135 if j==126 else .93])
 if j==121:
  v[:,0]+=(.0142*w-.0033*tail)*gain
  v[:,2]-=(.0055*w-.0005*tail)*gain
  v[:,1]-=(.0034*w-.0002*tail)*gain
  pinch=1+.11*w-.17*tail
 elif j==123:
  v[:,0]+=(.0125*w+.0015*tail)*gain
  v[:,2]-=(.0071*w+.0011*tail)*gain
  v[:,1]-=.0030*w*gain
  pinch=1+.086*w-.16*tail
 elif j==126:
  v[:,0]-=(.0032*w+.0104*tail)*gain
  v[:,2]-=(.0014*w+.0072*tail)*gain
  v[:,1]+=(.0016*w+.0017*tail)*gain
  pinch=1-.12*w-.22*tail
 else:
  v[:,0]+=(.0022*w+.0049*tail)*gain
  v[:,2]+=.0026*tail*gain
  v[:,1]+=.0010*tail*gain
  pinch=1-.06*w-.25*tail
 # Treat the first edge as the anchored root and preserve separate cross sections without reshaping existing topology.
 squeeze=1+(pinch-1.)*gain
 f=np.column_stack((squeeze,np.minimum(1.,squeeze-.04*w),squeeze))
 f[0,:]=1
 p1=v[:,None]+lag*f[:,None,:];dst[k.ravel()]=p1.reshape(-1,3)
 dst[ids[-2]]+=v[0]-C[0];dst[ids[-1]]+=v[-1]-C[-1]
 notes[str(j)]={'role':'existing silver crest' if j in (121,123) else 'existing near-brow black strand','native_vertex_count':len(ids),'ring_depth_before_after':[[float(x) for x in q] for q in (C[-1],v[-1])]}
skin=base(F);S=[list(p.vertices) for p in F.data.polygons if all(any(k.group==F.vertex_groups['Edit | Skull'].index for k in F.data.vertices[j].groups) for j in p.vertices)]
T=BVHTree.FromPolygons([Vector(v) for v in skin],S)
def protect_front(a,b):
 hits=0;repaired=0
 for i in np.flatnonzero(np.linalg.norm(a-b,axis=1)>0.00009):
  if a[i,1]>-.025 or b[i,2]>1.813:continue
  orig=T.ray_cast(Vector((a[i,0],-.27,a[i,2])),Vector((0,1,0)),.22)[0]
  out=T.ray_cast(Vector((b[i,0],-.27,b[i,2])),Vector((0,1,0)),.22)[0]
  if orig is not None and out is not None and orig.y-a[i,1]>.0015:
   hits+=1
   if out.y-b[i,1]<.0027:
    b[i,1]=out.y-.0027;repaired+=1
 return hits,repaired
nogap={O.name:protect_front(Q,dst)};d=dst-Q;vchange={O.name:modstats(d)};apply(O,d)
tree=KDTree(len(Q))
for i,v in enumerate(Q):tree.insert(Vector(v),i)
tree.balance()
for name in ('18 • Hair strands','20 • Loose hair'):
 o=bpy.data.objects[name];p=base(o);q=p.copy()
 for i in np.flatnonzero((p[:,1]<-.032)&(p[:,2]>1.665)&(p[:,2]<1.822)&(p[:,0]<.046)&(p[:,0]>-.094)):
  L=tree.find_n(Vector(p[i]),7);j=np.array([x[1] for x in L]);radius=np.array([x[2] for x in L]);weight=1/(radius+.0014)**2;weight/=weight.sum()
  q[i]+=np.sum(weight[:,None]*(1-sm(.0027,.011,radius))[:,None]*d[j],axis=0)
 nogap[name]=protect_front(p,q);vchange[name]=modstats(q-p);apply(o,q-p)
finish(R,N,{'purpose':'Front ash/silver stride and softened near-brow curling, lifted from actual owner patterns at fixed cameras; genuine old mesh vertices, not a layer painted on camera.','native_inputs':J,'matched_tubes':notes,'skin_clearance_probe_counts':nogap,'changes':vchange,'lighting_unchanged':True,'initial_group_count':len(G),'amount':amp,'variant_hybrid':hybrid},'Kane-R3-Head-Front.png')
