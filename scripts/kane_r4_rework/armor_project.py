"""Labelled frame-space silhouettes from evaluated Blender vertices, plus the original 2D Goal matte."""
import ctypes,sys,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import label,binary_closing,binary_fill_holes
root=Path(sys.argv[1]);tag=sys.argv[2];W=root/'work';v=np.load(W/('armor-pose-'+tag+'.npz'));j=json.loads((W/('armor-pose-'+tag+'.json')).read_text())
fn=ctypes.CDLL(str(W/'raster.so')).mask;fn.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*5+[ctypes.c_int];fn.restype=None
def viewall(s):
 cam=j['cameras'][s];w,h=cam['size'];dep=np.full((h,w),100,'f4');rec=np.zeros((h,w),'u1')
 for name,g in j['geometry'].items():
  q=v[name]@np.array(cam['A'])+np.array(cam['base']);q[:,0]*=w;q[:,1]=(1.-q[:,1])*h;q=np.ascontiguousarray(q,'f4')
  t=np.ascontiguousarray(v[name+'#tri'],'i4');n=name[:2]
  cl=1 if n in ['02','03','05'] else 2 if n=='04' else 3 if n=='07' else 4 if n=='08' else 5 if n=='09' else 6 if n=='10' else 7 if n=='11' else 8 if n in ['16','17','18','19','20'] else 9 if n in ['06','12','13','14','15'] else 10
  idx=np.full(len(t),cl,'i4');fn(w,h,len(t),q.ctypes.data,t.ctypes.data,idx.ctypes.data,dep.ctypes.data,rec.ctypes.data,0)
 return rec
def matte(I):
 a=np.asarray(I).astype('i2');L0=a[...,0]*.21+a[...,1]*.71+a[...,2]*.08
 b=(abs(a[...,0]-a[...,2])<21)&(abs(a[...,0]-a[...,1])<15)&(L0>151)
 l,n=label(b);wall=set(np.r_[l[0],l[-1],l[:,0],l[:,-1]])-{0};q,_=label(~np.isin(l,list(wall)));Z=np.bincount(q.ravel());Z[0]=0;m=q==np.argmax(Z)
 # Tiny fixed crop removes floor shading, irrelevant to shoulder/forearm measurement.
 m[-18:]=False
 return m
metrics={}
for s in ['Front','Side','Back']:
 cam=j['cameras'][s];w,h=cam['size'];pic=Image.open(root/'goal'/cam['artwork']).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
 G=matte(pic);M=viewall(s);Q=M!=0
 S=Image.new('RGB',(2*w,h));S.paste(pic,(0,0))
 pal=np.array([(18,27,38),(91,169,185),(165,93,135),(255,196,90),(215,138,94),(158,161,245),(105,202,169),(215,224,237),(218,160,127),(90,111,170),(73,107,126)],'u1')
 S.paste(Image.fromarray(pal[M]),(w,0));d=ImageDraw.Draw(S)
 for x in range(20,w,20):
  for off in (0,w):d.line((off+x,0,off+x,h),fill=(104,108,103),width=1);d.text((off+x+2,0),str(x),fill=(235,225,163))
 for y in range(20,h,20):
  d.line((0,y,2*w,y),fill=(104,108,103),width=1)
  for off in (0,w):d.text((off+2,y+2),str(y),fill=(235,225,163))
 S.save(W/(tag+'-armor-'+s+'-grid.jpg'),quality=90)
 Image.fromarray(M).save(W/(tag+'-armor-'+s+'-labels.png'))
 def v0(a,k):
  ix=np.flatnonzero(a[k]);return [int(ix[0]),int(ix[-1])] if len(ix) else None
 rows={}
 for y in range(57,251):
  g=v0(G,y);m=v0(Q,y);m0=M[y]
  rows[str(y)]={'goal_outer':g,'mesh_outer':m,'labels':{str(i):v0((M==i),y) for i in (3,4,5,6,7) if i in m0}}
 metrics[s]={'rows':rows,'map':{'3':'actual spaulders','4':'actual upper arm armor','5':'actual elbow','6':'actual forearm','7':'actual gauntlets'}}
(W/('armor-metrics-'+tag+'.json')).write_text(json.dumps(metrics,indent=2))
print('Body fixed-view metrics',tag)
