"""Build image comparison and encoded proof from actual Blender frames.

The reference column is supplied art, clearly labeled. Its pose/angle does
not exactly match the model. The paired R2/V1.1 comparison is matched.
Requires Pillow, ffmpeg and ffprobe; no external network or generation.
"""
import argparse
import json
from pathlib import Path
import subprocess

def board(root, refs):
    from PIL import Image, ImageDraw, ImageFont
    bg=(31,31,31)
    canvas=Image.new('RGB',(2100,1636),bg)
    draw=ImageDraw.Draw(canvas)
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def title(x,y,s,n,b=False):draw.text((x,y),s,fill='#efede9',font=ImageFont.truetype(bold if b else font,n))
    title(30,18,'KAGARI / LONG CLOAK V1.1',35,True)
    title(30,68,'B. Standing / rear 45°  •  C. Sprint / side   |   Blender 5.0.1',23)
    colw=660
    x=[30,720,1410]
    for i,s in enumerate(['OWNER REFERENCE B / C','LOCKED R2','CLOAK V1.1']):
        title(x[i],117,s,24,True)
    for k,(ref,crop,shot,modelcrop,label) in enumerate([
        ('Kagari cloak side and rear study-1.png',(620,0,1238,1236),'03_standing_rear_45.png',
         (557,25,1352,1063),'B / long cloak at rest'),
        ('Kagari Running Cloak Reference-2.png',(22,5,855,921),'05_running_side.png',
         (370,103,1518,1025),'C / sprint frame 7'),
    ]):
        y=154+715*k
        for i,(path,box) in enumerate([(refs/ref,crop),(root/'comparison'/shot,modelcrop),(root/'stills'/shot,modelcrop)]):
            with Image.open(path) as original:
                pic=original.convert('RGB').crop(box)
            h=645
            pic.thumbnail((colw,h),Image.Resampling.LANCZOS)
            draw.rectangle((x[i],y,x[i]+colw-1,y+h-1),fill=pic.getpixel((0,0)))
            canvas.paste(pic,(x[i]+(colw-pic.width)//2,y+(h-pic.height)//2))
        title(30,y+653,label,20)
    title(30,1592,'Reference crops are approximate viewpoints; both Blender columns use identical lens, scale, lighting and animation frame.',19)
    canvas.save(root/'stills'/'12_before_after_comparison.png',optimize=True)

def cmd(*args):
    subprocess.run(args,check=True)

def video(root):
    loop=root/'loop-frames'
    mix=root/'transition-frames'
    expect=json.loads((loop/'receipt.json').read_text())
    transition=json.loads((mix/'receipt.json').read_text())
    assert expect['phase_frames']%4==0, 'Full quarter-frame proof required'
    out=root/'video'
    out.mkdir(exist_ok=True)
    fmt=('-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-preset','fast','-crf','22','-movflags','+faststart')
    def clip(source,fname,filters=()):
        cmd('ffmpeg','-hide_banner','-loglevel','error','-n','-framerate','24',
            '-i',str(source/'frame_%04d.png'),*filters,*fmt,str(fname))
    names=['13_run_loop_realtime.mp4','14_run_loop_slowmotion.mp4','15_idle_run_stop_transition.mp4']
    for i,label in enumerate(['r1','r025']):
        single=root/(label+'_cycle.mp4')
        clip(loop,single,('-vf',"select='not(mod(n,4))',setpts=N/(24*TB)") if i==0 else ())
        cmd('ffmpeg','-hide_banner','-loglevel','error','-n','-stream_loop','9','-i',str(single),
            '-c','copy','-movflags','+faststart',str(out/names[i]))
    clip(mix,out/names[2])
    receipt={}
    for name,n in zip(names,[expect['phase_frames']//4*10,expect['phase_frames']*10,transition['phase_frames']]):
        f=out/name
        raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
            'stream=width,height,r_frame_rate,nb_frames,codec_name,duration','-of','json',str(f)])
        stream=json.loads(raw)['streams'][0]
        assert [stream['width'],stream['height'],stream['r_frame_rate'],int(stream['nb_frames'])]==[1920,1080,'24/1',n]
        cmd('ffmpeg','-hide_banner','-loglevel','error','-xerror','-i',str(f),'-f','null','-')
        receipt[name]={**stream,'bytes':f.stat().st_size,'decoded_all_frames':True}
    (root/'video-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=('board','video'))
    p.add_argument('--refs',type=Path,default=Path('docs/art/characters/kagari'))
    a=p.parse_args()
    if a.mode=='board':board(a.root,a.refs)
    else:video(a.root)

if __name__=='__main__':
    main()
