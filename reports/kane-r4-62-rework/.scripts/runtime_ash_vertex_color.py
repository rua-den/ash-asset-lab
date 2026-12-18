"""Carry only the validated native linear hair pigment field into the existing glTF base-color lane."""
import copy,hashlib,json,struct,sys
from pathlib import Path
from scipy.spatial import cKDTree
import numpy as np
R=Path(sys.argv[1]);W=R/'work';OUT=Path(sys.argv[2]);OUT.mkdir(parents=True,exist_ok=True)
P=W/'side-sweep-runtime-scratch'
Z=np.load(W/'ash-glaze-GoalAshSideGraphite.npz',allow_pickle=False)
V=Z['v'];C=Z['linear_rgb_factor'];assert len(V)==15166 and len(C)==15166
assert (C>0).all() and (C<=1).all()
h=lambda b:hashlib.sha256(b).hexdigest()
old=(P/'Kane-Rework.glb').read_bytes()
assert h(old)=='971cd4783b83fe8cb2e1c5128217628f69268dd9d2aac1b8ede7f48cc2f1d652'
L,=struct.unpack_from('<I',old,12)
J=json.loads(old[20:20+L]);B=old[28+L:];F=json.loads((P/'Kane-Rework.gltf').read_text());T=(P/'Kane-Rework.bin').read_bytes()
mesh=next(i for i,m in enumerate(J['meshes']) if m['name']=='Kane_Hair')
primitive=J['meshes'][mesh]['primitives']
assert len(primitive)==1 and F['meshes'][mesh]==J['meshes'][mesh]
p=primitive[0]; a=J['accessors'][p['attributes']['POSITION']];v=J['bufferViews'][a['bufferView']]
pos=np.ndarray((a['count'],3),'f4',B,v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',12),4)).copy()
old_native=pos[:,[0,2,1]].copy();old_native[:,1]*=-1
d,i=cKDTree(V).query(old_native);assert d.max()==0 and len(set(i))==15166
assert sum(m.get('material')==p.get('material') for mm in J['meshes'] for m in mm['primitives'])==1
colors=np.column_stack((C[i],np.ones(len(i),'f4')))
quantized=np.round(colors*65535.).astype('<u2'); imported=quantized.astype('f8')/65535.
assert float(abs(imported-colors).max())<8e-6
affected=(quantized[:,:3]!=65535).any(1)
sel=np.flatnonzero(np.any(np.round(C*65535.)!=65535,axis=1));assert len(sel)>1035
assert len(set(i[affected]))==len(sel)
kset={'buffers','bufferViews','accessors','meshes'}
def patch(JSON,data,id):
 g=copy.deepcopy(JSON);out=bytearray(data)
 PR=g['meshes'][mesh]['primitives'][0];assert 'COLOR_0' not in PR['attributes']
 out.extend(b'\0'*(-len(out)%4));N=len(g['bufferViews']);A=len(g['accessors'])
 u=quantized.tobytes();g['bufferViews'].append({'buffer':id,'byteOffset':len(out),'byteLength':len(u),'target':34962});out.extend(u)
 PR['attributes']['COLOR_0']=A;g['accessors'].append({'bufferView':N,'componentType':5123,'count':len(i),'type':'VEC4','normalized':True});g['buffers'][id]['byteLength']=len(out)
 assert len(out)%4==0 and out[:len(data)]==data
 assert all(JSON[k]==g[k] for k in JSON.keys()-kset)
 assert JSON['bufferViews']==g['bufferViews'][:-1] and JSON['accessors']==g['accessors'][:-1]
 def mask(L):
  Q=copy.deepcopy(L);Q['meshes'][mesh]['primitives'][0]['attributes'].pop('COLOR_0',None);return Q['meshes']
 assert mask(JSON)==mask(g)
 return g,out
a,b=patch(J,B,0);x,y=patch(F,T,1)
g=json.dumps(a,ensure_ascii=False,separators=(',',':')).encode();g+=b' '*(-len(g)%4)
glb=struct.pack('<4sIIII',b'glTF',2,28+len(g)+len(b),len(g),0x4e4f534a)+g+struct.pack('<II',len(b),0x004e4942)+b
(OUT/'Kane-Rework.glb').write_bytes(glb)
(OUT/'Kane-Rework.gltf').write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')))
(OUT/'Kane-Rework.bin').write_bytes(y)
stats=dict(source_runtime_sha256=h(old),candidate_runtime_sha256=h(glb),gltf_color_accessor=a['meshes'][mesh]['primitives'][0]['attributes']['COLOR_0'],new_runtime_color_verts=len(i),
 source_colored_native_points=len(sel),changed_runtime_colors=int(affected.sum()),max_export_quantization_error=float(abs(imported-colors).max()),unique_native_positions_verified=len(set(i)),
 append_bytes=len(y)-len(T),scope='Single additional normalized ushort RGBA per vertex on Kane_Hair. Position, normal, index, old PBR material/images, emission, weights, UV, morph and animations are exact. Same single material surface/draw. Native Cycles emission tint NOT transferred; runtime physically mirrors linear base color only.')
(OUT/'ash-color-byte-guard.json').write_text(json.dumps(stats,indent=2)+'\n')
p0=V[sel][:,[0,2,1]].copy();p0[:,2]*=-1
c0=np.round(C[sel]*65535).astype('f8')/65535.
(OUT/'ash-runtime-witness.json').write_text(json.dumps({'positions':p0.tolist(),'linear':c0.tolist(),'digest':stats},separators=(',',':')))
print(stats)
