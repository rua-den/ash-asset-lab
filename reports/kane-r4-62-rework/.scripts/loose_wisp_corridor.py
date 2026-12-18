"""Re-comb only hair shapes identified by actual silhouette rays on the two original camera plates."""
from pathlib import Path
import sys,bpy,numpy as np,hashlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);label=A[1];amp=float(A[2]);scope=A[3] if len(A)>3 else 'temple-side';S=bpy.context.scene
assert scope in ('temple-side','crown','crown-refold','crown-flow','crown-sweep')
assert S.get('Rework milestone')=='GoalSelvedge'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='848636beca58bef7cf0e77ccee1e257a7b5800945febd16715eb79b895aa61ae';assert 0.5<amp<=1.22
sys.path.insert(0,str(R/'studio'));from common import *
J=json.loads((R/'work/probe-Selvedge.json').read_text())['cameras']
Q=json.loads((R/'work/hair-source-contour-Selvedge.json').read_text())
for c in ('Front','Side'):
 P=bpy.data.objects['RW Goal | Face '+c].data.background_images[0]
 assert P.image.packed_file and abs(P.alpha-.38)<.001
def coords(v,s):
 q=J['RW Goal | Face '+s]; a=v@np.asarray(q['basis'])+np.asarray(q['origin'])
 return 512*np.stack([a[:,0],1.-a[:,1]],axis=1)
units=.322/512.
rows={c:np.asarray(Q[c]['rows']) for c in Q}
for c in rows:rows[c][:,1:]=np.round(np.stack([np.convolve(np.pad(rows[c][:,j],2,mode='edge'),[1/9,2/9,3/9,2/9,1/9],mode='valid') for j in (1,2)],axis=1))
face=bpy.data.objects['16 • Kane face'];F=base(face);lim=face.vertex_groups['Edit | Skull'].index
V0={v.index for v in face.data.vertices if any(g.group==lim for g in v.groups)}
skin=BVHTree.FromPolygons([Vector(v) for v in F],[[i for i in p.vertices] for p in face.data.polygons if all(i in V0 for i in p.vertices)])
def sep(o,v):
 up=np.arange(len(v))
 def f(t):
  while up[t]!=t:up[t]=up[up[t]];t=up[t]
  return t
 for e in o.data.edges:a,b=e.vertices;up[f(a)]=f(b)
 groups={}
 for i in range(len(v)):groups.setdefault(f(i),[]).append(i)
 return [np.asarray(x) for x in sorted(groups.values(),key=lambda r:r[0])]
def nearest(v):
 x,n,i,d=skin.find_nearest(Vector(v));return d if x is None else float((Vector(v)-x).dot(n))
def protect(a,b):
 q=b.copy();mod=0
 for i in np.flatnonzero(np.linalg.norm(q-a,axis=1)>.00006):
  f=nearest(a[i]);s=nearest(q[i])
  if f is None or s is None or f<.0012 or s>=min(.0026,f*.78) or s>f:continue
  base=a[i];d=q[i]-base
  for j in range(1,12):
   t=1.-j/12.;v=base+d*t;g=nearest(v)
   if g is not None and g>=min(.0026,f*.78):
    q[i]=v;break
  else:q[i]=base
  mod+=1
 return q,mod
