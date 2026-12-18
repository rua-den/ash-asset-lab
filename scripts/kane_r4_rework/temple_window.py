"""Uncover the genuine native helix with a new flow of three existing obstructing locks, not by moving the ear."""
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import bpy,sys,json,numpy as np
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1];amt=float(A[2])
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
s=bpy.context.scene;assert s.get('Rework milestone')=='GoalNapeLustreSoft'
M=bpy.data.objects['RW Goal | Face Side'].data.background_images[0];assert M.image.packed_file and np.isclose(M.alpha,.38)
doc=json.loads((R/'work'/'temple-window-EyeHood.json').read_text())
assert [z['group_if_primary'] for z in doc['hit_component_labels'][:3]]==[39,152,14]
o=bpy.data.objects['17 • Ash hair'];V=base(o);J=list(range(len(V)))
def f(i):
 while i!=J[i]:J[i]=J[J[i]];i=J[i]
 return i
for e in o.data.edges:a,b=e.vertices;J[f(a)]=f(b)
T={}
for i in range(len(V)):T.setdefault(f(i),[]).append(i)
L=[np.array(t) for t in sorted(T.values(),key=lambda q:q[0])]
assert len(L)==153
Q=V.copy();record={}
for k in (39,14,152):
 ix=L[k];nr=(len(ix)-2)//10;R0=ix[:-2].reshape(nr,10);a=V[R0]
 c=a.mean(1);x,y,z=c.T;t=np.linspace(0,1,nr);d=np.zeros_like(c);weight=np.sin(np.pi*t*.96)
 if k==39:
  curl=sm(1.750,1.702,z)*sm(.29,.75,t)
  d[:,2]+=.0175*curl
  d[:,1]-=.0043*curl
  d[:,0]-=.0019*curl
  cross=np.column_stack((np.ones(nr),1-.26*curl,1-.09*curl))
 elif k==14:
  curl=g(z,1.713,.022)*sm(.0,.43,t)
  d[:,1]+=.0103*curl
  d[:,2]+=.0042*curl*weight
  d[:,0]-=.0010*curl
  cross=np.column_stack((np.ones(nr),1-.12*curl,1-.05*curl))
 else:
  curl=g(z,1.688,.023)*sm(.02,.35,t)
  d[:,1]+=.0107*curl
  d[:,2]+=.0016*curl
  cross=np.column_stack((np.ones(nr),1-.15*curl,np.ones(nr)))
 w=1+(cross-1)*amt;d*=amt
 Q[R0]=c[:,None,:]+d[:,None,:]+(a-c[:,None,:])*w[:,None,:]
 Q[ix[-2]]=V[ix[-2]]+d[0];Q[ix[-1]]=V[ix[-1]]+d[-1]
 record[str(k)]={'vertices_in_native_lock':len(ix),'largest_centerline_move_mm':float(1000*np.linalg.norm(d,axis=1).max())}
# Preserve positively separated existing scalp silhouette at actual local x-facing surfaces; no artificial specular or ear eraser.
F=bpy.data.objects['16 • Kane face'];FV=base(F)
G=F.vertex_groups['Edit | Skull'].index
groups={v.index for v in F.data.vertices if any(q.group==G for q in v.groups)}
B=BVHTree.FromPolygons([Vector(v) for v in FV],[tuple(p.vertices) for p in F.data.polygons if all(q in groups for q in p.vertices)])
def guard(old,new):
 n=0
 for i in np.where(np.linalg.norm(old-new,axis=1)>.0001)[0]:
  a=old[i];b=new[i];h=B.ray_cast(Vector((.27,a[1],a[2])),Vector((-1,0,0)),.27)[0];g=B.ray_cast(Vector((.27,b[1],b[2])),Vector((-1,0,0)),.27)[0]
  if h is None or g is None or a[0]-h.x<.0022:continue
  required=min(a[0]-h.x,.00265)
  if b[0]<g.x+required:b[0]=g.x+required;n+=1
 return n
checks={o.name:guard(V,Q)};D=Q-V;apply(o,D);stats={o.name:modstats(D)}
K=KDTree(len(V))
for i,v in enumerate(V):K.insert(Vector(v),i)
K.balance()
for n in ('18 • Hair strands','20 • Loose hair'):
 H=bpy.data.objects[n];p=base(H);q=p.copy()
 for i in np.where((p[:,0]>.047)&(p[:,2]>1.619)&(p[:,2]<1.749)&(p[:,1]>-.046)&(p[:,1]<.077))[0]:
  hits=K.find_n(Vector(p[i]),6);r=np.array([h[2] for h in hits]);w=1./(r+.0016)**2;w/=w.sum()
  q[i]+=np.sum((w*(1-sm(.0016,.012,r)))[:,None]*D[[h[1] for h in hits]],axis=0)
 checks[n]=guard(p,q);d=q-p;apply(H,d);stats[n]=modstats(d)
finish(R,tag,{'scope':'Opened native positive-X pinna top against exact canonical side silhouette by recurling three existing blade-like primary ribbons. Actual ears, photo lights, weights, skin component positions and face untouched.','native_obstructions':record,'cage_guards':checks,'affected_vertex_receipt':stats,'amount':amt,'baseline_native_visible_ear_in_owner_window_px':doc['currently_visible_in_overlap']},'Kane-R3-Head-Side.png')
