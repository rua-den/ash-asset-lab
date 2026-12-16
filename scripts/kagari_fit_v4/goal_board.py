#!/usr/bin/env python3
"""Compact owner Goal board from real studio renders; no grading or retouching."""
from pathlib import Path
import argparse
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser()
for x in ("baseline_views","final_views","owner_v12","out"):p.add_argument(x,type=Path)
a=p.parse_args()
bg='#1f2228'
board=Image.new('RGB',(1536,982),bg);d=ImageDraw.Draw(board)
std='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def line(x,y,s,size=18,c='#e8e1d7',heavy=False):d.text((x,y),s,font=ImageFont.truetype(bold if heavy else std,size),fill=c)
line(29,16,"KAGARI  /  SHORT SHOULDER PATTERN",30,heavy=True)
line(1164,23,"ASH REQUIEM  ·  ASSET LAB",17,c='#d0ad86')
d.line((28,60,1508,60),fill='#726150')
def pic(path,bounds,crop=None):
    im=Image.open(path).convert('RGB')
    if crop:im=im.crop(tuple(round(x*k)for x,k in zip(crop,(im.width,im.height,im.width,im.height))))
    x,y,w,h=bounds;im.thumbnail((w,h),Image.Resampling.LANCZOS)
    board.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
for j,title in enumerate(('FROZEN V2 K','REBUILT SHOULDER D','OWNER  /  V1.2 GOAL')):
    x=29+j*504
    line(x+5,77,title,22,c='#ddb188' if j==1 else '#ded8cc',heavy=j==1)
    for lane in (0,1):d.rectangle((x,116+lane*399,x+476,494+lane*420),fill='#191b20')
for j,root in enumerate((a.baseline_views,a.final_views)):
    x=29+j*504
    pic(root/'torso.png',(x+7,122,462,363),(.06,.05,.94,.88))
    pic(root/'threeq.png',(x+7,521,462,378))
x=1037
pic(a.owner_v12/'03_Details/01_Face_Hood_Clasp.png',(x+7,122,462,363),(.0,.07,1,.94))
pic(a.owner_v12/'01_Standing/02_Front_Three_Quarter.png',(x+7,521,462,378))
d.line((28,928,1508,928),fill='#514941')
line(30,943,"Frozen and rebuilt: matched Blender 5.0.1 shot, light and color. Owner refs are separate artwork; face, neck hardware and palette not redesigned.",16,c='#b5b3b1')
board.save(a.out,quality=91,subsampling=1,optimize=True)
