"""Reveal true existing ear structure; compare the two native hair shapes under fixed Goal cameras."""
from pathlib import Path
import sys,json,hashlib,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
R=Path(sys.argv[1]);W=R/'work';P=R/'render';D=R/'delivery'
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
O=Image.new('RGB',(1420,1455),'#151a24');d=ImageDraw.Draw(O)
d.text((16,11),'Kane • Vành tai thật dưới tóc',font=F(28),fill='#f4dbba')
d.text((16,54),'Giữ nguyên tai và mặt. Chỉ uốn ba lọn tóc thật đang đè vành tai ở góc nghiêng.',font=F(17),fill='#bcc8d9')
names=['NapeLustreSoft-SixGoal','EarWindowSoft','EarWindowFirm']
style=['Goal gốc','Bản F5 đang giao','Nâng nhẹ','Nâng mạnh']
meta={'factual': 'The only canonical isolated profile is from the owner-defined scar side. Ear mesh, references, lights and face were not edited.', 'actual_readings':{}, 'raw':{},'contact':{}}
for degree,key,lab in [('Side','Face-Side','Nghiêng chính thức'),('Front','Face-Front','Kiểm lại mặt chính'),('Portrait','Portrait','Chân dung chéo • camera khớp gần đúng')]:
 if degree=='Side':root_name='Head-Side'
 elif degree=='Front':root_name='Head-Front'
 else:root_name='Portrait'
 j=['Side','Front','Portrait'].index(degree)
 y=83+j*449
 paths=[R/'goal'/f'Kane-R3-{root_name}.png']+[P/z/'clean'/(key+'.png') for z in names]
 d.text((16,y),lab,font=F(17),fill='#eec08d')
 meta['raw'][degree]=[{'file':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]
 for i,(p,t) in enumerate(zip(paths,style)):
  im=Image.open(p).convert('RGB')
  if j==0: im=im.resize((512,512),Image.Resampling.LANCZOS).crop((63,70,480,401))
  pic=ImageOps.contain(im,(326,386),Image.Resampling.LANCZOS)
  x=16+i*350; O.paste(pic,(x+(326-pic.width)//2,y+33+(383-pic.height)//2))
  d.text((x,y+417),t,font=F(14),fill='#ece0d4')
for t in ('EyeHood','EarWindowSoft','EarWindowFirm'):
 q=json.loads((W/f'temple-window-{t}.json').read_text());meta['actual_readings'][t]=q
 if t=='EyeHood':continue
 C={}
 for setname in ('full','dense'):
  a,b=[json.loads((W/f'hair-clearance-pair-{t}-{s}-{setname}.json').read_text()) for s in ('old','new')]
  assert a['series'].keys()==b['series'].keys()
  n=0;hot=[]
  for f,d0 in b['series'].items():
   for k,ids in d0.items():
    j=set(map(tuple,ids))-set(map(tuple,a['series'][f].get(k,[])))
    if j:n+=len(j);hot.append({'frame':f,'pair':k,'new_polygon_pair_ids':len(j)})
  C[setname]={'motion_samples':a['tested_frames'],'new_polygon_pair_ids':n,'samples_with_new_contacts':hot, 'method':b['mesh_resolution']}
 meta['contact'][t]=C
O.save(D/'Kane-EarWindow-So-Goal.jpg',quality=93,optimize=True)
(W/'ear-window-actual-evidence.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print('Native newly visible ear',[(k,v['currently_visible_in_overlap'],v['overlap_pixels_native_ear_and_manual_owner']) for k,v in meta['actual_readings'].items()])
print('Observed original pose collisions',meta['contact'])
