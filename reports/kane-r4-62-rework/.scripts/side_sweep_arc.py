"""Bend and seat deliberate curved locks from the owner's profile through 3D; never a view image shader."""
import bpy,sys,numpy as np,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1];amp=float(A[2]);assert .52<=amp<=1.24
sys.path.insert(0,str(R/'studio'));from common import *
src='c15887831cfb2c0ba60cfe73348c5553440e7e3090d57aa7a34d55651ebc9dd7'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==src
s=bpy.context.scene
assert s.get('Rework milestone')=='GoalCrownSweep'
for t in ('Front','Side'):
 ref=bpy.data.objects['RW Goal | Face '+t].data.background_images[0]
 assert ref.image.packed_file and np.isclose(ref.alpha,.38)
o=bpy.data.objects['17 • Ash hair'];V=base(o);D=V.copy()
N=np.arange(len(V),dtype='i4')
def root(j):
 while j!=N[j]:N[j]=N[N[j]];j=N[j]
 return j
for e in o.data.edges:
 a,b=e.vertices;N[root(a)]=root(b)
P={}
for i in range(len(V)):P.setdefault(root(i),[]).append(i)
G=[np.asarray(z,dtype='i4') for z in sorted(P.values(),key=lambda x:x[0])]
assert len(G)==153
assert o.data.shape_keys is None
def set_native(a):
 o.data.vertices.foreach_set('co',np.ascontiguousarray(a,'f4').ravel());o.data.update();o.data.calc_loop_triangles()
o.data.calc_loop_triangles();TT=np.asarray([tuple(t.vertices) for t in o.data.loop_triangles],dtype='i4')
F=bpy.data.objects['16 • Kane face'];B=base(F);g=F.vertex_groups['Edit | Skull'].index
gl={v.index for v in F.data.vertices if any(q.group==g for q in v.groups)}
skin_t=BVHTree.FromPolygons([Vector(p) for p in B],[tuple(q.vertices) for q in F.data.polygons if all(i in gl for i in q.vertices)])
def distance(p):
 P=Vector(p);hit,N,j,r=skin_t.find_nearest(P)
 return float((P-hit).dot(N)) if hit is not None else 1.
mm=.322/512. # vectors below in pixels of the physically registered profile
# Rise/back/side compression per row. Baseline through actual seen top-middle/back strokes.
# Left columns near the fringe have visibly more lateral sweep in original Goal, not taller crown.
# Five major curls plus four heavy rear tucks. Overlay front width binds lateral compression.
arc={
 97:(19.5,12.5,1.2,.022,.48),98:(21.5,14.2,2.0,.070,.52),
 100:(24.8,19.5,4.2,.095,.57),102:(24.1,22.1,4.6,.100,.58),
 104:(17.6,20.8,3.2,.075,.61),
 17:(10.0,6.0,1.4,.060,.51),18:(12.6,9.0,2.0,.070,.54),
 44:(7.0,2.1,.6,.044,.53),45:(10.5,3.2,1.0,.061,.53),
}
def unit(p):return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1.e-12)
def tri_n(a,t):
 return np.cross(a[t[:,1]]-a[t[:,0]],a[t[:,2]]-a[t[:,0]])
rec=[]
for k,(rise,back,compress,narrow,peak) in arc.items():
 ids=G[k];n=(len(ids)-2)//10;assert len(ids)==n*10+2
 ix=ids[:-2].reshape(n,10);a=V[ix].astype('f8');C=a.mean(1);RR=a-C[:,None,:]
 q=np.linspace(0,1,n);h=sm(.12,peak,q)*sm(.995,peak,q);h*=1.-.07*np.sin(2*np.pi*q)
 shift=mm*np.stack((-compress*h,back*h,rise*h),axis=1)
 tang=unit(np.gradient(C,axis=0))
 # Narrow the side-normal/lateral broad face of these dominant ribbons, not lengthwise volume.
 surf=np.tile((1.,0.,0.),(n,1));surf=unit(surf-(surf*tang).sum(1)[:,None]*tang)
 across=unit(np.cross(surf,tang))
 row_proj=(RR*across[:,None,:]).sum(2)
 RR-=((narrow*h)[:,None]*row_proj)[:,:,None]*across[:,None,:]
 target=C[:,None,:]+RR+shift[:,None,:];delta=target-a
 assert np.array_equal(delta[[0,-1]],np.zeros_like(delta[[0,-1]]))
 tr_index=np.flatnonzero(np.isin(TT[:,0],ids));tris=TT[tr_index];assert len(tris)>100
 old_norm=tri_n(V,tris);aa=np.linalg.norm(old_norm,axis=1);basis=np.array([distance(x) for x in a.reshape(-1,3)])
 mask=aa>2.e-8;proposal=V.copy()
 for st in [amp*x for x in (1.,.90,.80,.70,.60,.50,.40,.30,.22,.14)]:
  proposal[ix]=a+st*delta
  b=tri_n(proposal,tris);bb=np.linalg.norm(b,axis=1)
  ok=mask&(bb>2.e-8); cosine=(old_norm[ok]*b[ok]).sum(1)/(aa[ok]*bb[ok])
  now=np.array([distance(x) for x in proposal[ix].reshape(-1,3)])
  kept=np.all(now[basis>.0015]>=np.minimum(.0011,basis[basis>.0015]*.68))
  if not ((bb[mask]>2.e-8).all() and cosine.min()>.67 and kept):continue
  candidate=D.copy();candidate[ix]=proposal[ix];set_native(candidate)
  current=np.asarray([tuple(t.vertices) for t in o.data.loop_triangles],'i4')
  if np.array_equal(current,TT):break
 else:raise RuntimeError(('lock collapsed or reached skull',k,float(cosine.min()),kept))
 D[ix]=proposal[ix]
 rec.append(dict(old_lock=k,multiplier=st,root_tip_same=True,mid_side_raise_px=float(rise*h.max()*st),mid_side_back_px=float(back*h.max()*st),
  side_lateral_reduction_mm=float(compress*h.max()*st*mm*1000),native_strong_normal_cos_min=float(cosine.min()),moved_n=int((np.linalg.norm((proposal-V)[ids],axis=1)>.0001).sum())))
changes=D-V
assert np.linalg.norm(changes,axis=1).max()<.026
set_native(D)
after_t=np.asarray([tuple(t.vertices) for t in o.data.loop_triangles],'i4')
assert np.array_equal(TT,after_t),int(np.sum(np.any(TT!=after_t,axis=1)))
finish(R,tag,{'scope':'New physical curvature and broad cross-section narrowing in nine existing rooted ribbons. All roots and tips fixed, low curved profile based on owner Goal with front width constraint. No overlay used as mesh pigment; no camera, lighting, texture or other object edits.', 'exact_source_blend_sha256':src, 'original_triangles_unchanged':len(TT), 'original_Head_skin_unchanged':True,'scope_geometry': modstats(changes),'ribbons':rec},'Kane-R3-Head-Side.png')
print([(m['old_lock'],m['multiplier'],round(m['mid_side_raise_px'],1)) for m in rec])
