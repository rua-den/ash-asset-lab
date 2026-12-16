"""Compose matched material detail and final Goal / Frozen F / V3 proof."""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_goal_combat_v2'))
from review_boards import place,label,BG,TEXT,GOLD

def main(a):
    f=Image.open(a.goal)
    r=Image.open(a.runstudy)
    data=[
        ('Standing / orthographic front',f,(334,31,531,505),'front',504),
        ('Three-quarter / standing',f,(534,31,737,506),'threeq',504),
        ('Graphite throat liner / front detail',f,(374,30,502,178),'close',416),
        ('Hanging middle-to-tail fold / Sprint',r,(880,26,1774,865),'sprint',380),
    ]
    b=Image.new('RGB',(1708,2214),BG);d=ImageDraw.Draw(b)
    label(d,30,24,'KAGARI  /  VISUAL GOAL · FINAL STUDY',37,True)
    label(d,32,78,'Exact matched Blender 5.0.1 Cycles pose, scale and light in the two model columns.',19)
    x=[34,584,1134]
    for w,t in zip(x,['GOAL / OWNER REFERENCE','BEFORE / FROZEN F','AFTER / GOAL COMBAT V3']):
        label(d,w,131,t,20,True,GOLD)
    y=169
    for label_text,ref,bbox,key,height in data:
        place(b,ref,x[0],y,532,height,bbox)
        for i,z in enumerate((a.frozen,a.after),1):
            view_dir=z/'views' if (z/'views').is_dir() else z/'view-look'
            im=Image.open(view_dir/(key+'.png'))
            crop=(0,148,im.width,im.height) if key=='close' else None
            place(b,im,x[i],y,532,height,crop)
        label(d,34,y+height+11,label_text,18,True)
        y+=height+53
    label(d,34,y-15,'Owner artwork is illustrative. Four mesh deltas from F→K and targeted material slots from K→V3.',16)
    b.save(a.after/'KAGARI_GOAL_FINAL_COMPARISON.jpg',quality=92,optimize=True,subsampling=0)

def details(a):
    b=Image.new('RGB',(1640,1858),BG);d=ImageDraw.Draw(b)
    label(d,35,25,'KAGARI  /  FINAL MATERIAL TIER',38,True)
    label(d,37,79,'Same mesh, pose, camera and lighting. No face, hair, wrap or brass edits.',19)
    for x,t in [(35,'BEFORE / VERIFIED K'),(827,'AFTER / GRAPHITE & AGED SEAMS')]:label(d,x,128,t,22,True,GOLD)
    files=[
        ('Graphite collar & stitched bodice panels',a.k/'views/torso.png',a.after/'views/torso.png'),
        ('Boot shaft, ankle and existing seam strips',a.after/'details-before/boots.png',a.after/'details-after/boots.png'),
        ('Leather harness & tailoring contrast',a.after/'details-before/harness.png',a.after/'details-after/harness.png')]
    for i,(title,before,after) in enumerate(files):
        y=169+i*548
        for x,p in [(35,before),(827,after)]:place(b,Image.open(p),x,y,776,500)
        label(d,36,y+512,title,19,True)
    b.save(a.after/'KAGARI_FINAL_MATERIAL_DETAILS.jpg',quality=92,optimize=True,subsampling=0)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ('goal','runstudy','frozen','k','after'):a.add_argument(k,type=Path)
    p=a.parse_args()
    main(p);details(p)
