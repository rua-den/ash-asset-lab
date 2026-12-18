"""Direction-weighted artist nudge of native brow filaments under the real Goal image."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy,sys,numpy as np,hashlib,json
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);lab=args[1];strength=float(args[2]);sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
sc=bpy.context.scene
assert sc.get('Rework milestone')=='GoalSideWave'
overlays=[bpy.data.objects['RW Goal | Face '+n].data.background_images[0] for n in ('Front','Side')]
assert all(im.image.packed_file and abs(im.alpha-.38)<1e-6 for im in overlays)
ob=bpy.data.objects['19 • Brow strands'];face=bpy.data.objects['16 • Kane face']
V=base(ob);X,Y,Z=V.T;pixel=.322/512.;ox=.001;oz=1.6984
px=(X-ox)/pixel+256.;py=256.-(Z-oz)/pixel
# Isolated, manually read bands at four to five anchors per brow; anchors are not auto traced from the live scene.
knots=[
 (np.array([157,168,184,201,214,227,237.]),np.array([223,222,218,220,222,227,229.]),np.array([-2.5,-1.5,0,1,2,3.5,4]),np.array([-3.5,-3.,1.8,4.5,5.2,3.7,1.7]),np.array([1.18,1.10,1.36,1.36,1.26,1.19,1.12])),
 (np.array([272,282,294,312,328,343,354.]),np.array([226,225,222,220,221,225,230.]),np.array([-4.5,-4,-2.5,-1.2,.8,1.8,3.]),np.array([4,5.0,4.8,3.5,1.8,-1.8,-5.]),np.array([1.17,1.27,1.36,1.32,1.32,1.16,1.07])),
]
res=V.copy()
for i,k in enumerate(knots):
 m=(px<254) if i==0 else (px>257); ix=px[m];iy=py[m]
 x,xcenter,xc,yc,extra=k;mid=np.interp(ix,x,xcenter)
 d=(np.interp(ix,x,extra)-1)*np.clip(iy-mid,-10,10)+np.interp(ix,x,yc)
 res[m,0]+=np.interp(ix,x,xc)*pixel*strength
 res[m,2]-=d*pixel*strength
# A smooth, safely seated bundle follows the real skin, not the screen plane.
F=base(face);faces=[list(p.vertices) for p in face.data.polygons if face.data.materials[p.material_index].name=='R4 • Complexion']
tree=BVHTree.FromPolygons([Vector(v) for v in F],faces,all_triangles=False)
safety={'old_and_new_skin_rays':0,'maximum_skin_follow_mm':0.,'missing_front_skin_rays':0,'restricted_follow_mm':4.6}
def ys(x,z):
 h=tree.ray_cast(Vector((float(x),-.3,float(z))),Vector((0,1,0)),.5)[0]
 return h.y if h else None
for i,(a,b) in enumerate(zip(V,res)):
 y0=ys(a[0],a[2]);y1=ys(b[0],b[2])
 if y0 is None or y1 is None:
  res[i]=a;safety['missing_front_skin_rays']+=1;continue
 d=np.clip(y1-y0,-.0046,.0046);res[i,1]+=d
 safety['old_and_new_skin_rays']+=1;safety['maximum_skin_follow_mm']=max(safety['maximum_skin_follow_mm'],float(abs(d)*1000))
# All original stem vertices and vertex weights are kept. Nothing changes in iris/clay/light/camera.
apply(ob,res-V)
finish(root,lab,{'phase':'Brow only; native 206 filaments guided from registered frontal pencil line', 'source_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'strength':strength,'delta':modstats(res-V),'seat':safety},'Kane-R3-Head-Front.png')
