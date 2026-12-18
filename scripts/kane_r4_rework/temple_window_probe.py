"""Distinguish native ear registration from hair overlap under the real canonical profile."""
import json,ctypes,sys,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
R=Path(sys.argv[1]);tag=sys.argv[2];W=R/'work';P=np.load(W/f'probe-{tag}.npz');J=json.loads((W/f'probe-{tag}.json').read_text())
mask=ctypes.CDLL(str(W/'raster.so')).mask;mask.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*5+[ctypes.c_int]
h='17 • Ash hair';s='16 • Kane face';ct=512
def components(nm):
 a=P[nm];e=P[nm+'#edge'];o=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(a),len(a)));return connected_components(o,directed=False)
N,G=components(h);N0,G0=components(s);assert N==153 and N0==38
ear=20 # Positive-X native pinna; negative counterpart is component 5.
assert (G0==ear).sum()==266 and np.min(P[s][G0==ear,0])>0
c=J['cameras']['RW Goal | Face Side'];dep=np.full((ct,ct),100.,'f4');img=np.zeros((ct,ct),'u1');bare=np.zeros_like(img)
for k,o in J['objects'].items():
 if k[:2] not in ('16','17','18','19','20'):continue
 X=P[k];T=np.ascontiguousarray(P[k+'#tri'],'i4');M=np.array(o['matrix'])
 v=(X@M[:3,:3].T+M[:3,3])@np.array(c['basis'])+np.array(c['origin']);v[:,0]*=ct;v[:,1]=(1-v[:,1])*ct;v=np.ascontiguousarray(v,'f4')
 if k==h:L=np.ascontiguousarray(G[T[:,0]]+1,'i4')
 elif k==s:
  E=np.ascontiguousarray(np.where(G0[T[:,0]]==ear,171,0),'i4')
  d0=np.full_like(dep,100.)
  mask(ct,ct,len(T),v.ctypes.data,T.ctypes.data,E.ctypes.data,d0.ctypes.data,bare.ctypes.data,0)
  L=np.ascontiguousarray(np.where(G0[T[:,0]]==ear,171,170),'i4')
 else:L=np.full(len(T),{'18':160,'19':180,'20':161}[k[:2]],'i4')
 mask(ct,ct,len(T),v.ctypes.data,T.ctypes.data,L.ctypes.data,dep.ctypes.data,img.ctypes.data,0)
goal=[(260,228),(266,219),(279,209),(293,210),(307,216),(321,227),(324,244),(319,261),(312,275),(304,287),(292,299),(274,305),(265,297),(263,281),(253,267),(254,244)]
draft=Image.new('1',(ct,ct));ImageDraw.Draw(draft).polygon(goal,fill=1);decl=np.asarray(draft).astype(bool)
native=(bare==171);vis=(img==171)
mask0=decl&native;mask1=mask0&~vis;K=np.bincount(img[mask1],minlength=256)
rank=[]
for i in np.argsort(-K):
 if not K[i]:break
 v=np.where(mask1&(img==i));q0=130
 rank.append({'mesh_id':int(i),'group_if_primary':int(i)-1 if 1<=i<=153 else None,'occluded_pixels_in_shared_ear_target':int(K[i]),'box_seen_y_then_x':[[int(v[0].min()),int(v[0].max())],[int(v[1].min()),int(v[1].max())]]})
out={'canonical_owner_visible_ear_trace_pixels':int(decl.sum()),'full_native_ear_projected_pixels':int(native.sum()),'overlap_pixels_native_ear_and_manual_owner':int((native&decl).sum()),'currently_visible_in_overlap':int((vis&decl).sum()),'full_currently_visible_actual_pinna_px':int(vis.sum()),'hit_component_labels':rank,'trace_polygon':goal,'limits':'Manually outlined art rim at originally registered profile; numeric overlap conditional on true native ear geometry. Caller should verify owner circumference does not imply expanding ear by camera lighting.'}
(W/f'temple-window-{tag}.json').write_text(json.dumps(out,indent=2)+'\n')
Y=Image.open(R/'goal'/'Kane-R3-Head-Side.png').convert('RGB').resize((ct,ct),Image.Resampling.LANCZOS);U=Y.copy()
A=np.asarray(U).copy();A[mask0&vis]=[64,203,156];A[mask1]=[224,94,119];A[decl&~native]=[245,200,92]
panel=Image.new('RGB',(1040,536),'#191c26');panel.paste(Y,(0,24));panel.paste(Image.fromarray(A),(520,24));d=ImageDraw.Draw(panel);d.text((8,5),'Goal goc',fill='white');d.text((528,5),'ID that: xanh mo, do bi che, vang ngoai mesh tai',fill='white')
panel.save(W/f'temple-window-{tag}.jpg',quality=92,optimize=True)
print(json.dumps(out))
