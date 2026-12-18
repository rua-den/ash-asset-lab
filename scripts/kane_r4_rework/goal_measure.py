"""Co-register canonical art with Blender geometry IDs for quantitative *local* comparisons."""
from pathlib import Path
import json,ctypes,sys,hashlib
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy.ndimage import binary_closing,binary_fill_holes,label,distance_transform_edt
D=Path(sys.argv[1]).resolve(); lab=sys.argv[2]
jsondata=json.loads((D/'work'/('probe-'+lab+'.json')).read_text())
z=np.load(D/'work'/('probe-'+lab+'.npz')); cams=jsondata['cameras']
mask=ctypes.CDLL(str(D/'work/raster.so')).mask
mask.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_int]+[ctypes.c_void_p]*5+[ctypes.c_int]
def raster(c,w=512,h=512,parts=None,whole=False,return_depth=False):
 depth=np.full((h,w),100,dtype=np.float32);rgb=np.zeros((h,w),dtype='u1')
 for n,o in jsondata['objects'].items():
  t=z[n+'#tri'];v=z[n]
  if n.startswith('01'):continue # helmet visibly off
  prefix=n[:2]
  if not whole and prefix not in ('16','17','18','19','20','04'):continue
  if parts is not None and prefix not in parts: continue
  ms=o['mats'];f=z[n+'#mat'];m=np.full(len(t),5,'i4')
  if prefix in ('17','18','20'):m[:]=1 if prefix=='17' else 6 if prefix=='18' else 7
  if prefix=='19':m[:]=8
  if prefix=='16':m[:]=2;m[f==1]=3;m[f==2]=4
  mc=np.asarray(o['matrix']);v=v@mc[:3,:3].T+mc[:3,3]
  q=v@np.array(c['basis'])+np.array(c['origin']);q[:,0]*=w;q[:,1]=(1-q[:,1])*h
  q=np.ascontiguousarray(q,'f4'); t=np.ascontiguousarray(t,'i4');mask(w,h,len(t),q.ctypes.data,t.ctypes.data,m.ctypes.data,depth.ctypes.data,rgb.ctypes.data,0)
 return (rgb,depth) if return_depth else rgb
def fg(a):
 # Both isolated face illustrations use an almost uniform matte plate. Flood connected bright-grey plate from image rim.
 v=a.astype('i2'); lum=(v[...,0]*.21+v[...,1]*.71+v[...,2]*.08)
 pale=(abs(v[...,0]-v[...,2])<22)&(abs(v[...,0]-v[...,1])<14)&(lum>148)
 L,num=label(pale);walls=set(np.r_[L[0],L[-1],L[:,0],L[:,-1]])-{0}
 pix=~np.isin(L,list(walls)); classes,num=label(pix);s=np.bincount(classes.ravel());s[0]=0
 return classes==np.argmax(s)
def trace_poly(canvas,poly):
 mask=Image.new('1',(512,512));ImageDraw.Draw(mask).polygon(poly,fill=1);return np.array(mask).astype(bool)
def goal_skin(a,f):
 v=a.astype(float);d=v[...,0]-v[...,2]; red=v[...,0]-v[...,1]
 return (d>26)&(red>13)&(v[...,0]>90)&f
def clamp_head(s):
 # Reject broad armor/scarf foreground below jaw and on borders; not a model likeness bound.
 s=s.copy();s[428:]=False;return s
def tips(H,xs):
 return [int(np.nonzero(H[:,x])[0].min()) if H[:,x].any() else None for x in xs]
def err(a,b,range_=(0,512),xrange=(0,512)):
 x0,x1=xrange;y0,y1=range_;a=a[y0:y1,x0:x1];b=b[y0:y1,x0:x1]
 def bound(a):return a & ~binary_closing(a,iterations=0) if False else a ^ binary_closing(a) if False else a & ((~np.roll(a,1,0))|(~np.roll(a,-1,0))|(~np.roll(a,1,1))|(~np.roll(a,-1,1)))
 ax=bound(a);bx=bound(b);da=distance_transform_edt(~ax);db=distance_transform_edt(~bx)
 return {'iou':round((a&b).sum()/max(1,(a|b).sum()),5),'border_symmetric_mean_px':round((db[ax].mean()+da[bx].mean())/2,3) if ax.any() and bx.any() else None,'extra':int((a&~b).sum()),'missing':int((b&~a).sum())}
cols=[(32,38,49),(140,196,255),(240,198,152),(255,184,75),(255,255,150),(111,63,75),(134,212,255),(176,231,255),(163,169,129)]
metrics={}
for side in ['Front','Side','Back']:
 name=(f'RW Goal | Face {side}') if side!='Back' else 'RW Goal detail | Back from Body-Back'
 p=(D/'goal'/('Kane-R3-Head-'+side+'.png')) if side!='Back' else D/'work/Owner-BodyBack-HeadCrop.png'
 goal=Image.open(p).convert('RGB').resize((512,512),Image.Resampling.LANCZOS);a=np.array(goal)
 mm=raster(cams[name]);mi=Image.fromarray(np.asarray(cols,'u1')[mm])
 outline=fg(a) if side!='Back' else None
 model_goal=np.isin(mm,[1,2,3,4,6,7,8])
 hs=np.isin(mm,[1,6,7]); oi=(np.isin(mm,[1,2,3,4,6,7,8]))
 if outline is not None:
  # The head silhouette comparison intentionally ends above neck/scarf (y<355); no eyeball or colour label heuristics inside it.
  out={'registered_foreground_y_below_355':err(oi,outline,(0,355)), 'row_caps':{str(int(y)):[[int(np.nonzero(k[y])[0].min()),int(np.nonzero(k[y])[0].max())] if k[y].any() else None for k in [outline,oi]] for y in [36,64,104,144,194,226,267,302,341]},'crown_tip_goal_model_px':list(zip([100,150,200,250,300,350,400,430],tips(outline,[100,150,200,250,300,350,400,430]),tips(oi,[100,150,200,250,300,350,400,430])))}
 else:out={'source':'Owner Body-Back crop only; no exact isolated head plane'}
 for group,ct in [('visible_hair_pixels',hs),('eyegap_pixels',mm==3),('face_pixels',mm==2)]:out[group]=int(ct.sum())
 metrics[side]=out
 show=Image.new('RGB',(1024,512));show.paste(goal,(0,0));show.paste(mi,(512,0))
 dr=ImageDraw.Draw(show)
 for x in range(32,512,32):
  for o in (0,512):dr.line((o+x,0,o+x,512),fill=(103,110,108),width=1);dr.text((o+x+2,5),str(x),fill=(255,236,159))
 for y in range(32,512,32):
  dr.line((0,y,1024,y),fill=(103,110,108),width=1)
  for o in (0,512):dr.text((o+2,y+3),str(y),fill=(255,236,159))
 show.save(D/'work'/f'{lab}-{side}-grid.jpg',quality=88)
 Image.fromarray(mm).save(D/'work'/f'{lab}-{side}-ids.png')
(D/'work'/f'metrics-{lab}.json').write_text(json.dumps(metrics,indent=2))
print(json.dumps(metrics))
