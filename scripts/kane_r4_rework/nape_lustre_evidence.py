"""Fixed rear UV-albedo quality comparison from actual same-camera Blender images."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import hashlib,sys,json,numpy as np
R=Path(sys.argv[1]);W=R/'work';P=R/'render';D=R/'delivery';label='SideWave'
src='StableEyeOrbit';names=[src,'NapeLustreSoftOrbit','NapeLustreOrbit']
tags=['EyeHood giữ nguyên','Màu tóc dưới nhẹ','Màu tóc dưới vừa']
args=(416,416);back=W/'Owner-BodyBack-HeadCrop.png';G=np.array(Image.open(back).convert('RGB').resize(args,Image.Resampling.LANCZOS))
I=np.asarray(Image.open(W/f'rear-tail-raster-{label}-180.png').convert('RGB'));cap=(I==[70,85,101]).all(2)
X,Y=np.meshgrid(np.arange(416),np.arange(416))
likely=((G.mean(2)<98)&(G[...,0].astype('i2')-G[...,1].astype('i2')<23))
all_files={nm:{d:P/nm/f'h{d}-color.png' for d in (0,90,180,225)} for nm in names}
load=lambda f:np.array(Image.open(f).convert('RGB'))
imgs={k:load(f[180]) for k,f in all_files.items()}
sc={}
for name,(x0,x1,y0,y1) in {'lower_central':(120,299,257,295),'lower_deep':(143,275,269,310),'lower_with_rolloff':(117,307,220,300),'upper_neighbour':(143,261,212,260)}.items():
 m=cap&likely&(X>=x0)&(X<x1)&(Y>=y0)&(Y<y1)
 q0=np.median(G[m],axis=0);row={}
 for k,A in imgs.items():
  q=np.median(A[m],axis=0)
  row[k]={'RGB':q.tolist(),'median_rgb_distance_to_owner':round(float(np.linalg.norm(q-q0)),3),'luma_25_50_75':np.percentile(A[m].mean(1),[25,50,75]).round(2).tolist()}
 sc[name]={'roi_screen_xyxy':(x0,y0,x1,y1),'matching_canonical_cap_pixels':int(m.sum()),'owner_RGB':q0.tolist(),'candidate':row}
z={k:{} for k in names[1:]}
for deg in (0,90,180,225):
 a=load(all_files[src][deg]).astype('i2')
 for k in names[1:]:
  b=load(all_files[k][deg]).astype('i2');d=abs(a-b).max(2);y,x=np.where(d>0)
  z[k][str(deg)]={'max_channel_units':int(d.max()),'RGB_changed_pixels':int((d>0).sum()),'RGB_gt_4_px':int((d>4).sum()),'changed_bounds_px':[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if d.max() else None}
meta={'owner_note':'Measured original owner Body-Back head crop on the same 416px straight-rear frame. 225° images are only real model views, no guessed owner benchmarks. Actual new layer is matte albedo/UV, no light change. Measurements are local, not likeness score.','rgb_fixed_patch_measurements':sc,'other_angles_change':z,'real_render_hashes':{k:{d:hashlib.sha256(f.read_bytes()).hexdigest() for d,f in v.items()} for k,v in all_files.items()}}
(W/'nape-lustre-evidence.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
I=Image.new('RGB',(1325,1122),'#151922');draw=ImageDraw.Draw(I)
draw.text((17,11),'Kane • Sửa mảng tối ở dưới gáy',font=F(26),fill='#ecd9bd')
draw.text((17,52),'Màu riêng trên sợi tóc thật; giữ nguyên mesh, đèn, camera và hệ giáp. 225° chỉ là góc kiểm model.',font=F(16),fill='#bcbdcc')
order=[('Ảnh Goal gốc (crop Body-Back)',back)]+[(t,all_files[k][180]) for k,t in zip(names,tags)]
for j,(t,f) in enumerate(order):
 x=15+j*328;im=ImageOps.contain(Image.open(f).convert('RGB'),(315,315),Image.Resampling.LANCZOS);I.paste(im,(x,95))
 draw.text((x,416),t,font=F(13),fill='#d8dee4')
 order[0]=order[0]
draw.text((16,455),'Nhìn bên sau 225° • chỉ có model, không phải ảnh Goal mới',font=F(16),fill='#f0c08b')
for j,(tag,n) in enumerate(zip(tags,names)):
 x=16+j*436;im=Image.open(all_files[n][225]).convert('RGB')
 I.paste(im.resize((416,416),Image.Resampling.LANCZOS),(x,480))
 c=im.crop((80,232,220,304));I.paste(c.resize((300,154),Image.Resampling.LANCZOS),(x+55,903))
 draw.text((x,1066),tag,font=F(14),fill='#d8dee4')
I.crop((0,0,1325,1098)).save(D/'Kane-NapeLustre-So-Goal.jpg',quality=93,optimize=True)
print(json.dumps(sc,ensure_ascii=False))
print(json.dumps(z,ensure_ascii=False))
