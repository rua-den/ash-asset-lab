"""Package genuine graphics captures and proof; no image retouching or ML."""
import argparse,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

FONT=Path('/usr/share/fonts/truetype/dejavu')
BG='#18191f'
TEXT='#ece4d8'
GOLD='#d7a16f'

def label(d,x,y,s,size,bold=False,ink=TEXT):
    d.text((x,y),s,fill=ink,font=ImageFont.truetype(str(FONT/f"DejaVuSans{'-Bold' if bold else ''}.ttf"),size))

def fit(canvas,picture,box,crop=None):
    x,y,w,h=box
    img=picture.convert('RGB')
    if crop:img=img.crop(crop)
    img.thumbnail((w,h),Image.Resampling.LANCZOS)
    ImageDraw.Draw(canvas).rectangle((x,y,x+w-1,y+h-1),fill=img.getpixel((1,1)))
    canvas.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2))

def looks(a):
    goal=Image.open(a.goal);study=Image.open(a.sprint_ref).crop((880,26,1774,865))
    old,new=a.before,a.after
    out=a.out
    W=1800
    h=[569,570,525,385]
    H=161+sum(h)+4*61+20
    b=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(b)
    label(d,36,27,"KAGARI  /  GOAL STUDY",42,True)
    label(d,37,84,"Reference art on the left; both model columns are matched Blender 5.0.1 Cycles renders.",20)
    y=160
    shots=[('Standing · front','front',goal,(330,31,528,503)),('Standing · three-quarter','threeq',goal,(529,32,731,503)),
           ('Hood & collar · front detail','close',goal,(367,34,514,194)),('Sprint · side','sprint',study,None)]
    x=[34,618,1202]
    for i,t in enumerate(['GOAL / CONCEPT','BEFORE / FROZEN V1.2','AFTER / NEW CANDIDATE']):
        label(d,x[i],124,t,21,True,GOLD)
    for i,(title,n,c,region) in enumerate(shots):
        height=h[i]
        fit(b,c,(x[0],y,559,height),region)
        for j,folder in [(1,old),(2,new)]:
            fit(b,Image.open(folder/(n+'.png')),(x[j],y,559,height))
        label(d,x[0],y+height+13,title,21)
        y+=height+61
    label(d,x[0],y-1,"Standing: original Goal V1. Sprint: owner V1.2 side study, illustrative pose not a physical overlay.",17)
    b.save(out/'KAGARI_GOAL_COMPARISON.jpg',quality=91,optimize=True)
    print("KGR_LOOK_BOARD",out/'KAGARI_GOAL_COMPARISON.jpg')

def finished(a):
    proof=json.loads((a.frames/'godot-motion.json').read_text())
    mani=json.loads(a.manifest.read_text())
    n=proof['actual_rendered_1080p_frames']
    assert not proof['pilot'] and len(proof['result'])==8 and n==sum(v['samples']+12 for v in proof['result'].values())
    f=a.out/'KAGARI_BASIC_MOTIONS_GODOT.mp4'
    subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-threads','4','-framerate','30','-i',
        str(a.frames/'frame_%04d.png'),'-frames:v',str(n),'-c:v','libx264','-threads','4',
        '-crf','18','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(f)],check=True)
    subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-threads','3','-i',str(f),'-f','null','-'],check=True)
    ff=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(f)]))
    stream,=ff['streams']
    assert (stream['codec_name'],stream['width'],stream['height'],stream['r_frame_rate'],int(stream['nb_frames']))==('h264',1920,1080,'30/1',n)
    assert f.stat().st_size<20*1024*1024
    (a.out/'movie-probe.json').write_text(json.dumps(ff,indent=2)+'\n')
    b=Image.new('RGB',(2048,1374),BG);d=ImageDraw.Draw(b)
    label(d,35,24,"KAGARI  /  8 GAME ANIMATIONS",37,True)
    label(d,36,78,"Exact GLB in Godot 4.7.2. Two moments per action shown below; motion in the companion video.",19)
    items=list(proof['result'].items())
    for i,(name,r) in enumerate(items):
        box_w=484
        x=28+(i%4)*499; y=125+(i//4)*606
        label(d,x,y,str(i+1).zfill(2)+"  "+mani['clips'][name]['label'],17,True)
        rr=r['review_frames']
        for j,e in enumerate(([rr[2],rr[3]] if i in (0,1,2,6,7) else [rr[2],rr[3]])):
            p=Image.open(a.frames/('frame_%04d.png'%e['encoded_frame']))
            fit(b,p,(x,y+32+j*282,box_w,259),(635,121,1760,1006))
            label(d,x,y+293+j*282,e['phase']+'   ·   %.2fs'%(e['frame']/30),15,ink=GOLD)
    b.save(a.out/'KAGARI_MOTION_CONTACT_SHEET.jpg',quality=91,optimize=True)
    print("KGR_MOTION_MEDIA",n,f.name,f.stat().st_size)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='mode',required=True)
    look=sub.add_parser('look')
    for k in ('goal','sprint_ref','before','after','out'):look.add_argument(k,type=Path)
    m=sub.add_parser('motion')
    for k in ('frames','manifest','out'):m.add_argument(k,type=Path)
    a=p.parse_args()
    (looks if a.mode=='look' else finished)(a)
