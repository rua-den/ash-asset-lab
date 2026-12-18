"""Close the upper nape seam, feed the forelock in profile, and retain editable asymmetric slivers."""
import sys,bpy,math,numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);lab=argv[1] if len(argv)>1 else 'GoalHairDetail';strength=float(argv[2]) if len(argv)>2 else 1.
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
s=bpy.context.scene
assert s.get('Rework milestone')=='GoalFace' and bpy.data.objects['RW Goal | Face Side'].data.background_images[0].image.packed_file
hair=bpy.data.objects['17 • Ash hair'];strand=bpy.data.objects['18 • Hair strands'];wisp=bpy.data.objects['20 • Loose hair']
def islands(o):
 p=list(range(len(o.data.vertices)))
 def f(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 for e in o.data.edges:
  a,b=e.vertices;p[f(a)]=f(b)
 k={}
 for j in range(len(p)):k.setdefault(f(j),[]).append(j)
 return [np.array(a) for a in sorted(k.values(),key=lambda x:x[0])]
def common_delta(v):
 x,y,z=v.T;d=np.zeros_like(v)
 # Side template y=101..184 has a solid draped leading wave; the physical R4 fringe stops 20–30 px too far back.
 front=sm(-.036,-.098,y)*g(z,1.751,.027)
 d[:,1]-=.0132*front
 d[:,2]+=.0022*front*sm(1.778,1.718,z)
 # Profile crown is already near (and beyond) the matte top; preserve a little asymmetry, not a hard flat clip.
 over=sm(1.833,1.855,z)*sm(-.044,.009,y)*g(x,.006,.052)
 d[:,2]-=.0058*over
 # Smooth the single overlong asymmetrical stray x on the front viewer-right.
 d[:,0]-=.0043*sm(.110,.134,x)*g(z,1.733,.025)
 return d*strength
v=base(hair);p=v+common_delta(v);ls=islands(hair);cap=ls[0];assert len(cap)==1154
# Fill the authored 10–13 px true background slit in Side at y=45..140 by bridging both physical sides.
vx,vy,vz=v[cap].T
lift=sm(.018,.079,vy)*g(vz,1.803,.024)*(.86+.14*g(vx,0,.056))
p[cap,1]+=.0136*lift*strength
seam_groups=[42,43,44,45,46,47,48,57]
for i in seam_groups:
 ids=ls[i]; x,y,z=v[ids].T; gate=sm(.064,.112,y)*g(z,1.806,.029)
 p[ids,1]-=(.0032+.0009*math.cos(i*.66))*gate*strength
 # Canted from inner rise to large tapered crown, not independent spikes.
 p[ids,0]+=.0011*np.sin(i*1.215)*gate*strength
# Seat the selected long falloff whiskers closer to the shell. Do not use redundant duplicate UV stripes on the ear.
p[v[:,1]>0,2]+=.0028*sm(.039,.098,v[v[:,1]>0,1])*g(v[v[:,1]>0,2],1.642,.017)*strength
extra=p-v-common_delta(v);T=KDTree(len(v))
for j,x in enumerate(v):T.insert(x,j)
T.balance()
def move(o):
 a=base(o);b=a+common_delta(a)
 for j,q in enumerate(a):
  n=T.find_n(q,6); t=1/(np.array([x[2] for x in n])+.0016)**2;t/=sum(t)
  b[j]+=np.sum(extra[[x[1] for x in n]]*t[:,None],axis=0)
 # Very long individual whiskers taper back towards the local attachment instead of a visible collar bridge.
 if o==wisp:
  for k,ids in enumerate(islands(o)):
   if len(ids)<12:continue
   ly=a[ids,1];lz=a[ids,2]
   if ly.mean()>.02:
    lmove=.0071*sm(.094,.132,ly)*g(lz,1.801,.035)
    b[ids,1]-=lmove*strength
 return b-a
changes={}
for o,d in [(hair,p-v),(strand,move(strand)),(wisp,move(wisp))]:
 apply(o,d);changes[o.name]=modstats(d)
finish(root,lab,{'phase':'Seal the crown with connected scalp cap; seat outside strands; fuller profile leading wave.', 'reformed_cap_vertices':int(len(cap)), 'reseated_upper_ring_groups':seam_groups,'meshes':changes},'Kane-R3-Head-Front.png')
