"""Splice precisely the four evaluated native CrownRefold wisp ribbons into the current Lab asset."""
from pathlib import Path
import copy,hashlib,json,struct,sys
import numpy as np
from scipy.spatial import cKDTree

W,OUT=map(Path,sys.argv[1:3]);OUT.mkdir(parents=True,exist_ok=True)
tag=sys.argv[3] if len(sys.argv)>3 else 'CrownRefold';assert tag in ('CrownRefold','CrownFlow','CrownSweep')
A=W/'work';P=A/'selvedge-runtime-scratch';sha=lambda x:hashlib.sha256(x).hexdigest()
F=(P/'Kane-Rework.glb').read_bytes()
assert sha(F)=='8c56bde8bac8e39c3fe647f7bb1c54603d1a9a2b490a7ed9a13f5cd7cf8b9d8b'
L,=struct.unpack_from('<I',F,12);J=json.loads(F[20:20+L]);B=F[28+L:]
S=json.loads((P/'Kane-Rework.gltf').read_text());T=(P/'Kane-Rework.bin').read_bytes()
old=np.load(A/'probe-Selvedge.npz',allow_pickle=False);new=np.load(A/f'probe-{tag}.npz',allow_pickle=False)
assert set(old.files)==set(new.files)
name='20 • Loose hair'
for o in old.files:
 if o not in (name,name+'#tri'):assert np.array_equal(old[o],new[o]),o
old0=old[name];new0=new[name];K=np.flatnonzero(np.linalg.norm(new0-old0,axis=1)>.000001)
assert 200<=len(K)<=230 and len(old0)==len(new0)==4788
nt0,nt1=old[name+'#tri'],new[name+'#tri']
assert nt0.shape==nt1.shape and set(np.unique(nt0))==set(np.unique(nt1))
local_retri=np.any(nt0!=nt1,axis=-1);a=nt0[local_retri];b=nt1[local_retri]
assert (np.isin(a,K).any(1)|np.isin(b,K).any(1)).all()
MI=next(i for i,m in enumerate(J['meshes']) if m['name']=='Kane_Wisps')
assert J['meshes'][MI]==S['meshes'][MI] and len(J['meshes'][MI]['primitives'])==1
p=J['meshes'][MI]['primitives'][0]
def read(G,buf,i):
 a=G['accessors'][i];bt=G['bufferViews'][a['bufferView']]
 k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
 return np.ndarray((a['count'],k),dtype=dt,buffer=buf,offset=bt.get('byteOffset',0)+a.get('byteOffset',0),
     strides=(bt.get('byteStride',k*dt.itemsize),dt.itemsize)).copy()
def g2b(P):
 x=P[:,[0,2,1]].copy();x[:,1]*=-1;return x
def b2g(P):
 x=P[:,[0,2,1]].copy();x[:,2]*=-1;return x
tmp=read(J,B,p['attributes']['POSITION']);d,I=cKDTree(old0).query(g2b(tmp))
assert len(tmp)==len(I)==4788 and len(set(I))==4788 and d.max()==0
after=b2g(new0[I]);sel=np.isin(I,K)
assert np.array_equal(np.flatnonzero(np.linalg.norm(after-tmp,axis=1)>.000001),np.flatnonzero(sel))
tri=read(J,B,p['indices']).reshape(-1,3);assert len(tri)==9240
def unit(t):
 return t/np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1.e-14)
def smooth(t):
 u=np.cross(t[tri[:,1]]-t[tri[:,0]],t[tri[:,2]]-t[tri[:,0]])
 y=np.zeros_like(t)
 for i in range(3):np.add.at(y,tri[:,i],u)
 return unit(y)
l=smooth(tmp.astype('f8'));r=smooth(after.astype('f8'));ns=read(J,B,p['attributes']['NORMAL']).astype('f8')
k=np.cross(l,r);d0=(l*r).sum(1);assert float(d0.min())>-.92
n=unit(ns+np.cross(k,ns)+np.cross(k,np.cross(k,ns))/(1.+d0[:,None]))
untouched=np.all(l==r,axis=1);n[untouched]=ns[untouched]
changed={'POSITION':after.astype('f4'),'NORMAL':n.astype('f4')}
def add(G,src,bufid):
 L=copy.deepcopy(G);out=bytearray(src);ids={}
 for key,V in changed.items():
  i=p['attributes'][key];u=L['accessors'][i]
  if 'min' in u:u['min']=V.min(0).tolist();u['max']=V.max(0).tolist()
  u['bufferView']=len(L['bufferViews']);u.pop('byteOffset',None)
  out.extend(b'\0'*(-len(out)%4))
  v=V.tobytes();L['bufferViews'].append({'buffer':bufid,'byteLength':len(v),'byteOffset':len(out),'target':34962})
  out.extend(v);ids[key]=i
 assert out[:len(src)]==src and len(out)-len(src)==4788*3*4*2
 L['buffers'][bufid]['byteLength']=len(out)
 assert all(L[k]==G[k] for k in G.keys()-{'buffers','accessors','bufferViews'})
 assert L['bufferViews'][:len(G['bufferViews'])]==G['bufferViews']
 assert all(u==v for i,(u,v) in enumerate(zip(L['accessors'],G['accessors'])) if i not in ids.values())
 return L,out,ids
GG,BB,ids=add(J,B,0);SS,TT,ids2=add(S,T,1);assert ids==ids2
U=json.dumps(GG,separators=(',',':'),ensure_ascii=False).encode();U+=b' '*(-len(U)%4)
out=struct.pack('<4sIIII',b'glTF',2,28+len(U)+len(BB),len(U),0x4e4f534a)+U+struct.pack('<II',len(BB),0x004e4942)+BB
OUT.joinpath('Kane-Rework.glb').write_bytes(out);OUT.joinpath('Kane-Rework.gltf').write_text(json.dumps(SS,separators=(',',':'),ensure_ascii=False));OUT.joinpath('Kane-Rework.bin').write_bytes(TT)
meta=dict(native_stage=tag,preserve_all_old_bytes_and_other_accessors=True,scope='Only Kane_Wisps positions and resultant normals; all old node/skins, Oath scarf, shape keys, morphs, animations and material textures exact.',
 old_runtime_sha256=sha(F),new_runtime_sha256=sha(out),changed_native_vertices=len(K),native_one_to_one_exact=len(I),
 witness_position_error_m=0.,append_bytes=len(TT)-len(T),preserved_bin_prefix_bytes=len(T),changed_accessors=ids,blender_implicit_diagonal_change_count=int(local_retri.sum()),runtime_original_indices_exact=True,exact_git_gallery_parent='ef2acf1cedb8eaed054995f49125e6fd1bdb7574')
OUT.joinpath('crown-byte-guard.json').write_text(json.dumps(meta,indent=2)+'\n')
OUT.joinpath('crown-positions.json').write_text(json.dumps(dict(positions=after[sel].tolist(),unchanged_original_triangle_count=len(tri)),separators=(',',':')))
print(meta)
