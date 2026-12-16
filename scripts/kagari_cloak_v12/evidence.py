"""Make proof contacts, UV plot and checked full-HD video from real frames."""
import argparse,json,subprocess,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_cloak_v11'))
import proof as old

def overlay(root,ref,base,quick=False):
    from PIL import Image,ImageDraw,ImageFont
    still,run,details=root/'standing',root/'running',root/'details'
    cases=[
        ('01_Standing/01_Front_Back.png',(0,0,555,1376),base/'baseline-standing/000_front.png',still/'000_front.png',(654,40,1255,1053),'Standing front | 000°'),
        ('01_Standing/03_Profiles.png',(558,0,1122,1376),base/'baseline-standing/090_left.png',still/'090_left.png',(655,40,1280,1053),'Standing side | 090°'),
        ('01_Standing/04_Rear_Three_Quarter.png',(0,0,547,1376),base/'baseline-standing/135_rear_left.png',still/'135_rear_left.png',(649,40,1263,1053),'Standing rear three-quarter | 135°'),
        ('01_Standing/01_Front_Back.png',(556,0,1122,1376),base/'baseline-standing/180_back.png',still/'180_back.png',(649,40,1263,1053),'Standing rear | 180°'),
        ('02_Running/03_Profiles.png',(880,26,1774,865),base/'baseline-running/090_left.png',run/'090_left.png',(460,115,1460,980),'Sprint side | 090° fixed sampled pose'),
        ('02_Running/04_Rear_Three_Quarter.png',(0,0,856,941),base/'baseline-running/135_rear_left.png',run/'135_rear_left.png',(465,112,1465,986),'Sprint rear three-quarter | 135° same sampled pose'),
        ('03_Details/02_Mantle_Hem_Heel.png',(4,631,622,1253),base/'baseline-details/06_hem_thickness.png',details/'06_hem_thickness.png',(180,125,1692,1031),'Hem detail | actual folded fabric return')
    ]
    if quick:
        cases=[cases[i] for i in (1,3,4,6)]
    outer=30;cw=610;rh=535;gap=16
    img=Image.new('RGB',(outer*2+cw*3+gap*2,148+rh*len(cases)),(33,31,32))
    draw=ImageDraw.Draw(img)
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans'
    paper='#efebe8';alt='#c1b8b6'
    def label(x,y,t,px,color=paper):
        draw.text((x,y),t,font=ImageFont.truetype(font+'.ttf',px),fill=color)
    label(outer,12,'ASH REQUIEM / KAGARI CLOAK V1.2',38)
    label(outer,65,'Owner reference is illustrative; the Blender columns alone have matched cameras, light and exact live-body pose.',19,alt)
    for j,txt in enumerate(('OWNER REFERENCE V1.2','LOCKED FRONT-PASS BASELINE','CLOAK V1.2 CORRECTED')):
        label(outer+j*(cw+gap),103,txt,25)
    for j,(sample,rc,old_,new_,bc,title) in enumerate(cases):
        y=140+j*rh
        for i,(file,box) in enumerate([(ref/sample,rc),(old_,bc),(new_,bc)]):
            with Image.open(file)as a:
                q=a.convert('RGB').crop(box)
            q.thumbnail((cw,rh-47),Image.Resampling.LANCZOS)
            x=outer+i*(cw+gap)
            draw.rectangle((x,y,x+cw-1,y+rh-48),fill=q.getpixel((0,0)))
            img.paste(q,(x+(cw-q.width)//2,y+(rh-47-q.height)//2))
        label(outer,y+rh-39,title,21)
    img.save(root/('KAGARI_CLOAK_V1_2_PREVIEW.jpg' if quick else 'KAGARI_CLOAK_V1_2_COMPARISON.png'),
             **({'quality':91,'optimize':True} if quick else {'optimize':True}))
    if quick:return
    wire=json.loads((details/'17_uv_edges.json').read_text())
    image=Image.new('RGB',(1920,1080),'#29282d')
    draw=ImageDraw.Draw(image)
    label=lambda x,y,t:draw.text((x,y),t,font=ImageFont.truetype(font+'.ttf',27),fill=paper)
    label(40,23,'KAGARI CLOAK V1.2 / ACTUAL UV LAYOUT')
    label(1100,110,'Original train island and continuous folded hem')
    ox,oy,n=60,96,920
    draw.rectangle((ox,oy,ox+n,oy+n),fill='#151319',outline='#9b7b68',width=2)
    pairs=set()
    for a,b in wire:pairs.add(tuple(sorted((tuple(a),tuple(b)))))
    for a,b in pairs:
        draw.line((ox+n*a[0],oy+n*(1-a[1]),ox+n*b[0],oy+n*(1-b[1])),fill='#d2a281',width=1)
    label(1100,170,'Source UVs preserved; roll follows the hem boundary')
    image.save(details/'17_uv_layout.png')

def cmd(*a):subprocess.run(a,check=True)

def videos(root):
    old.video(root)
    out=root/'video'
    for i,label in [(0,'standing'),(1,'running')]:
        directory=root/(label+'-360')
        selected=sorted(directory.glob('*.png'))
        assert len(selected)==60,(label,len(selected))
        fname=out/(f'{i+11:02d}_{label}_360.mp4')
        cmd('ffmpeg','-hide_banner','-loglevel','error','-nostdin','-pattern_type','glob',
            '-framerate','24','-i',str(directory/'*.png'),'-c:v','libx264','-threads','4','-crf','21',
            '-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(fname))
        raw=subprocess.check_output(('ffprobe','-v','error','-select_streams','v:0','-show_entries',
            'stream=width,height,r_frame_rate,nb_frames','-of','json',str(fname)))
        stream=json.loads(raw)['streams'][0]
        assert [stream['width'],stream['height'],stream['r_frame_rate'],int(stream['nb_frames'])]==[1920,1080,'24/1',60]
        cmd('ffmpeg','-hide_banner','-loglevel','error','-xerror','-i',str(fname),'-f','null','-')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=('comparison','preview','video'))
    p.add_argument('candidate',type=Path)
    p.add_argument('--refs',type=Path)
    p.add_argument('--baseline',type=Path)
    a=p.parse_args()
    if a.mode=='video':videos(a.candidate)
    else:overlay(a.candidate,a.refs,a.baseline,a.mode=='preview')
