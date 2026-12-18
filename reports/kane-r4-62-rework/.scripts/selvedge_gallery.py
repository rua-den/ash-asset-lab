"""Curate actual camera output of the unchanged published Selvedge asset."""
import hashlib, json, sys, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

W=Path(sys.argv[1]);D=W/'delivery';R=W/'render/SelvedgeIntegrated';O=W/'render/SelvedgeTurn'
P=W/'goal';C=(20,25,34);F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
S=[('Face-Front','Head-Front','Chính diện'),('Face-Side','Head-Side','Nghiêng'),('Portrait','Portrait','3/4 · phối cảnh đăng ký gần đúng'),
   ('Body-Front','Body-Front','Chính diện'),('Body-Side','Body-Side','Nghiêng'),('Body-Back','Body-Back','Sau')]
def put(im,img,x,y,w,h):
    u=ImageOps.contain(img.convert('RGB'),(w,h),Image.Resampling.LANCZOS)
    im.paste(u,(x+(w-u.width)//2,y+(h-u.height)//2))
def compare(group,title,out):
    im=Image.new('RGB',(910,1430),C);d=ImageDraw.Draw(im)
    d.text((16,14),title,font=F(28),fill=(245,232,214))
    d.text((16,50),'Ảnh Goal của chủ bản vẽ | Mesh Selvedge trong Blender 5.0.1',font=F(16),fill=(189,205,221))
    for i,(k,ref,name) in enumerate(group):
        y=86+i*446
        d.text((17,y),name,font=F(20),fill=(232,193,124))
        for j,p in enumerate([P/f'Kane-R3-{ref}.png',R/'clean'/f'{k}.png']):
            x=20+j*445
            put(im,Image.open(p),x,y+30,424,398)
            d.text((x+11,y+425),('Goal gốc','Mesh đã push · Selvedge')[j],font=F(13),fill=(208,219,231))
    im.save(D/out,quality=93,optimize=True,subsampling=0)
compare(S[:3],'Kane · Mặt và tóc ở 3 góc Goal','Kane-Selvedge-Goal-Mat.jpg')
compare(S[3:],'Kane · Dáng và giáp ở 3 góc Goal','Kane-Selvedge-Goal-Than.jpg')
im=Image.new('RGB',(1288,1112),C);d=ImageDraw.Draw(im)
d.text((15,13),'Kane · Xoay thật 8 góc quanh một mesh',font=F(28),fill=(244,234,213))
d.text((16,53),'Một thế đứng trong Blender 5.0.1. Không có 8 góc hình Goal gốc.',font=F(16),fill=(188,205,222))
for i,a in enumerate(range(0,360,45)):
    y=90+(i//4)*500;x=14+(i%4)*317
    put(im,Image.open(O/f'Kane-Body-{a:03d}.png'),x,y,304,459)
    d.text((x+12,y+464),f'{a:03d}°',font=F(15),fill=(225,234,239))
im.save(D/'Kane-Selvedge-8-Goc-Than.jpg',quality=93,optimize=True,subsampling=0)
imgs=[(f'Goal-registered-{x}.png',R/'clean'/f'{x}.png') for x,_,_ in S]
imgs.extend((f'Turn-{a:03d}.png',O/f'Kane-Body-{a:03d}.png') for a in range(0,360,45))
imgs.extend((f'{mode}-{side}.png',R/mode/f'Body-{side}.png') for mode in ('wire','clay') for side in ('Side','Back'))
sha=lambda P:hashlib.sha256(P.read_bytes()).hexdigest()
proof=dict(blender_version="5.0.1 a3db93c5b259",blend_sha256=sha(D/'Kane-R4-GoalSelvedge.blend'),stable_runtime_sha=sha(W/'work/selvedge-runtime-scratch/Kane-Rework.glb'),
           published_model_commit="73262ad869e55c6c8b927775e135922f73d1e038",
           scope="Actual editor-accurate Cycles framebuffer. Three original head and three original standing owner views. Eight extra body orbit viewpoints are not owner Goal plates. Camera overlay plane is physical 38% for 2 views and off for clay. No Windows/Godot framebuffer.",
           screenshots=[])
for n,p in imgs:
    with Image.open(p) as I: xy=I.size; I.verify()
    proof['screenshots'].append(dict(filename=n,pixel_dims=list(xy),sha256=sha(p)))
manifest=D/'Kane-Selvedge-18-Shots.json';manifest.write_text(json.dumps(proof,indent=2)+'\n')
bundle=D/'Kane-Selvedge-18-Anh-Blender.zip'
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as Z:
    Z.write(manifest,manifest.name)
    for n,p in imgs:Z.write(p,n)
with zipfile.ZipFile(bundle) as Z:assert len(Z.namelist())==19 and Z.testzip() is None
print(len(imgs),'exact latest raw PNGs:',bundle.name,bundle.stat().st_size,sha(bundle))
