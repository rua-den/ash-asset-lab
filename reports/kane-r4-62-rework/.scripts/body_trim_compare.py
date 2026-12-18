"""Produce actual raw frame boards and local color readings from fixed canonical body angles."""
import sys,json
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import numpy as np
P=Path(sys.argv[1]);lane=sys.argv[2];ref=sys.argv[3];test=sys.argv[4:]
views=['Front','Side','Back'];N=len(test)+2
records={};board=Image.new('RGB',(36+335*N,1280),(23,28,36));d=ImageDraw.Draw(board)
F=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',k)
d.text((18,14),'Kane • Cùng máy đăng ký, cùng Blender, không chỉnh ảnh',font=F(26),fill=(241,224,208))
d.text((18,52),('Khăn thật so Goal gốc' if lane=='scarves' else 'Màu đường viền giáp so Goal gốc')+' · Ảnh thẩm mỹ và phép đo cục bộ, không phải % giống toàn thân.',font=F(16),fill=(196,207,222))
corners={'Front':(40,47,301,217),'Side':(48,43,287,210),'Back':(54,40,294,210)}
for i,v in enumerate(views):
 loc=f'Body-{v}';labels=['Goal tác giả',ref]+test
 files=[P/'goal'/f'Kane-R3-{loc}.png']+[P/'render'/k/'clean'/f'{loc}.png' for k in labels[1:]]
 art0=Image.open(files[1]);ims=[Image.open(f).convert('RGB').resize(art0.size,Image.Resampling.LANCZOS) for f in files]
 assert len(set(a.size for a in ims))==1
 w,h=ims[0].size;z,x=np.indices((h,w))
 mb=np.asarray(Image.open(P/'work'/f'armor0-armor-{v}-labels.png').convert('L').resize((w,h),Image.Resampling.NEAREST))
 ga=[]
 def mask(a,material):
  R,G,B=a.transpose(2,0,1)
  if material=='trim':return ((R-B)>22)&((R-G)>5)&(R>75)
  return ((R-G)>11)&((R-B)>9)&(G-B<13)&(R>36)&(R<168)
 slabs={'outer shoulders':(mb==3)&(z/h>.195)&(z/h<.311),
        'breastplate & arm edges':(mb>0)&(z/h>.276)&(z/h<.445)}
 if lane=='scarves':
  slabs={'upper wool band':(z/h>.123)&(z/h<.290)&(x/w>.27)&(x/w<.72)}
 arr=[np.asarray(im).astype('i2') for im in ims]
 for k,m in slabs.items():
  kind='trim' if lane!='scarves' else 'scarf';samples={}
  for label,a in zip(labels,arr):
   use=mask(a,kind)&m;hue=(a[:,:,1]-a[:,:,2])/np.maximum(a[:,:,0]-a[:,:,2],1)
   samples[label]={'pixels':int(use.sum()),'rgb50':np.round(np.median(a[use],axis=0),2).tolist(), 'rgb75':np.round(np.percentile(a[use],75,axis=0),2).tolist(),'hue_proxy_median':round(float(np.median(hue[use])),4)}
   g0=mask(arr[0],kind)
   samples[label]['area_iou']=round(float((use&g0).sum()/(use|(m&g0)).sum()),6)
   samples[label]['median_delta_Euclid']=round(float(np.linalg.norm(np.array(samples[label]['rgb50'])-samples[labels[0]]['rgb50'])),3)
  ga.append((k,samples))
 records[v]=dict(ga)
 py=89+392*i
 d.text((21,py),f'{loc} | ảnh Blender thật, camera Goal đã đặt trong .blend',font=F(19),fill=(241,185,111))
 x0,y0,x1,y1=corners[v]
 for j,(label,im) in enumerate(zip(labels,ims)):
  q=im.crop(tuple(map(round,[x0*w/341,y0*h/512,x1*w/341,y1*h/512])));q.thumbnail((325,286),Image.Resampling.LANCZOS)
  d.text((22+j*335,py+27),label,font=F(17),fill=(235,235,222));board.paste(q,(22+j*335,py+55))
  m=ga[0][1][label];p=m['median_delta_Euclid'] if lane!='scarves' else m['area_iou']
  d.text((22+j*335,py+55+q.height+11),('RGB median distance ' if lane!='scarves' else 'Khớp mặt nạ màu (proxy) ')+str(p),font=F(14),fill=(203,205,185))
board.save(P/'delivery'/f'Kane-{lane}-So-Goal.jpg',quality=92,subsampling=0)
(P/'work'/f'{lane}-art-measures.json').write_text(json.dumps({'scope':'No-shift identical camera raster by original side/front/back. RGB medians/color thresholds are not photometric equality or correct fitting at unmatched edges.', 'original_files':[str(q.relative_to(P)) for q in files], 'regions':records},indent=2))
