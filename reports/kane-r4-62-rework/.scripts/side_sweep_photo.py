from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys
root=Path(sys.argv[1]);D=root/'delivery'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
old=root/'render/CrownSweepCanon/clean'
new=root/'render/SideSweepArcCanon/clean'
labels=['Goal gốc','CrownSweep • bản trước','SideSweepArc • nắn khối tóc']
p=('goal/Kane-R3-Head-Side.png',old/'Face-Side.png',new/'Face-Side.png')
im=Image.new('RGB',(1536,842),'#182129');d=ImageDraw.Draw(im)
for i,(l,p) in enumerate(zip(labels,p)):
 a=Image.open(root/p).convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
 d.text((i*512+13,10),l,font=font,fill='white');im.paste(a,(i*512,45))
 a=ImageOps.contain(a.crop((115,40,451,220)),(496,273),Image.Resampling.LANCZOS)
 im.paste(a,(i*512+(512-a.width)//2,563))
im.save(D/'Kane-SideSweepArc-So-Goal.jpg',quality=95)
p=('Face-Front','Portrait');im=Image.new('RGB',(1350,977),'#182129');d=ImageDraw.Draw(im)
for n,k in enumerate(p):
 for j,q in enumerate([root/'goal'/('Kane-R3-'+('Head-Front' if n==0 else 'Portrait')+'.png'),old/(k+'.png'),new/(k+'.png')]):
  a=ImageOps.contain(Image.open(q).convert('RGB'),(450,450),Image.Resampling.LANCZOS)
  H=n*489;im.paste(a,(j*450+(450-a.width)//2,H+31));d.text((j*450+12,H+4),labels[j],font=font,fill='white')
im.save(D/'Kane-SideSweepArc-FrontPortrait.jpg',quality=95)
