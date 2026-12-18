"""Identify real original hair ribbons causing persistent canonical contour error; no sculpt yet."""
import ctypes,json,sys
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import label
W=Path(sys.argv[1]);T=sys.argv[2];A=W/'work'
J=json.loads((A/f'probe-{T}.json').read_text());P=np.load(A/f'probe-{T}.npz')
def groups(k):
 V=P[k];E=P[k+'#edge'];par=np.arange(len(V))
 def get(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 for a,b in E:par[get(a)]=get(b)
 N={}
 for i in range(len(V)):N.setdefault(get(i),[]).append(i)
 order=list(sorted(N.values(),key=lambda v:v[0]));ids=np.zeros(len(V),'i4')
 for j,i in enumerate(order):ids[i]=j
 return order,ids
H='17 • Ash hair';slots,com=groups(H);assert len(slots)==153
name_loose='20 • Loose hair';loose,lc=groups(name_loose);assert len(loose)==84
F=ctypes.CDLL(str(A/'raster.so')).mask
F.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_int]+[ctypes.c_void_p]*5+[ctypes.c_int]
res={}
for name in ('Front','Side'):
 bg=Image.open(W/'goal'/f'Kane-R3-Head-{name}.png').convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
 b=np.asarray(bg).astype('i2');L=b[:,:,0]*.21+b[:,:,1]*.71+b[:,:,2]*.08
 pale=(abs(b[:,:,0]-b[:,:,2])<22)&(abs(b[:,:,0]-b[:,:,1])<14)&(L>148)
 x,num=label(pale);rim=set(np.r_[x[0],x[-1],x[:,0],x[:,-1]])-{0}
 y,_=label(~np.isin(x,list(rim)));s=np.bincount(y.ravel());s[0]=0
 G=y==np.argmax(s)
 c=J['cameras']['RW Goal | Face '+name];depth=np.full((512,512),100,'f4');out=np.zeros((512,512),'u1')
 for k,d in J['objects'].items():
  if k[:2] not in ('16','17','18','19','20'):continue
  V=P[k];M=np.asarray(d['matrix']);V=V@M[:3,:3].T+M[:3,3]
  v=V@np.asarray(c['basis'])+np.asarray(c['origin']);v[:,0]*=512;v[:,1]=(1-v[:,1])*512;v=np.ascontiguousarray(v,'f4')
  t=np.ascontiguousarray(P[k+'#tri'],'i4')
  ids=np.ascontiguousarray((com[t[:,0]]+1 if k==H else (lc[t[:,0]]+154 if k==name_loose else np.full(len(t),int(k[:2])+230,'i4'))))
  F(512,512,len(t),v.ctypes.data,t.ctypes.data,ids.ctypes.data,depth.ctypes.data,out.ctypes.data,0)
 hp=(out>0)&(out<255)
 # Rows with the largest overshoot from actual native donor geometry. Bright top spikes are handled separately.
 side='right' if name=='Front' else 'left'
 q={};count=Counter();rim_loose=Counter()
 for iy in range(128,280):
  rows=np.flatnonzero(out[iy]);g=np.flatnonzero(G[iy])
  if not len(rows) or not len(g):continue
  j=-1 if side=='right' else 0;g0=int(g[j]);m=int(rows[j])
  d=(m-g0)*(1 if side=='right' else -1)
  if d>5:
   occup=out[iy,min(g0,m)-3:max(g0,m)+4];bins=Counter(int(k)-1 for k in occup if 1<=k<=153)
   count.update(bins);lb=Counter(int(k)-154 for k in occup if 154<=k<=237);rim_loose.update(lb);q[str(iy)]=[g0,m,d,int(out[iy,m]),dict(bins),dict(lb)]
 crest={}
 for ix in range(90,439):
  gs=np.flatnonzero(G[:,ix]);ms=np.flatnonzero(out[:,ix])
  if not len(gs) or not len(ms):continue
  y0,y1=int(gs[0]),int(ms[0]);crest[str(ix)]=[y0,y1,int(out[y1,ix])]
 print(name,side,'coarse', count.most_common(16),'loose',rim_loose.most_common(16),'max edgeovershoot',max((m[2] for m in q.values()),default=0))
 rows=[]
 for yy in range(512):
  gg=np.flatnonzero(G[yy])
  if len(gg):rows.append([yy,int(gg[0]),int(gg[-1])])
 res[name]=dict(side=side,extra_over5px=q,top_variance_counts=crest,group_weights=dict(count),loose_weights=dict(rim_loose),rows=rows,dimensions=[512,512])
(W/'work'/f'hair-source-contour-{T}.json').write_text(json.dumps(res,indent=2)+'\n')
