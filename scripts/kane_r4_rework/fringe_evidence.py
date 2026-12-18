"""Matched owner proof for the selected hair model, with independently pixel-checked helmet-on."""
from pathlib import Path
import hashlib,json,sys,zipfile
from PIL import Image,ImageDraw,ImageFont,ImageOps
import numpy as np
root=Path(sys.argv[1]);tag=sys.argv[2];P=root/'render';W=root/'work';D=root/'delivery'
X=P/tag
A=P/'fringe-old-helmet'/'clean';B=P/'fringe-final-helmet'/'clean'
data={}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for q in ('Face-Front','Face-Side'):
 a=Image.open(A/(q+'.png')).convert('RGB');b=Image.open(B/(q+'.png')).convert('RGB')
 t,u=np.asarray(a,dtype='i2'),np.asarray(b,dtype='i2')
 assert a.size==b.size==(416,416)
 d=np.max(np.abs(t-u),axis=2)
 data[q]={'old_sha256':sha(A/(q+'.png')),'new_sha256':sha(B/(q+'.png')),'size':list(a.size),
          'rgb_pixels_changed':int(np.count_nonzero(d)),'max_rgb_channel_delta':int(d.max())}
 assert data[q]['rgb_pixels_changed']==0,f'Helmet-on appearance changed; inspect the real frames for {q}'
(W/'fringe-final-helmet-pixel-proof.json').write_text(json.dumps(data,indent=2)+'\n')
font=lambda x:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',x)
shade=(21,25,32);cream=(236,229,216);soft=(195,206,215);gold=(247,190,112)
board=Image.new('RGB',(1390,1540),shade);d=ImageDraw.Draw(board)
d.text((18,10),'Kane • Mái nắn thật theo ba góc Goal',font=font(26),fill=cream)
d.text((18,53),'Ảnh Goal gốc  |  ảnh chồng 38% và lưới thật  |  clay tắt ảnh  |  model màu sạch',font=font(16),fill=soft)
for i,(name,g,title) in enumerate([('Face-Front','Head-Front','Mặt chính'),('Face-Side','Head-Side','Góc nghiêng chính thức'),('Portrait','Portrait','Chân dung chéo, camera khớp gần đúng')]):
 y=92+i*479
 d.text((16,y),title,font=font(16),fill=gold)
 src=[root/'goal'/f'Kane-R3-{g}.png']+[X/m/(name+'.png') for m in ('wire','clay','clean')]
 for j,p in enumerate(src):
  q=ImageOps.contain(Image.open(p).convert('RGB'),(328,430),Image.Resampling.LANCZOS)
  board.paste(q,(17+340*j+(328-q.width)//2,y+29+(425-q.height)//2))
board.save(D/'Kane-Fringe-Goal-Overlay-Clay.jpg',quality=89,optimize=True)
H=Image.new('RGB',(1380,610),shade);dr=ImageDraw.Draw(H)
dr.text((18,11),'Kane • Kiểm đội mũ sau khi nắn tóc',font=font(26),fill=cream)
dr.text((18,48),'Trong hai góc Blender này, RGB trước/sau khớp từng pixel; không có tóc mới lộ ra ngoài mũ.',font=font(16),fill=soft)
for n,(folder,q,lab) in enumerate([(A,'Face-Front','Trước — mặt chính'),(B,'Face-Front','Sau — mặt chính'),(A,'Face-Side','Trước — góc nghiêng'),(B,'Face-Side','Sau — góc nghiêng')]):
 d=Image.open(folder/(q+'.png')).convert('RGB').resize((325,325),Image.Resampling.LANCZOS)
 x=18+n*339;H.paste(d,(x,90));dr.text((x,430),lab,font=font(14),fill=cream)
H=H.crop((0,0,1380,480))
H.save(D/'Kane-Fringe-Kiem-Mu.jpg',quality=90,optimize=True)
files=sorted(X.glob('*/*.png'))+sorted(A.glob('*.png'))+sorted(B.glob('*.png'))
assert len(files)==13,[(p.name,p.parent.name) for p in files]
caps=[]
for p in files:
 with Image.open(p) as q:size=q.size;q.verify()
 caps.append({'file':str(p.relative_to(P)),'pixels':list(size),'sha256':sha(p)})
meta={'assets':caps,'helmet_on_exact_rgb':data,'native_blend_sha256':sha(D/'Kane-R4-GoalFringeFinal.blend'),'selected_material_and_fixed_cameras':'Physically re-groomed Hybrid; the alternate pigment-only Tone was not used.', 'physics_note':'This verifies the two fixed helmet-on angles, not all possible camera/render conditions.'}
record=W/'fringe-final-visual-proof.json';record.write_text(json.dumps(meta,indent=2)+'\n')
with zipfile.ZipFile(D/'Kane-Fringe-13-Frame-Proof.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as Z:
 Z.write(record,record.name)
 for p in files:Z.write(p,str(p.relative_to(P)).replace('/','_'))
with zipfile.ZipFile(D/'Kane-Fringe-13-Frame-Proof.zip') as Z:assert Z.testzip() is None and len(Z.namelist())==14
print('13 photo receipts, 9 official-matched images plus four pixel-checked before/after helmet frames')
