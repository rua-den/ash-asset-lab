"""The selected material variant may change only the native hair colour atlas, not any mesh or other textures."""
import sys,json,struct,hashlib,numpy as np
from pathlib import Path
R=Path(sys.argv[1]);W=R/'work'
root=W/'portable-eye'/'Kane-Godot'/'KaneR4';cur=W/'portable-lustre'/'Kane-Godot'/'KaneR4'
def unpack(p):
 d=p.read_bytes();L=struct.unpack_from('<I',d,12)[0];return d,json.loads(d[20:20+L]),d[28+L:]
def data(J,b,i):
 a=J['accessors'][i];q=J['bufferViews'][a['bufferView']]
 t={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
 cols={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];s=np.dtype(t).itemsize
 return np.ndarray((a['count'],cols),dtype=t,buffer=b,offset=q.get('byteOffset',0)+a.get('byteOffset',0),strides=(q.get('byteStride',cols*s),s)).tobytes()
def sh(x):return hashlib.sha256(x).hexdigest()
A,d,x=unpack(root/'Kane-Rework.glb');B,e,y=unpack(cur/'Kane-Rework.glb')
assert d['materials']==e['materials'] and d['nodes']==e['nodes'] and d['scenes']==e['scenes'] and d['meshes']==e['meshes']
same=0
for group,inc in zip(d['meshes'],e['meshes']):
 assert group['name']==inc['name'] and len(group['primitives'])==len(inc['primitives'])
 for a,b in zip(group['primitives'],inc['primitives']):
  for k,i in a['attributes'].items():
   assert data(d,x,i)==data(e,y,b['attributes'][k]),(k,group['name']);same+=1
changed={}
for j,i in zip(d['images'],e['images']):
 assert j['name']==i['name'];vx=d['bufferViews'][j['bufferView']];vy=e['bufferViews'][i['bufferView']]
 sa=vx.get('byteOffset',0);sb=vy.get('byteOffset',0);xd=x[sa:sa+vx['byteLength']];yd=y[sb:sb+vy['byteLength']]
 if xd!=yd:changed[j['name']]=[sh(xd),sh(yd)]
assert set(changed)=={'KaneHair'},changed
q=json.loads((W/'godot-lustre'/'QA'/'rework.json').read_text())
assert q['nape_lustre_albedo_texels']>0 and q['glb_sha256']==sh(B)
receipt={'stable_source_glb':sh(A),'candidate_glb':sh(B),'unchanged_mesh_attrib_accessors_count':same,'only_changed_image_bytes':changed,'scope_atlas_texels':q['nape_lustre_albedo_texels'],'assertions':'All mesh position/normal/UV/color/weight/joint attribute accessors compare byte-exact. Original material objects and scene rig identical. Exactly KaneHair bytes changed.'}
(W/'nape-lustre-runtime-scope.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt,indent=2))
