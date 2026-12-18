"""Match registered Kane Goal using bounded native hair sculpt; no rig, index or topology changes.

Art anchors: Side Head-Side right/back drift (35–346 px), canonical front center-part crest,
left lower gaps and right temple crown, plus continuity with the true Body-Back crop.
"""
import bpy,sys,numpy as np,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);name=argv[1] if len(argv)>1 else 'GoalHair'; variant=float(argv[2]) if len(argv)>2 else 1.
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
sc=bpy.context.scene
if sc.get('Rework milestone')!='Final':raise ValueError('expected the exact pre-polish Final scene')
if hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()!='47a1eb22a8a18f08254ed309c28870103ee607fd529a98fdfa6561cd3833d91e':raise ValueError('expected exact reviewed R4 checkpoint')
for k in ('RW Goal | Face Front','RW Goal | Face Side','RW Goal detail | Back from Body-Back'):
 cam=bpy.data.objects[k];assert abs(.38-cam.data.background_images[0].alpha)<1e-5 and cam.data.background_images[0].image.packed_file
hair=bpy.data.objects['17 • Ash hair'];fibre=bpy.data.objects['18 • Hair strands'];loose=bpy.data.objects['20 • Loose hair'];face=bpy.data.objects['16 • Kane face']
def islands(o):
 par=list(range(len(o.data.vertices)))
 def find(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 for e in o.data.edges:
  a,b=e.vertices;par[find(a)]=find(b)
 by={}
 for j in range(len(par)):by.setdefault(find(j),[]).append(j)
 return [np.array(k) for k in sorted(by.values(),key=lambda v:v[0])]
# Pixel landmarks were taken at the calibrated 512 front/profile view, same camera scale.
side_y=np.array([0,31,47,72,102,132,162,194,225,267,300,326,350,382,404,445,512],dtype=float)
reach=np.array([0,26,42,47,49,46,45,49,50,51,51,45,34,17,12,0,0],dtype=float)
front_x=np.array([0,119,152,188,213,236,253,277,303,325,350,383,420,512],dtype=float)
front_raise=np.array([0,0,0,7,12,13,13,16,17,16,10,0,0,0],dtype=float)
m_per_px=.322/512
def cage(v):
 x,y,z=v.T;abs_x=np.abs(x-.001); d=np.zeros_like(v)
 side_row=256-(z-1.690)/m_per_px; fr_col=256+(x-.001)/m_per_px;fr_row=256-(z-1.6984)/m_per_px
 # Profile correction only toward the back, not the ears/nose, riser and depth-linked fibre maintain clearance.
 w=sm(-.008,.116,y)
 shift=np.interp(side_row,side_y,reach)*m_per_px
 d[:,1]-=variant*shift*w
 # Keep true wet rim tips light rather than beginning a uniform dent at the silhouette shoulder.
 d[:,1]+=.0024*g(x,-.044,.036)*g(z,1.75,.032)*sm(.02,.100,y)
 # The intersecting front and side goals do not agree exactly on a maximum crest z. Raise the core,
 # prefer a small volume along the part, and bring its tip toward crown depth instead of broadening all.
 cf=sm(1.765,1.83,z)*g(y,-.006,.061)*np.interp(fr_col,front_x,front_raise)*m_per_px
 d[:,2]+=variant*cf
 d[:,1]+=.42*cf*sm(-.007,-.084,y)
 d[:,2]-=variant*.0043*g(z,1.831,.022)*sm(.055,.122,y)
 d[:,0]+=variant*.0101*sm(.023,.090,x)*g(z,1.740,.039)*g(y,-.024,.073)
 d[:,0]+=variant*.0064*sm(-.060,-.098,x)*g(z,1.653,.027)*sm(.069,-.021,y)
 d[:,0]-=variant*.0038*sm(.071,.107,x)*g(z,1.653,.029)*sm(.065,-.030,y)
 # Forehead opening held by volume: slight twist on the overlong center twig and a lift around the orbit.
 centerfr=sm(-.048,-.097,y)*g(z,1.734,.027)
 d[:,0]+=centerfr*(.0045*g(x,-.025,.025)-.0028*g(x,.029,.016))
 d[:,2]+=variant*.0042*sm(-.062,-.117,y)*g(z,1.722,.018)*g(abs_x,.049,.017)
 return d
v=base(hair);full=v+cage(v);ids=islands(hair);sections=[]
for j,ii in enumerate(ids[1:],1):
 n=(len(ii)-2)//10
 if n<8 or n*10+2!=len(ii):continue
 rings=ii[:-2].reshape(n,10);orig=v[rings];old=full[rings];center=old.mean(1);off=old-center[:,None];p=orig.mean((0,1)); t=np.linspace(0,1,n)
 # Round outer sections near root / taper the ends for a single organic curl.
 shed=sm(.08,.80,t); rear=sm(-.018,.080,p[1]);temple=sm(-.017,-.072,p[1]);pose_weight=max(rear,.75*temple)
 tip=(.21+.13*math.sin(j*2.39996))*shed*pose_weight
 rad=center-np.column_stack((center[:,0]*0,center[:,1]*0+.006,np.full(n,1.717)))
 r2=np.linalg.norm(rad,axis=1);rad/=np.maximum(r2[:,None],.015)
 dr=(off*rad[:,None,:]).sum(2)[:,:,None]*rad[:,None,:]
 # Inward draft on the long surrounding mesh ribbons, soften their broad blade-like back highlights.
 shape=off*(1.-tip)[:,None,None]-dr*((.095+.075*rear)*sm(.12,.86,t))[:,None,None]
 spin=j*2.399963
 tide=np.sin(t*np.pi)*np.sin(t*np.pi*.58)
 c_wobble=np.column_stack((.0025*tide*math.cos(spin),.00195*tide*math.sin(spin),rear*.002*tide*np.sin(spin+t*2.)))
 c_wobble*=variant
 new=center[:,None,:]+shape+c_wobble[:,None,:];full[rings.reshape(-1)]=new.reshape(-1,3)
 full[ii[-2]]+=c_wobble[0];full[ii[-1]]+=c_wobble[-1]
 sections.append(j)
# In sheet seams, fibres should follow curls exactly, not float at the old rear perimeter.
extra=full-v-cage(v);tree=KDTree(len(v))
for j,q in enumerate(v):tree.insert(q,j)
tree.balance()
def follow(a):
 b=a+cage(a)
 for k,p in enumerate(a):
  near=tree.find_n(p,4);ww=1/(np.array([t[2] for t in near])+.0017)**2;ww/=ww.sum()
  b[k]+=np.sum(extra[[t[1] for t in near]]*ww[:,None],axis=0)
 return b
# Bound the back shell to the genuine head. Do not pull internal roots into visible air.
skin=base(face);skull_group=face.vertex_groups['Edit | Skull'].index
si={w.index for w in face.data.vertices if any(gg.group==skull_group for gg in w.groups)}
skin_face=[list(p.vertices) for p in face.data.polygons if p.vertices[0] in si]
B=BVHTree.FromPolygons([Vector(p) for p in skin],skin_face)
rear_checks={}
def back_clear(o,a,b,gap):
 checked=adjusted=0
 for i in np.where((a[:,1]>.047)&(a[:,2]>1.630)&(a[:,2]<1.821))[0]:
  o_hit=B.ray_cast(Vector((a[i,0],.24,a[i,2])),Vector((0,-1,0)),.22)[0]
  if not (o_hit and a[i,1]>o_hit.y+.002):continue
  hit=B.ray_cast(Vector((b[i,0],.24,b[i,2])),Vector((0,-1,0)),.22)[0]
  if hit:
   checked+=1
   if b[i,1]<hit.y+gap:
    b[i,1]=hit.y+gap;adjusted+=1
 rear_checks[o.name]=[checked,adjusted]
 return b
report={'stage':name,'source':'36a7802543bf7e0f228825855e8c2e20da3568e4','guide_type':'registered canonical positions, not AI-projected replacement','ring_groups':len(sections),'rear_native_clearance':rear_checks,'measurements':{},'strength':variant}
for o,a,b,gap in [(hair,v,full,.0025),(fibre,base(fibre),follow(base(fibre)),.0032),(loose,base(loose),follow(base(loose)),.0036)]:
 d=back_clear(o,a,b,gap)-a;apply(o,d);report['measurements'][o.name]=modstats(d)
finish(root,name,report,'Kane-R3-Head-Front.png')
