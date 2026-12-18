"""Verify unchanged original runtime skin, animation and expression buffer bytes."""
import sys,struct,json,hashlib
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);old=Path(sys.argv[2]);new=Path(sys.argv[3])
def dec(p):
 raw=p.read_bytes();L=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+L]);return raw,j,raw[28+L:]
O,oo,a=dec(old);N,nn,b=dec(new)
def data(J,blob,idx):
 x=J['accessors'][idx];v=J['bufferViews'][x['bufferView']];dtype={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[x['componentType']]
 sy={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT2':4,'MAT3':9,'MAT4':16}[x['type']];el=np.dtype(dtype).itemsize
 assert not x.get('sparse')
 A=np.ndarray((x['count'],sy),dtype=dtype,buffer=blob,offset=v.get('byteOffset',0)+x.get('byteOffset',0),strides=(v.get('byteStride',el*sy),el))
 return A.tobytes()
def eq(u,v,area):assert data(oo,a,u)==data(nn,b,v),area
assert len(oo['animations'])==len(nn['animations'])==45 and oo['nodes']==nn['nodes'] and len(oo['skins'])==len(nn['skins'])
AN=JJ=SW=MM=IND=TRI=changed=0
for y,z in zip(oo['animations'],nn['animations']):
 assert y['name']==z['name'] and y['channels']==z['channels'] and len(y['samplers'])==len(z['samplers'])
 for s,t in zip(y['samplers'],z['samplers']):
  assert s.get('interpolation')==t.get('interpolation')
  for k in ('input','output'):eq(s[k],t[k],'animation');AN+=1
for x,y in zip(oo['skins'],nn['skins']):
 assert x['joints']==y['joints']
 eq(x['inverseBindMatrices'],y['inverseBindMatrices'],'bind matrix');JJ+=len(y['joints'])
for m,n in zip(oo['meshes'],nn['meshes']):
 assert m['name']==n['name'] and len(m['primitives'])==len(n['primitives'])
 for p,q in zip(m['primitives'],n['primitives']):
  eq(p['indices'],q['indices'],'indices');TRI+=nn['accessors'][q['indices']]['count']//3;IND+=1
  at=p['attributes'];bt=q['attributes']
  for k in ('JOINTS_0','WEIGHTS_0'):
   if k in at: eq(at[k],bt[k],k);SW+=1
  if data(oo,a,at['POSITION'])!=data(nn,b,bt['POSITION']):changed+=1
  A=p.get('targets',[]);B=q.get('targets',[]);assert len(A)==len(B)
  for u,v in zip(A,B):
   assert u.keys()==v.keys()
   for k in u:eq(u[k],v[k],'morph surface');MM+=1
d={'source_sha256':hashlib.sha256(O).hexdigest(),'runtime_sha256':hashlib.sha256(N).hexdigest(),'untouched_animation_sampler_buffers':AN,'untouched_joint_matrix_count':JJ,'untouched_skin_accessor_count':SW,'untouched_index_accessor_count':IND,'untouched_morph_accessor_count':MM,'triangle_count':TRI,'primitive_position_buffers_changed':changed}
assert TRI==180666
if len(sys.argv)>4 and sys.argv[4]=="albedo-only": assert changed==0,(changed, "unexpected moving surfaces in an albedo-only patch")
else: assert changed>0
(root/'work/runtime-binary-parity.json').write_text(json.dumps(d,indent=2)+'\n');print(d)
