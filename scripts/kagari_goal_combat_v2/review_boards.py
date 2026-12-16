"""Human review boards from matched Blender and actual Godot rasters only."""
from pathlib import Path
import argparse,sys,json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_goal_combat'))
from presentation import BG,TEXT,GOLD,label

def place(b,img,x,y,w,h,box=None):
    i=img.convert('RGB')
    if box:i=i.crop(box)
    f=min(w/i.width,h/i.height)
    i=i.resize((round(i.width*f),round(i.height*f)),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(b)
    d.rectangle((x,y,x+w-1,y+h-1),fill=i.getpixel((1,1)))
    b.paste(i,(x+(w-i.width)//2,y+(h-i.height)//2))

def look(a):
    goal=Image.open(a.goal);run=Image.open(a.sprint)
    rows=[('FRONT / STANDING','front',goal,(334,31,531,505),526),
          ('THREE-QUARTER / STANDING','threeq',goal,(534,31,737,506),526),
          ('HOOD & COLLAR / FRONT DETAIL','close',goal,(374,30,502,178),444),
          ('CLOAK / SPRINT SIDE','sprint',run,(880,26,1774,865),389)]
    b=Image.new('RGB',(1708,2320),BG);d=ImageDraw.Draw(b)
    x=[34,584,1134];lab=['GOAL / CONCEPT','PREVIOUS / FROZEN F','AFTER / GOAL COMBAT V2']
    label(d,32,20,'KAGARI  /  VISUAL GOAL · ROUND TWO',37,True)
    label(d,34,78,'Blender 5.0.1 Cycles · exact matched pose, scale and light for both model columns',18)
    for p,s in zip(x,lab):label(d,p,132,s,20,True,GOLD)
    y=170
    for t,n,r,rc,h in rows:
        place(b,r,x[0],y,532,h,rc)
        for k,folder in enumerate((a.before,a.after),1):
            img=Image.open(folder/(n+'.png'))
            crop=(0,148,img.width,img.height) if n=='close' else None
            place(b,img,x[k],y,532,h,crop)
        label(d,34,y+h+11,t,18,True)
        y+=h+59
    label(d,34,y,'Goal V1 concept above; user V1.2 running profile below. Reference poses are illustrative.',16)
    b.save(a.out,quality=92,optimize=True,subsampling=0)

def shoulders(a):
    labels=[('Left → right · strike',3),('Right → left · strike',9),('Rising · strike',15),('Bow · hold',44)]
    b=Image.new('RGB',(1500,1575),BG);d=ImageDraw.Draw(b)
    label(d,30,27,'KAGARI  /  SHOULDER CLEARANCE',34,True)
    label(d,30,75,'Matched opposite camera in real Godot 4.7.2. Cropped pixels, no retouch.',18)
    for x,t in [(30,'FROZEN F'),(761,'GOAL COMBAT V2')]:label(d,x,112,t,19,True,GOLD)
    for i,(tag,f) in enumerate(labels):
        y=148+i*348
        for j,b0 in enumerate((a.before,a.after)):
            im=Image.open(b0/('frame_%04d.png'%f))
            place(b,im,30+j*731,y,709,306,(836,367,1620,714))
        label(d,30,y+312,tag,17,True,GOLD)
    b.save(a.out,quality=91,optimize=True,subsampling=0)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='mode',required=True)
    for kind,keys in [('look',('goal','sprint','before','after','out')),
                      ('shoulders',('before','after','out'))]:
        a=sub.add_parser(kind)
        for k in keys:a.add_argument(k,type=Path)
    x=p.parse_args()
    (look if x.mode=='look' else shoulders)(x)
