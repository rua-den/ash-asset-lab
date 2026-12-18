"""Fixed-frame comparison of original concept and actual Blender shoulder pixels."""
from pathlib import Path
import sys,json
from PIL import Image,ImageFont,ImageDraw
import numpy as np
R=Path(sys.argv[1]);tag=sys.argv[2]
files=[]
for q in ('Front','Side','Back'):
 l=np.asarray(Image.open(R/'work'/f'armor0-armor-{q}-labels.png'))
 row=np.mgrid[:512,:341][0]
 m=(l==3)&(row>101)&(row<155) # registered model's top plates away from skin and garment
 sequence=[('owner_goal',R/'goal'/f'Kane-R3-Body-{q}.png'),('before',R/'render'/'canon-final'/'clean'/f'Body-{q}.png'),('candidate',R/'render'/tag/'clean'/f'Body-{q}.png')]
 vals={};arr=[];pix={};masks={}
 for key,f in sequence:
  im=Image.open(f).convert('RGB').resize((341,512),Image.Resampling.LANCZOS)
  a=np.asarray(im).astype('i2');arr.append(im)
  C=a[...,0]-a[...,2];L=a.sum(2)/3.
  keep={'plate_surface':m&(C<12)&(L<145)&(L>19),'trim':m&(C>24)&(L>39)}
  pix[key]=a;masks[key]=keep
 for key,a in pix.items():
  keep={k:masks['owner_goal'][k]&masks['before'][k] for k in masks['before']}
  vals[key]={k:{'matched_same_coordinates':int(roi.sum()),'median_rgb':np.median(a[roi],axis=0).tolist()} for k,roi in keep.items()}
  assert all(v['matched_same_coordinates']>80 for v in vals[key].values()),(q,key,vals[key])
 distance=lambda a,b:float(np.linalg.norm(np.asarray(a)-b))
 error={k:[round(distance(vals[x][k]['median_rgb'],vals['owner_goal'][k]['median_rgb']),3) for x in ('before','candidate')] for k in ('plate_surface','trim')}
 files.append((q,vals,error,arr))
font=lambda x:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',x)
J=Image.new('RGB',(1256,1368),(20,24,30));d=ImageDraw.Draw(J)
d.text((22,15),'Kane • Đo vật liệu riêng khỏi dáng',font=font(27),fill=(242,227,210))
d.text((22,53),'Cùng pose, mesh gốc, camera và nguồn sáng giữa hai cột Blender; không chỉnh ảnh sau render.',font=font(15),fill=(193,203,218))
for i,(view,v,e,arr) in enumerate(files):
 y=94+405*i
 d.text((22,y),f'{view}  |  Sai số RGB vai {e["plate_surface"][0]:.1f} → {e["plate_surface"][1]:.1f}; viền {e["trim"][0]:.1f} → {e["trim"][1]:.1f}',font=font(16),fill=(241,185,111))
 for j,(im,n) in enumerate(zip(arr,['Goal gốc','GoalCanon, cũ','Đổi duy nhất vật liệu'])):
  x=22+j*410
  d.text((x,y+30),n,font=font(16),fill=(242,237,223))
  J.paste(im.crop((44,82,296,287)).resize((402,326),Image.Resampling.NEAREST),(x,y+54))
J.save(R/'delivery'/('Kane-Armor-So-Vat-Lieu-'+tag+'.jpg'),quality=89,optimize=True)
(R/'work'/('armor-matte-photometry-'+tag+'.json')).write_text(json.dumps({'comparison_scope':'Median RGB on the identical pixel coordinates in fixed-frame model-labelled shoulder regions (mask requires the selected color class in older model AND owner Goal). Not physical reflectance or a whole-model percent match. Illustrated Goal may have a different light from 3D.', 'all_three_views':{'data':{q:{'by_sample':a,'rgb_distance_before_and_candidate':e} for q,a,e,_ in files}}},indent=2))
for q,a,e,_ in files: print(q,e)
