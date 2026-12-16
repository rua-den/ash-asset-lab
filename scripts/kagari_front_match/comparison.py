"""Mounted matched Blender front evidence; crop/resize only, no color grading."""
import argparse,json
from pathlib import Path
from PIL import Image, ImageDraw,ImageFont
from statistics import median

def open_rgb(p):
    with Image.open(p) as im:return im.convert('RGB')

def main():
    p=argparse.ArgumentParser()
    for k in ('goal','before','candidate','out'):p.add_argument(k,type=Path)
    a=p.parse_args()
    goal,before,after=(open_rgb(f)for f in (a.goal,a.before,a.candidate))
    assert before.size==after.size==(1920,1080)
    assert goal.size==(1536,1024)
    canvas=Image.new('RGB',(2016,1512),'#202020')
    draw=ImageDraw.Draw(canvas)
    FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans'
    def t(x,y,s,n,b=False):
        f=ImageFont.truetype(FONT+('-Bold' if b else '')+'.ttf',n)
        draw.text((x,y),s,font=f,fill='#ece8e4')
    def panel(im,box,x,y,h):
        im=im.crop(box)
        q=im.height
        im=im.resize((round(im.width*h/q),h),Image.Resampling.LANCZOS)
        if im.width>640:im.thumbnail((640,h),Image.Resampling.LANCZOS)
        bg=im.getpixel((0,im.height//2))
        draw.rectangle((x,y,x+640,y+h),fill=bg)
        canvas.paste(im,(x+(640-im.width)//2,y+(h-im.height)//2))
    t(32,22,'KAGARI / FRONT GARMENT',37,True)
    t(34,76,'Color, woven cloth, and existing trim  |  identical Blender camera, pose and neutral studio light',22)
    xx=(30,688,1346)
    for x,n in zip(xx,('GOAL V1  /  CONCEPT','V1.1  /  BEFORE','FRONT PASS  /  AFTER')):t(x,128,n,22,True)
    for i,im in enumerate((goal,before,after)):
        panel(im,(333,34,530,503) if i==0 else (770,70,1180,1046),xx[i],166,748)
        panel(im,(367,34,504,228) if i==0 else (829,85,1115,441),xx[i],930,512)
    t(30,1463,'Left is the supplied concept under its original lighting. Middle/right are directly matched Blender renders; no retouch.',19)
    canvas.save(a.out,optimize=True)
    boxes={'hood_crown':(942,105,981,118),'mantle_right_front':(1028,285,1053,304),
           'bodice_front':(966,387,985,416),'cape_negative_control':(1110,742,1121,761)}
    def rgb_stats(im,box):
        data=list(im.crop(box).getdata())
        return [int(median(ch)) for ch in zip(*data)]
    a.out.with_suffix('.json').write_text(json.dumps({k:{'box':b,'V1.1_median_sRGB':rgb_stats(before,b),
           'front_pass_median_sRGB':rgb_stats(after,b)}for k,b in boxes.items()},indent=2)+'\n')
    print('FRONT_COMPARISON_OK',a.out.name)

if __name__=='__main__':main()
