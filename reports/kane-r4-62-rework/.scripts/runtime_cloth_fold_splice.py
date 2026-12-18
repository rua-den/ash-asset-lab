"""Append only a reviewed native Oath fold as one shared-rig surface to the exact Orbital Lab asset.

Input bundle fields: positions[N,3] and normals[N,3] in stock Blender body local,
 triangles[F,3] indexing positions, triangle_uv[F,3,2] in honest editable PlateUV,
 native_weights[N,2] (Head then spine_03), source cloth outline vertex ids and optional
 stock_sew_pairs[K,2] (supplement idx, exact original 04 vertex idx). No scene/animation data.
"""
import copy, hashlib, json, struct, sys
from pathlib import Path
import numpy as np

W, INPUT, OUT = map(Path,sys.argv[1:4]);OUT.mkdir(parents=True,exist_ok=True)
P=W/'work/orbital-runtime-scratch'; A=W/'work'
sha=lambda x: hashlib.sha256(x).hexdigest()
F=(P/'Kane-Rework.glb').read_bytes()
assert sha(F)=='7edbbc3ba1e28b85543ad2b38dd1b15ed623da021aa20e0350119253c1ba0a8f'
L,=struct.unpack_from('<I',F,12);J=json.loads(F[20:20+L]);BIN=F[28+L:]
S=json.loads((P/'Kane-Rework.gltf').read_text());T=(P/'Kane-Rework.bin').read_bytes()
z=np.load(INPUT,allow_pickle=False)
p=z['positions'].astype('f4');n=z['normals'].astype('f4');tr=z['triangles'].astype('i4');uv=z['triangle_uv'].astype('f4');wt=z['native_weights'].astype('f4')
assert 500 < len(p) < 3000 and p.shape==n.shape and p.shape[1]==3
assert p[:,2].min()>1.40 and p[:,2].max()<1.72 and np.abs(p[:,:2]).max()<.24
assert len(tr) < 5000 and tr.ndim==2 and tr.shape[1]==3 and tr.min()==0 and tr.max()==len(p)-1
assert uv.shape==(*tr.shape,2) and np.isfinite(uv).all()
assert np.isfinite(n).all() and np.all(np.abs(np.linalg.norm(n,axis=1)-1)<2.e-4)
assert wt.shape==(len(p),2) and wt.min()>=0 and wt.max()<=1 and np.all(np.abs(wt.sum(1)-1)<2.e-6)
native=np.load(A/'probe-OrbitalPearl.npz',allow_pickle=False)['04 • Oath scarf']
if 'stock_scarf_basis_sha256' in z:
 assert str(z['stock_scarf_basis_sha256'])==sha(native.tobytes())
pins=z['stock_sew_pairs'].astype('i4') if 'stock_sew_pairs' in z else np.empty((0,2),'i4')
if len(pins):
 assert pins.ndim==2 and pins.shape[1]==2 and np.array_equal(p[pins[:,0]],native[pins[:,1]])
for q in (J,S):
 assert len(q['skins'])==1
 assert len(q['skins'][0]['joints'])==65 and q['skins']==J['skins']
 assert q['nodes']==J['nodes'] and q['meshes']==J['meshes'] and q['animations']==J['animations']
bones=[J['nodes'][i]['name'] for i in J['skins'][0]['joints']]
newid=bones.index('Head'),bones.index('spine_03')
clean={}
rows=[]
faces=[]
for t,U in zip(tr,uv):
 out=[]
 for i,x in zip(t,U):
  q=int(i),np.float32(x[0]),np.float32(1.-x[1])
  if q not in clean:
   clean[q]=len(rows);rows.append(q)
  out.append(clean[q])
 faces.extend(out)
ix=np.asarray([q[0] for q in rows],'i4')
I=np.asarray(faces,'<u2')
assert I.max()==len(ix)-1 and len(ix)<65535 and I.size%3==0
def toG(x):
 a=x[:,[0,2,1]].copy();a[:,2]*=-1;return a
P0,N=toG(p[ix]),toG(n[ix]);U=np.asarray([q[1:] for q in rows],'<f4')
WW=np.zeros((len(ix),4),'f4');WW[:,:2]=wt[ix,:]
JI=np.zeros((len(ix),4),'u1');JI[:,:2]=newid
# Sort strongest weight first, no bone reindex from the original bound skeleton.
sw=WW[:,1]>WW[:,0]
JI[sw,:2]=JI[sw,:2][:,::-1];WW[sw,:2]=WW[sw,:2][:,::-1]
MAT=next(i for i,m in enumerate(J['materials']) if m['name']=='Kane_Oxblood')
assert J['materials'][MAT]==S['materials'][MAT]
root=next(i for i,x in enumerate(J['nodes']) if x['name']=='Armature' and 'children' in x)
sample=next(x for x in J['nodes'] if x['name']=='Kane_Blackened_Plate')
assert sample=={'mesh':0,'name':'Kane_Blackened_Plate','skin':0} and not 'matrix' in J['nodes'][root]

