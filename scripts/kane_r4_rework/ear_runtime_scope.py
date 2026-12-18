"""Confirm the ear-window GLB preserved the actual ear geometry, skin/eyes and every non-hair mesh."""
from pathlib import Path
import sys,struct,json,hashlib,numpy as np
W=Path(sys.argv[1])/'work'
def read(d):
 r=(W/d/'Kane-Godot'/'KaneR4'/'Kane-Rework.glb').read_bytes();l=struct.unpack_from('<I',r,12)[0];return r,json.loads(r[20:20+l]),r[l+28:]
B,q,x=read('portable-lustre');E,r,y=read('portable-ear')
def bytes_of(d,s,ix):
 a=d['accessors'][ix];v=d['bufferViews'][a['bufferView']]
 dims={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];t={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];sz=np.dtype(t).itemsize
 return np.ndarray((a['count'],dims),dtype=t,buffer=s,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dims*sz),sz)).tobytes()
H=lambda v:hashlib.sha256(v).hexdigest()
d={}
assert q['materials']==r['materials'] and q['nodes']==r['nodes'] and q['skins']==r['skins']
for m,w in zip(q['meshes'],r['meshes']):
 assert m['name']==w['name'] and len(m['primitives'])==len(w['primitives'])
 C=[]
 for a,b in zip(m['primitives'],w['primitives']):
  assert a['material']==b['material']
  C.extend(k for k,u in a['attributes'].items() if bytes_of(q,x,u)!=bytes_of(r,y,b['attributes'][k]))
 if C:d[m['name']]=sorted(C)
assert set(d)<={'Kane_Hair','Kane_Strands','Kane_Wisps'} and 'Kane_Hair' in d and set(x for y in d.values() for x in y)=={'NORMAL','POSITION'}
tex={}
for a,b in zip(q['images'],r['images']):
 assert a['name']==b['name']
 u=q['bufferViews'][a['bufferView']];v=r['bufferViews'][b['bufferView']];i=u.get('byteOffset',0);j=v.get('byteOffset',0)
 p=x[i:i+u['byteLength']];z=y[j:j+v['byteLength']]
 if p!=z:tex[a['name']]=[H(p),H(z)]
assert set(tex)=={'KaneHair'}
Q={'source_glb':H(B),'candidate_glb':H(E),'all_actual_face_and_brows_geometry_byte_identical':True,'shade_and_material_objects_byte_identical':True,'only_changed_render_primitives':d,'atlas_only_changed':tex}
(W/'ear-runtime-scope.json').write_text(json.dumps(Q,indent=2)+'\n')
print(json.dumps(Q,indent=2))