loose='20 • Loose hair';main='17 • Ash hair'
spec={loose:{'Front':[80,77,68,76,79,71,73,70,74],'Side':[25,28,38,43,37,26,32,29,31]},main:{'Front':[100,102],'Side':[143]}}
if scope=='crown':spec={loose:{'Front':[62,63,64,65]}}
if scope in ('crown-refold','crown-flow','crown-sweep'):spec={loose:{'Front':[62,64,65,67]}}
R0={}
for name,F0 in spec.items():
 o=bpy.data.objects[name];V=base(o);N=sep(o,V);D=V.copy()
 assert len(N)==(84 if name==loose else 153)
 if scope=='crown-sweep':
  # Use a well-conditioned affine about the original rooted cross section of each complete tube.
  # All triangle winding and local cross section orientation stay coherent under the same determinant-positive map.
  for k in F0['Front']:
   ix=N[k];g=ix[:-2].reshape((-1,5));start=V[g[0]].mean(0);flat=(.40 if k==62 else .44)
   dd=np.zeros((len(ix),3),'f4');dx=V[ix,0]-start[0]
   dd[:,0]=-flat*dx;dd[:,2]=-(.100 if k==62 else .087)*dx
   for mm in (1.,.89,.77,.65,.54,.41,.28):
    v=V[ix]+(amp*mm)*dd
    corrected,touches=protect(V[ix],v)
    if not touches:
     D[ix]=v;break
   else:raise AssertionError('Cannot move this rooted tube without avoiding the skull surface.')
 for cam,groups in (F0.items() if scope!='crown-sweep' else []):
  for k in groups:
   ix=N[k];stride=5 if name==loose else 10; n=(len(ix)-2)//stride
   assert n*stride+2==len(ix)
   g=ix[:-2].reshape(n,stride);pieces=V[g];row0=pieces.mean(1);cx=coords(pieces.reshape(-1,3),cam).reshape(n,stride,2)
   value=(cx[:,:,0].max(1) if cam=='Front' else cx[:,:,0].min(1));y=cx[:,:,1].mean(1)
   r=rows[cam];target=np.interp(y,r[:,0],r[:,2] if cam=='Front' else r[:,1]);q=np.linspace(0,1,n)
   if cam=='Front':
    d=-np.clip((value-target-3.)*units,0,(.023 if scope=='crown' else .020) if name==loose else .0076)*.87
    field=sm(8,30,y)*sm(166,120,y) if scope.startswith('crown') else sm(97,129,y)*sm(318,266,y);axis=0
    if scope in ('crown-refold','crown-flow','crown-sweep'):
     over=value-target-3.;d=-np.clip(over*units,0,.032)*1.02
     field=sm(7,24,y)*sm(183,151,y)
     fall=-.0055*sm(12,38,over)*sm(.28,.73,q)*field*amp
     fall=np.convolve(np.pad(fall,2,mode='edge'),np.array([1,2,4,2,1])/10,mode='valid')
     fall[:2]*=[0.,.40]
     D[g,2]+=fall[:,None];D[ix[-2],2]+=fall[0];D[ix[-1],2]+=fall[-1]
   else:
    d=np.clip((target-value-2.6)*units,0,.021 if name==loose else .0055)*.82;field=sm(82,126,y)*sm(273,220,y);axis=1
   d=d*field*sm(.10,.43,q)*amp
   d=np.convolve(np.pad(d,2,mode='edge'),np.array([1,2,4,2,1])/10,mode='valid')
   w=np.ones(n);w[:2]*=[0,.55];d*=w
   D[g,axis]+=d[:,None];D[ix[-2],axis]+=d[0];D[ix[-1],axis]+=d[-1]
 if scope=='crown-flow':
  # Tangent-aligned native cross sections follow the reframed curve. Keep each cross section's radius and angular order.
  def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-12)
  for k in sorted({n for values in F0.values() for n in values}):
   i0=N[k];g=i0[:-2].reshape((-1,5));src=V[g];before=src.mean(1);after=D[g].mean(1)
   a=unit(np.gradient(before,axis=0));b=unit(np.gradient(after,axis=0));cross=np.cross(a,b);dot=(a*b).sum(1)
   def reframe(delta,j):
    k0=cross[j];d=float(np.linalg.norm(k0))
    if d<1.e-10:return delta
    k0=k0/d
    angle=float(np.arctan2(d,dot[j])*(0.55 if j==1 else (0. if j==0 else 1.)))
    return delta*np.cos(angle)+np.sin(angle)*np.cross(k0,delta)+(1.-np.cos(angle))*np.einsum('...j,j->...',delta,k0)[...,None]*k0
   for ii in range(len(before)):
    D[g[ii]]=after[ii]+reframe(src[ii]-before[ii],ii)
   D[i0[-2]]=after[0]+reframe(V[i0[-2]]-before[0],0)
   D[i0[-1]]=after[-1]+reframe(V[i0[-1]]-before[-1],len(before)-1)
 fixed,repair=protect(V,D)
 dd=fixed-V;assert np.max(np.linalg.norm(dd,axis=1))<(.037 if scope in ('crown-refold','crown-flow','crown-sweep') else .022)
 apply(o,dd);R0[name]={'groups':F0,'geometry':modstats(dd),'scalp_preserve_corrections':repair}
finish(R,label,{'technique':'Existing physical strand centres only. Crown variant isolates verified top contour wizened paths. Temple variant also moves underlying 100/102 and brow 143 ribbons. Preserve real strand volumes, original weight map and fixed cameras.',
 'loose_and_hair_objects':R0,'canonical_plane_alpha':.38,'material_and_all_other_meshes_untouched':True,'scope_variant':scope,'amplitude':amp},'Kane-R3-Head-Front.png')
