#!/usr/bin/env python3
"""Compose actual render/owner-ref comparisons, without retouching or grading."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser()
p.add_argument("before",type=Path)
p.add_argument("candidate",type=Path)
p.add_argument("reference",type=Path)
p.add_argument("out",type=Path)
a=p.parse_args()
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
heavy='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INK='#20232a';GOLD='#d8ad84';PALE='#eee6dc'
def label(d,xy,words,size,color=PALE,bold=False):
    d.text(xy,words,font=ImageFont.truetype(heavy if bold else font,size),fill=color)
def tile(b,im,box):
    x,y,w,h=box
    m=im.copy().convert('RGB')
    m.thumbnail((w,h),Image.Resampling.LANCZOS)
    b.paste(m,(x+(w-m.width)//2,y+(h-m.height)//2))
def pic(path):return Image.open(path)
a.out.mkdir(exist_ok=True,parents=True)
face=Image.new('RGB',(1680,1220),INK)
d=ImageDraw.Draw(face)
label(d,(26,17),"KAGARI  /  FACE READ",40,bold=True)
label(d,(1005,32),"ASH ASSET LAB  /  BLENDER 5.0.1",22,GOLD)
d.line((28,83,1652,83),fill='#726456')
for j,(title,path) in enumerate((('FROZEN D',a.before),('STRAP + FACE B',a.candidate),('OWNER V1.2 GOAL',None))):
    x=28+j*545
    label(d,(x+7,101),title,26,GOLD if j==1 else PALE,bold=j==1)
    if path:
        top=pic(path/'face-front.png')
        low=pic(path/'face-threeq.png')
    else:
        ref=pic(a.reference)
        top=ref.crop((0,0,768,1024))
        low=ref.crop((768,0,1536,1024))
    for i,v in enumerate((top,low)):
        y=148+509*i
        d.rectangle((x,y,x+526,y+489),fill='#171920')
        tile(face,v,(x+5,y+3,516,483))
d.line((30,1161,1650,1161),fill='#685a50')
label(d,(30,1182),"D/B use identical pose, camera and light. Owner art is separate; hood, complexion identity and hairstyle are not redesigned.",18,color='#c0bdb8')
face.save(a.out/'01_Kagari_Face_Match.jpg',quality=91,subsampling=1,optimize=True)
