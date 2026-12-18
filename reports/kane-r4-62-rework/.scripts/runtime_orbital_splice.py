"""Splice exactly the 80 finalized corneal glint vertices into JawPinned; no atlas rebuild."""
import hashlib,struct,copy,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
R=Path(sys.argv[1]);GLB=Path(sys.argv[2]);SIDE=Path(sys.argv[3]);BINS=Path(sys.argv[4]);D=Path(sys.argv[5]);D.mkdir(parents=True,exist_ok=True)
sha=lambda x:hashlib.sha256(x).hexdigest()
raw=GLB.read_bytes();assert sha(raw)=='1d36e6f156b3ada59a297f6ea8385e4d97d19d5996a74599c460fbfba17a9628'
S=json.loads(SIDE.read_text());B0=BINS.read_bytes();L=struct.unpack_from('<I',raw,12)[0];J=json.loads(raw[20:20+L]);BIN=raw[28+L:];m=next(x for x in J['meshes'] if x['name']=='Kane_Face');prim=next(x for x in m['primitives'] if J['materials'][x['material']]['name']=='Kane_Glint')
assert len(prim['targets'])==5 and [J['accessors'][prim['attributes'][k]]['count'] for k in ['POSITION','NORMAL']]==[80,80]
A=R/'work';q=np.load(A/'reviewed-face-delta-OrbitalPearl.npz',allow_pickle=False);ids=q['idx'];assert len(ids)==80
prior=np.load(A/'probe-JawPinned.npz')['16 • Kane face'];new=np.load(A/'probe-OrbitalPearl.npz')['16 • Kane face']
assert np.array_equal(np.flatnonzero(np.any(prior!=new,axis=1)),ids)
assert sha(new.tobytes())==json.loads((A/'stage-GoalOrbitalPearl.json').read_text())['native_face_basis_sha256']
def val(i):
 a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];num={'SCALAR':1,'VEC3':3}[a['type']];d=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']])
 return np.ndarray((a['count'],num),dtype=d,buffer=BIN,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',num*d.itemsize),d.itemsize)).copy()
before=val(prim['attributes']['POSITION']);bl=before[:,[0,2,1]].copy();bl[:,1]*=-1
distance,index=cKDTree(prior[ids]).query(bl);assert distance.max()<1.e-7 and len(set(index))==80
for p0 in m['primitives']:
 if p0 is prim:continue
 u=val(p0['attributes']['POSITION']);v=u[:,[0,2,1]].copy();v[:,1]*=-1
 assert cKDTree(prior[ids]).query(v)[0].min()>1.e-7
latter=new[ids[index]][:,[0,2,1]].copy();latter[:,2]*=-1;faces=val(prim['indices']).astype('i4').reshape(-1,3)
def norms(x):
 n=np.linalg.norm(x,axis=1,keepdims=True);return x/np.maximum(n,1.e-14)
def normal(x):
 t=np.cross(x[faces[:,1]]-x[faces[:,0]],x[faces[:,2]]-x[faces[:,0]]);n=np.zeros_like(x)
 for i in range(3):np.add.at(n,faces[:,i],t)
 return norms(n)
n0=normal(before.astype('f8'));n1=normal(latter.astype('f8'));ori=val(prim['attributes']['NORMAL']).astype('f8')
k=np.cross(n0,n1);dot=np.einsum('ij,ij->i',n0,n1);assert dot.min()>-.99
ns=norms(ori+np.cross(k,ori)+np.cross(k,np.cross(k,ori))/(1.+dot[:,None]))
changes={'POSITION':latter,'NORMAL':ns};mappings={}
def put(source,original,buffer_index):
 J0=copy.deepcopy(source);B=bytearray(original)
 for typ,data in changes.items():
  idx=prim['attributes'][typ];u=J0['accessors'][idx]
  newraw=np.asarray(data,dtype='<f4').tobytes();B.extend(b'\0'*(-len(B)%4))
  u['bufferView']=len(J0['bufferViews']);u.pop('byteOffset',None)
  if 'min' in u:u['min']=np.asarray(data,dtype='f4').min(0).tolist();u['max']=np.asarray(data,dtype='f4').max(0).tolist()
  J0['bufferViews'].append({'buffer':buffer_index,'byteOffset':len(B),'byteLength':len(newraw),'target':34962});B.extend(newraw)
  mappings[typ]=idx
 assert bytes(B[:len(original)])==original
 J0['buffers'][buffer_index]['byteLength']=len(B)
 assert all(source[k]==J0[k] for k in J0.keys()-{'buffers','bufferViews','accessors'})
 assert all(a==b for i,(a,b) in enumerate(zip(J0['accessors'],source['accessors'])) if i not in mappings.values())
 assert J0['bufferViews'][:len(source['bufferViews'])]==source['bufferViews']
 assert len(B)-len(original)==80*3*4*2
 return J0,B
F,z=put(J,BIN,0);E,h=put(S,B0,1);assert F['materials']==E['materials']==J['materials']
H=json.dumps(F,ensure_ascii=False,separators=(',',':')).encode();H+=b' '*(-len(H)%4)
D.joinpath('Kane-Rework.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(H)+len(z),len(H),0x4e4f534a)+H+struct.pack('<II',len(z),0x004e4942)+z)
D.joinpath('Kane-Rework.gltf').write_text(json.dumps(E,ensure_ascii=False,separators=(',',':')))
D.joinpath('Kane-Rework.bin').write_bytes(h)
p={'source_jaw_pinned_glb_sha256':sha(raw),'new_glb_sha256':sha(D.joinpath('Kane-Rework.glb').read_bytes()),
   'exact_glint_vertices_mapped':len(ids),'maximum_mapping_error_m':float(distance.max()),'max_movement_mm':float((np.linalg.norm(latter-before,axis=1)*1000).max()),
   'only_accessors_changed':mappings,'extra_buffer_bytes':len(h)-len(B0),'existing_original_bin_exact_prefix_bytes':len(B0),'existing_portable_bin_exact_prefix_bytes':len(BIN),
   'untouched_materials_textures_yaw_morph_rig_index_and_animation_data':True,
   'notes':'Only Kane_Glint POSITION/NORMAL streams append. All original sidecar bytes before append and portable bytes before append stay bit-identical, as do other accessor declarations and every material and image. Direct native-to-runtime coordinate trace, not a renderer or performance claim.'}
(D/'orbital-byte-guard.json').write_text(json.dumps(p,indent=2))
print(json.dumps(p,indent=2))
