"""Exact accessor/texture scope envelope from the stable SideWave portable to the chosen EyeHood portable."""
from pathlib import Path
import struct,sys,hashlib,json,numpy as np
R=Path(sys.argv[1]);p=R/'work'/'portable-side'/'Kane-Godot'/'KaneR4'/'Kane-Rework.glb'
q=R/'work'/'portable-eye'/'Kane-Godot'/'KaneR4'/'Kane-Rework.glb'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:]
def values(J,b,idx):
 a=J['accessors'][idx];v=J['bufferViews'][a['bufferView']]
 dtype={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
 cols={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];k=np.dtype(dtype).itemsize
 return np.ndarray((a['count'],cols),dtype=dtype,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*cols),k)).tobytes()
A,x=load(p);B,y=load(q);changed={};same_num=0
for m,n in zip(A['meshes'],B['meshes']):
 assert m['name']==n['name'] and len(m['primitives'])==len(n['primitives'])
 names=[]
 for a,b in zip(m['primitives'],n['primitives']):
  assert a['material']==b['material']
  for k,u in a['attributes'].items():
   if values(A,x,u)!=values(B,y,b['attributes'][k]):names.append(k)
   else:same_num+=1
 if names:changed[m['name']]=sorted(names)
assert set(changed)=={'Kane_Brows','Kane_Face'},changed
assert set(n for d in changed.values() for n in d)=={'NORMAL','POSITION'}
assert A['materials']==B['materials'], 'Unexpected material changes'
tex={t:[sha(R/'work'/v/'KaneR4'/t) for v in ('godot-side','godot-eye')] for t in ('RW-KaneFace.jpg','RW-KaneHair.jpg')}
print(json.dumps({'prior_scope_sha':sha(p),'candidate_scope_sha':sha(q),'mesh_changes':changed,'same_raw_primitive_attributes':same_num,'PBR_material_objects_exact_equal':True,'texture_sha_prev_after':tex},indent=2))
