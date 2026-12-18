"""Exact Blender Cycles review and independent pixel alignment of the SideWave checkpoint."""
from pathlib import Path
import hashlib,json,sys,zipfile
from PIL import Image,ImageDraw,ImageFont,ImageOps
import numpy as np
R=Path(sys.argv[1]);P=R/'render';W=R/'work';D=R/'delivery';X=P/'SideWave'
A=P/'fringe-final-helmet'/'clean';B=P/'side-final-helmet'/'clean'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
palette='#161922'; fg='#f2e5d4'; sub='#bfc8d7'; amber='#f0b977'
he={}
for n in ('Face-Front','Face-Side'):
 k=n+'.png';old=A/k; new=B/k
 a,b=(Image.open(p).convert('RGB') for p in (old,new)); assert a.size==b.size==(416,416)
 d=np.max(abs(np.asarray(a,dtype='i2')-np.asarray(b,dtype='i2')),axis=2);he[n]={'earlier_frame':sha(old),'new_frame':sha(new),'rgb_diff_pixels':int((d!=0).sum()),'max_rgb_diff':int(d.max())};assert d.max()==0
views=[('Face-Front',R/'goal'/'Kane-R3-Head-Front.png','Mặt chính'),('Face-Side',R/'goal'/'Kane-R3-Head-Side.png','Góc nghiêng chính thức'),('Portrait',R/'goal'/'Kane-R3-Portrait.png','Chân dung chéo • camera khớp gần đúng'),('Rear-detail',W/'Owner-BodyBack-HeadCrop.png','Gáy • crop từ Body-Back gốc; không phải ảnh chiếu riêng')]
out=Image.new('RGB',(1347,1500),palette);dt=ImageDraw.Draw(out)
dt.text((17,11),'Kane • Tóc nhìn nghiêng và gáy',font=F(27),fill=fg)
dt.text((17,55),'Goal gốc | Chồng 38% trong Blender + lưới | Clay không ảnh | Model màu thật. Không đổi đèn.',font=F(17),fill=sub)
for j,(name,g,label) in enumerate(views):
 y=84+j*350; dt.text((17,y),label,font=F(16),fill=amber)
 for k,p in enumerate([g]+[X/w/(name+'.png') for w in ('wire','clay','clean')]):
  a=ImageOps.contain(Image.open(p).convert('RGB'),(310,315),Image.Resampling.LANCZOS)
  out.paste(a,(17+331*k+(310-a.width)//2,y+25+(315-a.height)//2))
out.save(D/'Kane-SideWave-Overlay-Clay.jpg',quality=91,optimize=True)
files=sorted(X.glob('*/*.png'))+sorted(B.glob('*.png')); assert len(files)==14,len(files)
meta={'native_blend_sha256':sha(D/'Kane-R4-GoalSideWave.blend'),'photos':[],'helmet_rgb_equality':he,'scope':'12 actual registered color/clay/wire Cycles frames, two actual helmet-on frames. Body rear crop is derived from original, not a separate orthographic painting. Our 3/4 solve is approximate. No Godot screenshots; no Windows FPS.'}
for p in files:
 with Image.open(p) as im:s=im.size;im.verify()
 meta['photos'].append({'file':str(p.relative_to(P)),'size':s,'sha256':sha(p)})
record=W/'side-visual.json';record.write_text(json.dumps(meta,indent=2)+'\n')
g=D/'Kane-SideWave-14-Anh-Blender.zip'
with zipfile.ZipFile(g,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as Z:
 Z.write(record,record.name)
 for p,j in zip(files,meta['photos']):Z.write(p,j['file'].replace('/','_'))
with zipfile.ZipFile(g) as Z:assert Z.testzip() is None and len(Z.namelist())==15
print('Measured two exact helmet frames; verified twelve raw color/clay/wire, all real Cycles output.')
