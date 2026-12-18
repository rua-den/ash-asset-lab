"""Physically sculpt the lids, nasal tip, lips and mandibular transition at registered Goal scale."""
import bpy,sys,numpy as np
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);m=argv[1] if len(argv)>1 else 'GoalFace'; strength=float(argv[2]) if len(argv)>2 else 1.
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
sc=bpy.context.scene
if not sc.get('Rework milestone','').startswith('GoalHair'):raise ValueError("expected accepted hair checkpoint")
owner=[bpy.data.objects['RW Goal | Face '+v].data.background_images[0] for v in ['Front','Side']]
assert all(s.image.packed_file and abs(s.alpha-.38)<1e-4 for s in owner)
f=bpy.data.objects['16 • Kane face'];b=bpy.data.objects['19 • Brow strands'];h=bpy.data.objects['17 • Ash hair']
report={'stage':m,'source':sc.get('Rework milestone'),'field':'Local front/side contour landmarks in millimetres; face anatomy, not a new texture plane.','strength':strength,'meshes':{}}
def weights(ob,name):
 g=ob.vertex_groups.get(name);a=np.zeros(len(ob.data.vertices),'f4')
 if g:
  for i in ob.data.vertices:
   for j in i.groups:
    if j.group==g.index:a[i.index]=j.weight;break
 return a
def field(ob,is_brows=False):
 v=base(ob);x,y,z=v.T;d=np.zeros_like(v);X=x-.001;ax=abs(X);fr=sm(-.014,-.075,y)
 if not is_brows:
  # Bring the low anterior extremity down 2–3 px in the verified profile; no nose change in the eye socket.
  nose=g(X,0,.0095)*sm(-.108,-.126,y)*g(z,1.670,.010)
  d[:,2]-=.00155*nose;d[:,1]-=.00125*nose
  # Side contour between the nose and mouth needs a defined upper lip projection without inflating smile lines.
  mid=g(X,0,.0195)*sm(-.056,-.089,y)
  d[:,1]-=mid*(.00390*g(z,1.6480,.0043)+.00253*g(z,1.6393,.0037))
  d[:,2]+=.00085*g(X,0,.022)*g(z,1.65,.005)*sm(-.07,-.098,y)
  # Fuller mandibular body on the scar side, close around the tapered chin and below the cheekbone.
  d[:,0]+=.0071*g(X,.050,.022)*g(z,1.624,.023)*sm(-.001,-.049,y)
  d[:,0]-=.0018*g(X,-.057,.020)*g(z,1.653,.019)*sm(-.009,-.063,y)
  d[:,1]+=.0044*g(X,.043,.028)*g(z,1.614,.020)*sm(-.006,-.054,y)
  d[:,1]+=.0035*g(X,-.039,.027)*g(z,1.612,.017)*sm(-.011,-.060,y)
  # Preserve chin apex level in the front. Shorten only the long under-jaw bridge behind it.
  d[:,2]+=.0043*g(z,1.605,.0095)*g(y,-.064,.024)*g(ax,.031,.025)
  d[:,1]-=.0019*g(z,1.616,.013)*g(y,-.094,.009)*g(X,0,.020)
 # Precisely enlarge the almond aperture around each actual orbit with surrounding skin support.
 for suffix,x0,z0 in [('R',-.0318,1.7066),('L',.0357,1.7071)]:
  X0=x-x0;z0d=z-z0
  eye=g(X0,0,.0162)*g(z0d,0,.0129)*sm(-.035,-.078,y)
  keep=sm(.026,.010,abs(X0))
  if is_brows:
   # More balanced outer taper; the scarring spine of the character is unchanged.
   beta=g(X0,0,.0190)*g(z0d,.014,.010)*sm(-.035,-.075,y)
   d[:,2]-=.0011*beta;d[:,1]-=.00145*beta
  else:
   group=(weights(ob,'Edit | Lids.'+suffix)+.55*weights(ob,'Edit | Eye.'+suffix)).clip(0,1)
   d[:,2]+=eye*(np.clip(z0d,-.0085,.0085)*(.42+.17*(z0d<0))+.00014)*keep*(.58+.42*group)
   d[:,1]-=.0011*eye*keep*g(z0d,0,.0055)*(group*.65+.35)
   brow=g(z0d,.014,.009)*g(X0,0,.019)*sm(-.038,-.070,y)
   d[:,2]-=.0011*brow;d[:,1]-=.0016*brow
 return d*strength
for o,is_brows in [(f,False),(b,True)]:
 d=field(o,is_brows);apply(o,d);report['meshes'][o.name]=modstats(d)
# Keep source colour masks with reference coordinates where practical following geometry edit, not face attached planes.
v=base(f);x,y,z=v.T;img=np.column_stack((.5+(x-.001)/.322,.5+(z-1.6984)/.322));lateral=np.column_stack((.5+(y+.015)/.322,.5+(z-1.690)/.322))
image_uv(f,'RW | frontal glaze',img);image_uv(f,'RW | lateral glaze',lateral)
finish(root,m,report,'Kane-R3-Head-Front.png')
