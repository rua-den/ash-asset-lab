"""Fixed Goal crops: inspect true sculpted sweep and opacity/color separately from UV/ref rendering."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image,ImageFont,ImageDraw,ImageOps
R=Path(sys.argv[1]);tag=sys.argv[2];D=R/'delivery';W=R/'work'; P=R/'render';G=R/'goal'
mask=Image.open(W/(tag+'-Front-ids.png'));baseline_id=Image.open(W/'goalcanon-Front-ids.png')
def rgb(p):return np.asarray(Image.open(p).convert('RGB').resize((512,512),Image.Resampling.LANCZOS)).astype('i2')
target=rgb(G/'Kane-R3-Head-Front.png');before=rgb(P/'armor-play'/'clean'/'Face-Front.png');after=rgb(P/tag/'clean'/'Face-Front.png')
def band(a,mesh=None):
 v=a[...,2]-a[...,0]
 m=(abs(a[...,0]-a[...,1])<19)&(v>-.5)&(a.mean(2)>104)&(a.mean(2)<235)
 if mesh is not None:m&=np.isin(np.asarray(mesh),[1,6,7])
 else:m&=(np.abs(v)>2)
 Y,X=np.mgrid[:512,:512]
 m&=(X>102)&(X<237)&(Y>96)&(Y<207)
 out={}
 for y in (109,120,131,142,153,164,175,186,197):
  n=np.where(m[y-2:y+2])[1]
  out[str(y)]={'count':int(len(n)),'median_x':round(float(np.median(n)),2) if len(n)>5 else None}
 return out
rgb_table={k:band(a,m) for k,a,m in zip(('goal','before','after'),(target,before,after),(None,baseline_id,mask))}
diff={}
for k in ('120','131','142','153'):
 g,p,n=[rgb_table[i][k]['median_x'] for i in ('goal','before','after')]
 if g is not None and p is not None and n is not None:diff[k]=[round(abs(g-p),2),round(abs(g-n),2)]
B=json.loads((W/'metrics-goalcanon.json').read_text());C=json.loads((W/('metrics-'+tag+'.json')).read_text())
j={'artifact':tag,'front_silver_sweep_correlated_bright_pixels_at_fixed_camera_rows':rgb_table,'error_by_row_before_after_px':diff,
'head_matched_rasters':{s:{'before':B[s]['registered_foreground_y_below_355'],'after':C[s]['registered_foreground_y_below_355'],'eye_visible_before':B[s]['eyegap_pixels'],'eye_visible_after':C[s]['eyegap_pixels']} for s in ('Front','Side')},'limitations':'Threshold tracks a local brightness band, not a hair segmentation or whole-head likeness. All artistic approval remains open.'}
(W/f'fringe-study-{tag}.json').write_text(json.dumps(j,indent=2))
I=Image.new('RGB',(1440,1590),(20,25,33));d=ImageDraw.Draw(I)
f=lambda x:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',x)
d.text((18,16),'Kane • Nét mái và tóc bạc theo Goal',font=f(28),fill=(239,220,188))
d.text((18,56),'Giữ cùng camera, tỷ lệ và ánh sáng. Thay đường cong của từng cụm tóc thật, không thêm ảnh lên model.',font=f(15),fill=(198,206,214))
for i,(goal,name,view) in enumerate([('Head-Front','Face-Front','Mặt chính'),('Head-Side','Face-Side','Góc nghiêng'),('Portrait','Portrait','Chéo gần đúng')]):
 y=89+494*i
 d.text((18,y),view,font=f(18),fill=(240,181,112))
 for h,(p,label) in enumerate([(G/('Kane-R3-'+goal+'.png'),'Goal gốc'),(P/'armor-play'/'clean'/(name+'.png'),'ArmorPlay đã push'),(P/tag/'clean'/(name+'.png'),'Nắn mái: '+tag)]):
  x=17+h*470
  img=ImageOps.contain(Image.open(p).convert('RGB'),(454,429),Image.Resampling.LANCZOS)
  I.paste(img,(x+(454-img.width)//2,y+30));d.text((x,y+462),label,font=f(15),fill=(229,233,236))
I.save(D/f'Kane-{tag}-So-Goal.jpg',quality=90,optimize=True)
print(tag,diff,{k:[v['before']['border_symmetric_mean_px'],v['after']['border_symmetric_mean_px'],v['eye_visible_before'],v['eye_visible_after']] for k,v in j['head_matched_rasters'].items()})
