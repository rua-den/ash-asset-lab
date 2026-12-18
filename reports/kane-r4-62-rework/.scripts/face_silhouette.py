from pathlib import Path
from PIL import Image
import numpy as np,json,sys
D=Path(sys.argv[1]);tag=sys.argv[2]
y=np.arange(300,366)
ps=[D/'goal/Kane-R3-Head-Side.png',D/'render/EarWindowSoft/clean/Face-Side.png',D/'render'/tag/'clean/Face-Side.png'];data={}
for k,p in zip(('goal','baseline','candidate'),ps):
 a=np.array(Image.open(p).convert('RGB').resize((512,512),Image.Resampling.LANCZOS),float);cs=[]
 for yy in y:
  row=a[yy];bc=np.median(row[10:40],axis=0);d=np.linalg.norm(row-bc,axis=1)
  j=next(i for i in range(55,176) if min(d[i+1:i+3])>32 and d[i]>32)
  cs.append(j-1+np.clip((32-d[j-1])/(d[j]-d[j-1]+1e-6),0,1))
 q=np.array(cs);target=q if k=='goal' else np.array(data['goal']['edge']);data[k]={'edge':cs,'mae':round(float(abs(q-target).mean()),3),'upperlip_mae':round(float(abs(q-target)[(y>=324)&(y<=342)].mean()),3),'side_eye_to_lip_endpoint_source':p.name}
(D/'work'/('silhouette-'+tag+'.json')).write_text(json.dumps(data,indent=2))
print({k:(v['mae'],v['upperlip_mae']) for k,v in data.items()})