def splice(G,initial,where):
 Q=copy.deepcopy(G);b=bytearray(initial)
 def add(x,ct,k,target,mm=False):
  b.extend(b'\0'*(-len(b)%4)); t=x.tobytes()
  view={'buffer':where,'byteLength':len(t),'byteOffset':len(b),'target':target}
  d={'bufferView':len(Q['bufferViews']),'componentType':ct,'count':len(x),'type':k}
  if mm:d['min']=(x.min(0).tolist() if x.ndim>1 else [int(x.min())]);d['max']=(x.max(0).tolist() if x.ndim>1 else [int(x.max())])
  i=len(Q['accessors']);Q['accessors'].append(d);Q['bufferViews'].append(view);b.extend(t);return i
 prim={'attributes':{'POSITION':add(P0,5126,'VEC3',34962,True),'NORMAL':add(N,5126,'VEC3',34962),
   'TEXCOORD_0':add(U,5126,'VEC2',34962),'JOINTS_0':add(JI,5121,'VEC4',34962),'WEIGHTS_0':add(WW,5126,'VEC4',34962)},
   'indices':add(I,5123,'SCALAR',34963,True),'material':MAT}
 meshid=len(Q['meshes']);Q['meshes'].append({'name':'Kane_OathRaised','primitives':[prim]})
 Q['nodes'][root]['children'].append(len(Q['nodes']))
 Q['nodes'].append({'mesh':meshid,'name':'Kane_OathRaised','skin':0})
 b.extend(b'\0'*(-len(b)%4));Q['buffers'][where]['byteLength']=len(b)
 assert b[:len(initial)]==initial
 assert all(Q[k]==G[k] for k in G.keys()-{'meshes','nodes','buffers','bufferViews','accessors'})
 assert all(Q[k][:len(G[k])]==G[k] for k in ('meshes','bufferViews','accessors'))
 assert all(x==y for i,(x,y) in enumerate(zip(Q['nodes'],G['nodes'])) if i!=root)
 assert Q['nodes'][root]['children'][:-1]==G['nodes'][root]['children']
 return Q,b

GG,bb=splice(J,BIN,0);SS,tt=splice(S,T,1)
raw=json.dumps(GG,separators=(',',':'),ensure_ascii=False).encode();raw+=b' '*(-len(raw)%4)
new=struct.pack('<4sIIII',b'glTF',2,28+len(raw)+len(bb),len(raw),0x4e4f534a)+raw+struct.pack('<II',len(bb),0x004e4942)+bb
OUT.joinpath('Kane-Rework.glb').write_bytes(new)
OUT.joinpath('Kane-Rework.gltf').write_text(json.dumps(SS,separators=(',',':'),ensure_ascii=False))
OUT.joinpath('Kane-Rework.bin').write_bytes(tt)
e={'source_npz_sha256':sha(INPUT.read_bytes()),'new_glb_sha256':sha(new),'old_glb_sha256':sha(F),
   'bone_slots':dict(zip(('Head','spine_03'),newid)), 'original_bind_matrices_and_animation_and_materials_exact':True,
   'original_pack_prefix_bytes_exact':len(T),'extra_bytes':len(tt)-len(T),
   'extra_mesh_triangles':len(tr),'gltf_extra_mesh_vertices':len(P0),'native_mesh_vertices':len(p),
   'cloth_anchors_identical_to_native_rest':int(len(pins)),'material_unchanged':'Kane_Oxblood','morph_deltas':0,
   'only_original_scene_change':'one render child under the existing shared Armature',
   'tests':'Candidate only; validate actual Godot import & helmet visibility, plus images and pose motion independently.'}
OUT.joinpath('raised-fold-byte-guard.json').write_text(json.dumps(e,indent=2)+'\n')
OUT.joinpath('raised-fold-witness.json').write_text(json.dumps({'mesh_positions':P0.tolist(),'triangles':int(len(tr)),'weights':WW.tolist(),
   'pin_positions':toG(p[pins[:,0]]).tolist() if len(pins) else []},separators=(',',':')))
print(e)
