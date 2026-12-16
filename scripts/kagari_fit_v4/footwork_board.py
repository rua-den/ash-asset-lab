#!/usr/bin/env python3
"""Document actual Godot frame phase samples; no retouching or interpolation."""
from pathlib import Path
import argparse,json
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser();p.add_argument('godot',type=Path);p.add_argument('out',type=Path)
a=p.parse_args()
meta=json.loads((a.godot/'comparison.json').read_text())
assert meta['renderer']=='gl_compatibility' and meta["display"]!="headless"
board=Image.new('RGB',(1560,1095),'#23252d')
dr=ImageDraw.Draw(board)
def text(x,y,s,size=18,c='#e6ded0'):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
 dr.text((x,y),s,font=f,fill=c)
text(28,19,'KAGARI  /  FOOTWORK: FROZEN V2 K LEFT  ·  REBUILD D RIGHT',26)
text(28,61,'Exact same floor, pose clock, ortho camera and lighting in each pair  /  Godot graphical frames',16,c='#bda68e')
views=[
 ('KGR_Kick_Front_V1','PROFILE','FRONT KICK / PROFILE',[.17,.33,.53,.73,1.03]),
 ('KGR_Kick_Side_V1','THREE-QUARTER','SIDE KICK / THREE-QUARTER',[.17,.37,.63,.83,1.2]),
 ('KGR_Punch_Rear_V1','PROFILE','REAR PUNCH / PROFILE',[.1,.3,.37,.57,.83]),
]
def pic(rect,f):
 im=Image.open(f).convert('RGB')
 crops=((192,185,811,946),(1120,185,1739,946))
 x,y,w,h=rect
 dr.rectangle((x,y,x+w,y+h),fill='#171a22',outline='#52545b')
 for i,b in enumerate(crops):
  sub=im.crop(b)
  sub.thumbnail((w//2-3,h-5),Image.Resampling.LANCZOS)
  board.paste(sub,(x+w//2*i+(w//2-sub.width)//2,y+(h-sub.height)//2))
for idx,(key,lens,title,ts) in enumerate(views):
 subset=[r for r in meta['frames'] if r['n']==key and r['lens']==lens]
 assert subset,key
 base=idx*328+112
 text(28,base-17,title,19,c='#d3a97c')
 for j,t in enumerate(ts):
  r=min(subset,key=lambda x:abs(x['time']-t))
  fn=next(a.godot.glob('frame_%04d.*'%r['file_index']))
  offset=28+j*303
  pic((offset,base+15,290,240),fn)
  text(offset+7,base+262,'%0.2fs  %s'%(r['time'],r['phase']),15)
text(27,1065,'Rendered 4.7.2 preview. Not a Windows playtest or a game integration. Sole sample results are reported separately.',16,c='#aeb1b6')
board.save(a.out,quality=90,subsampling=1,optimize=True)
