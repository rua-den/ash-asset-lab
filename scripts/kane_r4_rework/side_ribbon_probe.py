"""Attribute excess in the fixed canonical profile silhouette to actual native ribbon index."""
import sys,json,ctypes
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import label
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D=Path(sys.argv[1]);name=sys.argv[2];W=D/'work';J=json.loads((W/f'probe-{name}.json').read_text());P=np.load(W/f'probe-{name}.npz');S=ctypes.CDLL(str(W/'raster.so'));mask=S.mask;mask.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*5+[ctypes.c_int]
key='17 • Ash hair';coords=P[key]
E=P[key+'#edge'];csr=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(coords),len(coords))).tocsr();ng,groups=connected_components(csr,directed=False);assert ng==153
cam=J['cameras']['RW Goal | Face Side'];normals=None;depth=np.full((512,512),100,'f4');labels=np.zeros((512,512),'u1')
for k,o in J['objects'].items():
 if k[:2] not in ('16','17','18','19','20','04'):continue
 v=P[k];t=np.ascontiguousarray(P[k+'#tri'],'i4');mt=np.asarray(o['matrix'])
 q=(v@mt[:3,:3].T+mt[:3,3])@np.asarray(cam['basis'])+np.asarray(cam['origin'])
 q[:,0]*=512;q[:,1]=(1-q[:,1])*512;q=np.ascontiguousarray(q,'f4')
 if k==key:
  assert np.all(np.diff(groups[t],axis=1)==0)
  m=np.ascontiguousarray(groups[t[:,0]]+1,'i4')
 else:m=np.full(len(t),{'18':160,'20':161,'16':170,'19':180,'04':190}[k[:2]],'i4')
 mask(512,512,len(t),q.ctypes.data,t.ctypes.data,m.ctypes.data,depth.ctypes.data,labels.ctypes.data,0)
a=Image.open(D/'goal'/'Kane-R3-Head-Side.png').convert('RGB').resize((512,512),Image.Resampling.LANCZOS);q=np.asarray(a).astype('i2');l=q[...,0]*.21+q[...,1]*.71+q[...,2]*.08
pale=(abs(q[...,0]-q[...,2])<22)&(abs(q[...,0]-q[...,1])<14)&(l>148)
H,_=label(pale);wall=set(np.r_[H[0],H[-1],H[:,0],H[:,-1]])-{0}
m,_=label(~np.isin(H,list(wall)));Y=np.bincount(m.ravel());Y[0]=0;G=(m==np.argmax(Y))
diff=[];excess=defaultdict(list);need=defaultdict(list)
for y in range(4,355):
 u=np.flatnonzero(G[y]);v=np.flatnonzero((labels[y]>0)&(labels[y]!=190))
 if len(u)<1 or len(v)<1:continue
 ids=[int(labels[y,v[0]]),int(labels[y,v[-1]])]
 row={'y':y,'goal':u[[0,-1]].tolist(),'mesh':v[[0,-1]].tolist(),'edge_ids':ids}
 diff.append(row);d=int(v[-1]-u[-1])
 if d>2:excess[ids[-1]].append((y,d))
 elif d<-2:need[ids[-1]].append((y,-d))
rank=lambda T:sorted([{'edge_id':k,'group_if_primary':int(k-1) if k<=153 else None,'rows':len(v),'pixels_total':sum(p[1] for p in v), 'range_y':[v[0][0],v[-1][0]],'peak':max(p[1] for p in v)} for k,v in T.items()],key=lambda r:-r['pixels_total'])
receipt={'native_rightmost_side_margin':diff,'excess_rear_profile':rank(excess),'missing_rear_profile':rank(need),'scope':'Owner Head-Side 512px, actual geometry raster and ID. Front unchanged; not an alternate reference angle.'}
(W/f'side-ribbon-probe-{name}.json').write_text(json.dumps(receipt,indent=2))
print('largest measured profile excess',rank(excess)[:15])
print('largest measured profile gaps',rank(need)[:12])
