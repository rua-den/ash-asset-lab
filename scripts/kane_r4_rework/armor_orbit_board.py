"""Artifact board from exact model captures; original angles and look-around renders are not interchangeable."""
from pathlib import Path
import hashlib,json,sys,zipfile
from PIL import Image,ImageDraw,ImageFont,ImageOps
root=Path(sys.argv[1]);R=root/'render'/'armor-play';O=root/'render'/'armor-play-orbit';D=root/'delivery';P=root/'goal'
palette=(21,24,31);f=lambda x:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',x)
owner={'Face-Front':'Head-Front','Face-Side':'Head-Side','Portrait':'Portrait','Body-Front':'Body-Front','Body-Side':'Body-Side','Body-Back':'Body-Back'}
def row(paths,x,y,w,h,im,d):
 for i,(p,label) in enumerate(paths):
  a=ImageOps.contain(Image.open(p).convert('RGB'),(w,h),Image.Resampling.LANCZOS)
  n=x+i*(w+14);im.paste(a,(n+(w-a.width)//2,y+(h-a.height)//2));d.text((n,y+h+4),label,fill=(200,207,221),font=f(13))
def proof():
 for plate,ids in [('6-goal-mat',list(owner)[:3]),('6-goal-than',list(owner)[3:])]:
  ww,hh=330,392; I=Image.new('RGB',(4*(ww+14)+24,100+3*(hh+31)),palette);d=ImageDraw.Draw(I)
  d.text((18,10),'Kane ArmorPlay • Ảnh Goal chính thức',font=f(26),fill=(244,224,200))
  d.text((18,48),'Goal gốc  |  ảnh chồng thật 38% trong Blender  |  bỏ ảnh và vật liệu  |  model đã đổi giáp',font=f(16),fill=(193,202,222))
  for i,n in enumerate(ids):
   owner0=P/('Kane-R3-'+owner[n]+'.png')
   label=n+(' • 3/4 đăng ký gần đúng' if n=='Portrait' else '')
   row([(owner0,label),(R/'wire'/(n+'.png'),'Mesh thật + Goal 38%'),(R/'clay'/(n+'.png'),'Clay, tắt ảnh'),(R/'clean'/(n+'.png'),'Vật liệu của model')],18,83+i*(hh+31),ww,hh,I,d)
  I.save(D/f'Kane-ArmorPlay-{plate}.jpg',quality=89,optimize=True)
def orbit():
 I=Image.new('RGB',(1420,1202),palette);d=ImageDraw.Draw(I)
 d.text((19,12),'Kane ArmorPlay • 8 góc nhìn thân thật',font=f(28),fill=(244,224,200))
 d.text((19,55),'Framebuffer Blender 5.0.1, cùng một thế đứng và ánh sáng. Không phải 8 ảnh Goal chính thức.',font=f(17),fill=(193,202,222))
 for r,angles in enumerate(((0,45,90,135),(180,225,270,315))):
  row([(O/f'Kane-Body-{a:03d}.png',f'{a:03d}°') for a in angles],14,100+r*543,334,513,I,d)
 I.save(D/'Kane-ArmorPlay-8-Goc-Than.jpg',quality=90,optimize=True)
def archive():
 v={'exact_play_blend_sha':hashlib.sha256((D/'Kane-R4-GoalArmorPlay.blend').read_bytes()).hexdigest(),'scope':'six canonical owner views, each with clean actual Blender frame, wireproof (38% real registered owner overlay) and clay. Eight extra angles are same-mesh body orbit, not alternate owner goals; three-quarter face matching uses a practical perspective fit. Four extra frames are original action samples, not videos or Godot renders.', 'images':[]}
 files=sorted(R.glob('*/*.png'))+sorted(O.glob('*.png'))+sorted((root/'render'/'armor-play-excursions').glob('*.png'))
 assert len(files)==30,len(files)
 for p in files:
  with Image.open(p) as I:
   wh=list(I.size);I.verify()
  v['images'].append({'name':str(p.relative_to(root/'render')),'pixels':wh,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 t=(D/'Kane-ArmorPlay-30-Shots.json');t.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
 with zipfile.ZipFile(D/'Kane-ArmorPlay-30-Anh-Blender.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as Z:
  Z.write(t,t.name)
  for j,p in zip(v['images'],files):Z.write(p,j['name'].replace('/','_'))
 with zipfile.ZipFile(D/'Kane-ArmorPlay-30-Anh-Blender.zip') as Z:assert Z.testzip() is None and len(Z.namelist())==31
proof();orbit();archive()
