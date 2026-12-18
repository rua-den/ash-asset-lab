"""Compose only the reviewed nose/lip differential and, optionally, a clearance-guarded portion of the jaw corners."""
import sys,bpy,hashlib,numpy as np
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];R=Path(a[0]);label=a[1];kind=a[2];assert kind in ('mouth','guarded','pinned')
assert bpy.context.scene['Rework milestone']=='GoalRimSoft'
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import apply,base,finish,sm,modstats
s=R/'work';f=bpy.data.objects['16 • Kane face'];o=f.data;V=base(f)
A=s/'reviewed-face-delta-JawLip.npz';B=s/'reviewed-face-delta-JawCornerOnly.npz';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(A)=='f9758b986ea90c91293c18df0492ed53b7fa400b30947c599163f8786b727271'
edge=np.array([e.vertices[:] for e in o.edges]);H=hashlib.sha256(V.tobytes()).hexdigest()
F=[]
for fn in (A,B):
 Z=np.load(fn,allow_pickle=False);i=Z['idx'];assert np.array_equal(edge,Z['E']) and str(Z['base_sha'])==H and np.array_equal(V[i],Z['old'])
 D=np.zeros_like(V);D[i]=Z['delta'];F.append(D)
D=F[0]-F[1];D[np.linalg.norm(D,axis=1)<1.e-5]=0.
if kind=='guarded':
 # Original expanded corners intersect rear wisp roots and two throat rolls.
 # Preserve exact seam rear of cheeks and lower neck, transfer a smooth anterior fraction only.
 X,Y,Z=V.T
 G=sm(-.027,-.074,Y)*sm(1.612,1.633,Z)
 S=np.ascontiguousarray(F[1]*(G*.84)[:,None],'f4')
 S[np.linalg.norm(S,axis=1)<1.e-5]=0.
 D+=S
if kind=='pinned':
 # Reuse real point contact witnesses from the rejected broad trial to pin
 # only the active rear wisps/seam inside the animation library. Blend the
 # leaf-corner correction by nearest geodesic edge distance; do not touch
 # camera, physical garment attachment, or engine visibility to mask a hit.
 from heapq import heappop,heappush
 import json
 safe_mask=R/'work/jaw-pinned-guard.indices.json'
 if safe_mask.exists():
  K=json.loads(safe_mask.read_text())
  assert K['base_face_basis_sha256']==H
  frozen=set(K['frozen_indices']);assert all(193<i<len(V) for i in frozen) and len(frozen)>30
 else:
  old=json.loads((R/'work'/'jawlip-pose-old.json').read_text())['poses']
  new=json.loads((R/'work'/'jawlip-pose-new.json').read_text())['poses']
  frozen=set()
  for mode,b in new.items():
   if not mode.startswith('exposed'):continue
   for name,row in b.items():
    prior=old[mode][name]
    for target,ls in row.items():
     was={tuple(x) for x in prior.get(target,[])}
     now={tuple(x) for x in ls}
     if len(now)<=len(was):continue
     for j,k in now-was:frozen.update(o.polygons[j].vertices)
 dist=np.full(len(V),np.inf,dtype='f4');adj=[[] for _ in V]
 for i,j in edge:
  e=float(np.linalg.norm(V[i]-V[j]));adj[i].append((j,e));adj[j].append((i,e))
 H=[]
 for i in sorted(frozen):
  dist[i]=0.;heappush(H,(0.,i))
 while H:
  val,i=heappop(H)
  if val>float(dist[i])+1.e-7:continue
  for j,k in adj[i]:
   c=val+k
   if c<.028 and c<float(dist[j])-1.e-7:
    dist[j]=c;heappush(H,(c,j))
 W=sm(.003,.025,dist)
 delta=np.ascontiguousarray(F[1]*(W*.88)[:,None],'f4')
 delta[np.linalg.norm(delta,axis=1)<1.e-5]=0.
 assert not delta[list(frozen)].any()
 D+=delta
idx=np.flatnonzero(np.linalg.norm(D,axis=1)>0);assert idx.size>1200 and idx.min()>193
apply(f,D);new=base(f);mesh=f.data
assert np.array_equal(V[:194],new[:194])
loops=np.empty(len(mesh.loops),'i4');mesh.loops.foreach_get('vertex_index',loops);I=np.flatnonzero(np.isin(loops,idx));j=loops[I]
for key,col,c,v in [('RW | frontal glaze',0,.001,1.6984),('RW | lateral glaze',1,-.015,1.690)]:
 u=mesh.uv_layers[key];ary=np.empty(len(u.data)*2,'f4');u.data.foreach_get('uv',ary);ary=ary.reshape(-1,2)
 ary[I,0]=.5+(new[j,col]-c)/.322;ary[I,1]=.5+(new[j,2]-v)/.322;u.data.foreach_set('uv',ary.ravel())
data={'mode':kind,'scope':'Real nose/lip depth from the reviewed same-mesh local artist differential, no neck/eyes/tail or garment movement. The guarded option adds a smooth protected anterior portion of jaw corners only. Neither includes the held full JawLip jaw.', 'source_delta_files_sha256':[sha(A),sha(B)],'prior_native_face_basis_sha256':H, 'native_face_basis_sha256':hashlib.sha256(new.tobytes()).hexdigest(),'geometry':modstats(new-V)}
finish(R,label,data,'Kane-R3-Portrait.png')
