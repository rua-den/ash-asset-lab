"""Workstation proof of all six canonical views at the exact current Lab mesh, not inherited screen composites."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import hashlib,json,sys,zipfile
R=Path(sys.argv[1]);tag=sys.argv[2];B=R/'render'/f'{tag}-SixGoal';O=R/'render'/f'{tag}-EightHead';D=R/'delivery'
font=lambda sz:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',sz)
F={'Face-Front':'Head-Front','Face-Side':'Head-Side','Portrait':'Portrait','Body-Front':'Body-Front','Body-Side':'Body-Side','Body-Back':'Body-Back'}
def arrange(types,fr,body):
 w,h=323,372;s=Image.new('RGB',(1374,1228),'#171b23');d=ImageDraw.Draw(s)
 d.text((17,12),f'Kane {tag} • '+('Goal thân' if body else 'Goal mặt'),font=font(26),fill='#f6e2c5')
 d.text((17,50),'Ảnh gốc | chồng 38% trong Blender | clay tắt ảnh/vật liệu | model sạch, cùng camera',font=font(16),fill='#b9c2d3')
 for i,k in enumerate(types):
  y=92+i*376
  d.text((17,y),k+(' • camera khớp gần đúng' if k=='Portrait' else ''),font=font(16),fill='#f3c78d')
  paths=[R/'goal'/f'Kane-R3-{F[k]}.png']+[B/t/(k+'.png') for t in ('wire','clay','clean')]
  for j,p in enumerate(paths):
   q=ImageOps.contain(Image.open(p).convert('RGB'),(w,h-34),Image.Resampling.LANCZOS)
   s.paste(q,(17+334*j+(w-q.width)//2,y+29+(h-34-q.height)//2))
 s.save(D/f'Kane-{tag}-6-Goal-{fr}.jpg',quality=89,optimize=True)
arrange(list(F)[:3],'Mat',False);arrange(list(F)[3:],'Than',True)
I=Image.new('RGB',(1370,807),'#151922');p=ImageDraw.Draw(I)
p.text((18,11),f'Kane {tag} • 8 góc đầu',font=font(26),fill='#f0dbc0')
p.text((18,51),'Tám góc quay model Blender thật, không phải tám ảnh Goal.',font=font(16),fill='#bcc6d6')
for j,d in enumerate(range(0,360,45)):
 q=Image.open(O/f'h{d}-color.png').convert('RGB').resize((330,330),Image.Resampling.LANCZOS)
 x=18+(j%4)*340;y=85+(j//4)*361;I.paste(q,(x,y));p.text((x,y+333),f'{d:03d}°',font=font(15),fill='#e3d2b9')
I.save(D/f'Kane-{tag}-8-Goc-Dau.jpg',quality=90,optimize=True)
frames=sorted(B.glob('*/*.png'))+sorted(O.glob('*.png'));assert len(frames)==26,len(frames)
M=R/'work'/f'{tag}-26-frames.json';data={'model':f'Kane-R4-Goal{tag}.blend','SHA256_native':hashlib.sha256((D/f'Kane-R4-Goal{tag}.blend').read_bytes()).hexdigest(),'engine':'Blender 5.0.1 actual Cycles; body standing display pose is not an added game action; portrait approximate perspective solve; eight ordinary model orbits are not owner illustrations; physical rendering differs from paper.','frames':[]}
for x in frames:
 with Image.open(x) as k: dims=k.size;k.verify()
 data['frames'].append({'file':str(x.relative_to(R/'render')),'size':dims,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()})
M.write_text(json.dumps(data,indent=2)+'\n')
Z=D/f'Kane-{tag}-26-Anh-Blender.zip'
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as s:
 s.write(M,M.name)
 for x,d in zip(frames,data['frames']):s.write(x,d['file'].replace('/','_'))
with zipfile.ZipFile(Z) as z:assert len(z.namelist())==27 and z.testzip() is None
print('Current model exact 26 actual Blender frames',tag,Z.stat().st_size)
