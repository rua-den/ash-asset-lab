"""Brow/eyes manual landmark QA with registered art and labelled, depth-tested native pixels."""
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt
import numpy as np
from pathlib import Path
import sys,json,hashlib
R=Path(sys.argv[1]);candidate=sys.argv[2];names=['SideWave',candidate]
def image(p):return Image.open(p).convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
# Compact artist-drawn occupancy guides, separated from eyelashes and the scar.
G={
 'Front': [[(165,220),(176,214),(194,216),(213,221),(235,229),(236,237),(218,232),(197,230),(180,227),(165,226)],[(273,230),(288,225),(305,220),(328,215),(345,214),(355,219),(352,225),(330,225),(310,231),(289,235),(275,237)]],
 'Side': [[(103,217),(115,208),(132,202),(144,203),(159,207),(176,206),(176,212),(158,218),(142,218),(129,224),(111,225),(105,223)]]
}
def guide(k):
 im=Image.new('1',(512,512));D=ImageDraw.Draw(im)
 for e in G[k]:D.polygon(e,fill=1)
 return np.asarray(im).astype(bool)
def local_stats(k,render):
 g=guide(k);id0=np.asarray(Image.open(R/'work'/f'{render}-{k}-ids.png'));b=id0==8; usable=g & ~np.isin(id0,[1,6,7])
 base=distance_transform_edt(~g);dt=distance_transform_edt(~b)
 return {'brow_native_mesh_pixels':int(b.sum()),'in_goal_band_pct':round((g&b).sum()/max(1,b.sum())*100,2),'dist_brow_to_goal_mean_px':round(base[b].mean(),3),'visible_goal_band_unfilled_dist_px':round(dt[usable].mean(),3),'eye_proxy_px_unchanged_requirement':int((id0==3).sum())}
m={k:{n:local_stats(k,n) for n in names} for k in G}
if len(sys.argv)>3 and sys.argv[3]=='measure-only': print(json.dumps(m));sys.exit(0)
metrics={k:{**v,'sha256_render':{n:hashlib.sha256((R/'render'/n/'clean'/f'Face-{k}.png').read_bytes()).hexdigest() for n in names}} for k,v in m.items()}
(R/'work'/f'brow-proof-{candidate}.json').write_text(json.dumps(metrics,indent=2))
out=Image.new('RGB',(1308,645),'#151a24');D=ImageDraw.Draw(out);font=lambda sz:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',sz)
D.text((20,12),'Kane • lông mày theo nét Goal',font=font(28),fill='#f3e2c7');D.text((20,50),'Goal gốc | Kane hiện tại | Nắn các sợi lông mày thật. Cùng camera và ánh sáng hai bản Blender.',font=font(16),fill='#b9c6d7')
for row,k in enumerate(['Front','Side']):
 crop=(140,181,377,275) if k=='Front' else (86,177,231,270)
 dY=100+row*265
 D.text((20,dY-17), 'Chính diện' if k=='Front' else 'Nghiêng',font=font(17),fill='#dec18f')
 imgs=[R/'goal'/f'Kane-R3-Head-{k}.png']+[R/'render'/n/'clean'/f'Face-{k}.png' for n in names]
 for col,p in enumerate(imgs):
  a=image(p).crop(crop);scale=1.78 if row==0 else 2.60
  x=20+col*432;out.paste(a.resize((int(a.width*scale),int(a.height*scale)),Image.Resampling.LANCZOS),(x,dY+12))
  D.text((x,dY+(188 if row==0 else 260)),['Ảnh Goal gốc',names[0],names[1]][col],font=font(14),fill='#d6d8e0')
out.save(R/'delivery'/f'Kane-{candidate}-Long-May.jpg',quality=93,optimize=True)
print(json.dumps(metrics))
