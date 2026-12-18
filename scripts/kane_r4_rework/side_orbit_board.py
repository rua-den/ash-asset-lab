"""Eight actual head orbit photos; label which Goal art exists rather than inventing angles."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys,hashlib,json,zipfile
R=Path(sys.argv[1]);P=R/'render'/'SideWaveOrbit';W=R/'work';D=R/'delivery'
views=list(range(0,360,45))
S=Image.new('RGB',(1384,809),'#151922');dr=ImageDraw.Draw(S)
F=lambda a:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',a)
dr.text((19,10),'Kane SideWave • Quay đầu 8 góc',font=F(24),fill='#f3e2cb')
dr.text((19,51),'Tám góc thật của cùng một mesh Blender. Goal gốc có mặt chính, nghiêng bên có sẹo và crop gáy.',font=F(16),fill='#bdc8d9')
ang={0:'chính diện',90:'nghiêng có sẹo',180:'gáy',270:'nghiêng mặt bạc'}
asset=[]
for j,q in enumerate(views):
 p=P/f'h{q}-color.png'; a=Image.open(p)
 assert a.size==(416,416); x=17+j%4*343;y=80+j//4*360
 S.paste(a.convert('RGB').resize((331,331),Image.Resampling.LANCZOS),(x,y))
 dr.text((x,y+332),f'{q:03d}° {ang.get(q,"")}',font=F(15),fill='#d9dded')
 with Image.open(p) as im:im.verify()
 asset.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[416,416]})
m=W/'sidewave-eight-views.json';m.write_text(json.dumps({'sourced_native':hashlib.sha256((D/'Kane-R4-GoalSideWave.blend').read_bytes()).hexdigest(),'frames':asset,'limits':'Actual Cycles from Blender 5.0.1; ordinary head orbit, not eight verified owner art registrations. No native desktop or Godot framebuffer.'},indent=2))
S.save(D/'Kane-SideWave-8-Goc-Dau.jpg',quality=91,optimize=True)
z=D/'Kane-SideWave-8-Frames.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as Z:
 Z.write(m,m.name)
 for r in asset:Z.write(P/r['file'],r['file'])
with zipfile.ZipFile(z) as Z:assert Z.testzip() is None and len(Z.namelist())==9
print('Exact eighth view archive',z.stat().st_size,hashlib.sha256(z.read_bytes()).hexdigest())
