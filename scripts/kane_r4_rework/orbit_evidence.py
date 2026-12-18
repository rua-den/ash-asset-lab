"""Ordinal eye-orbit comparison from actual Cycles pictures and original owner reference."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import numpy as np,sys,json,hashlib
R=Path(sys.argv[1]);tag=sys.argv[2];B='BrowClean';W=R/'work';D=R/'delivery'
raw={};diag={}
for k in ('Front','Side'):
 specs=[]
 for stage in [B,tag]:
  p=W/f'{stage}-{k}-ids.png';v=np.asarray(Image.open(p));y,x=np.where(v==3)
  long=(y>=227)&(y<=235)
  measures={'iris_native_material_pixels':len(x),'min_y_pixel':int(y.min()),'median_y_pixel':float(np.median(y)),'within_profile_diag_midline_227_235_px':float(np.median(x[long]))}
  if k=='Front':
   for left in (True,False):
    w=(x<255)==left
    measures['x_aperture_median_screen_'+('left' if left else 'right')]=float(np.median(x[w]))
  if k=='Side':
   measures['main_iris_center_x'] = float(np.median(x))
   measures['manual_owner_side_mid_amber_region_center_x'] = 135 # On actual loaded goal, visit y228–235.
   measures['caution']='Native amber material division is only a proxy; painter uses no semantic material IDs.'
  specs.append(measures)
 diag[k]=specs
 pics=[R/'goal'/f'Kane-R3-Head-{k}.png']+[R/'render'/n/'clean'/f'Face-{k}.png' for n in [B,tag]]
 raw[k]=[{'file':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in pics]
(R/'work'/f'orbital-evidence-{tag}.json').write_text(json.dumps({'before':B,'candidate':tag,'actual_rows':diag,'images':raw},indent=2))
font=lambda v:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',v)
I=Image.new('RGB',(1272,1150),'#151922');dd=ImageDraw.Draw(I)
dd.text((16,8),'Kane • Hốc mắt và mí theo Goal',font=font(26),fill='#f1ddc1')
dd.text((16,48),'Goal gốc | Chỉ đã nắn lông mày | Nắn thêm hốc / mí. Đèn, camera và vật liệu Blender giữ nguyên.',font=font(17),fill='#adbdcf')
for row,k in enumerate(('Front','Side')):
 path=[R/a['file'] for a in raw[k]]
 g=(138,192,376,283) if k=='Front' else (89,180,236,273)
 for j,p in enumerate(path):
  im=Image.open(p).convert('RGB').resize((512,512),Image.Resampling.LANCZOS); x=18+j*421; y=90+row*520
  a=ImageOps.contain(im,(370,365),Image.Resampling.LANCZOS)
  I.paste(a,(x+(408-a.width)//2,y))
  b=im.crop(g)
  b=ImageOps.contain(b,(400,130),Image.Resampling.LANCZOS)
  I.paste(b,(x+(408-b.width)//2,y+370))
  dd.text((x,y+500),['Goal gốc',B,tag][j],font=font(14),fill='#ebd5ba')
I.save(D/f'Kane-{tag}-Mat-So-Goal.jpg',quality=92,optimize=True)
print(json.dumps(diag))
