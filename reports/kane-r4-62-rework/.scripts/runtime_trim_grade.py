"""Transfer just four approved body trim material factors to the unchanged native rig runtime."""
from pathlib import Path
import copy,hashlib,io,json,math,struct,sys
import numpy as np
from PIL import Image
root=Path(sys.argv[1]);stage=sys.argv[2];old=Path(sys.argv[3]);side=Path(sys.argv[4]);dest=Path(sys.argv[5]);dest.mkdir(parents=True,exist_ok=True)
M=json.loads((root/'work'/('stage-'+stage+'.json')).read_text())['native_nodes']
names={'Kane_Gilt':'Gilt','Kane_Light_gold':'Light gold','Kane_Bronze':'Bronze','Kane_Edge':'Edge'}
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=old.read_bytes();magic,vers,sz,L,t=struct.unpack_from('<4sIIII',raw)
assert magic==b'glTF' and vers==2 and sz==len(raw) and t==0x4e4f534a
j=json.loads(raw[20:20+L]);o=copy.deepcopy(j);bl=raw[28+L:];size0=len(bl)
assert len(bl)==struct.unpack_from('<I',raw,20+L)[0] and bl
assert 'Kane_Blackened_Plate' in [m['name'] for m in j['meshes']] and not any('Helm' in m['name'] for m in j['meshes'])
B=bytearray(bl);changes={};png_data=None;gilt=None
for num,m in enumerate(j['materials']):
 k=m['name']
 if k not in names:continue
 p=m['pbrMetallicRoughness'];pr=copy.deepcopy(p);g=M['Kane • '+names[k]]
 target=[float(a*b) for a,b in zip(p['baseColorFactor'][:3],g['multiplier'])]
 clipped=[min(1.,v) for v in target]
 p['baseColorFactor']=clipped+[p['baseColorFactor'][3]]
 p['roughnessFactor']=max(0.,min(1.,p['roughnessFactor']+g['roughness_delta']))
 changes[k]={'before':pr,'after':copy.deepcopy(p),'actual_body_only':True}
 extra=[t/q if q else 1. for t,q in zip(target,clipped)]
 if any(x>1. for x in extra):
  assert k=='Kane_Gilt'
  tx=p['baseColorTexture']['index'];i=j['textures'][tx]['source'];im=j['images'][i];v=j['bufferViews'][im['bufferView']]
  assert len([t for t in j['textures'] if t.get('source')==i])==1 # never change shared skin or unrelated materials
  original=bl[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
  png=Image.open(io.BytesIO(original)).convert('RGB');A=np.asarray(png).astype('f4')/255.
  Lin=np.where(A<=.04045,A/12.92,((A+.055)/1.055)**2.4)
  X=np.clip(Lin*np.asarray(extra),0,1);C=np.where(X<=.0031308,12.92*X,1.055*(X**(1/2.4))-.055)
  out=io.BytesIO();Image.fromarray(np.rint(C*255).astype('u1'),'RGB').save(out,format='PNG',optimize=True)
  png_data=out.getvalue();assert 127<len(png_data)<6_500_000
  while len(B)%4:B.append(0)
  nv=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':len(png_data)})
  j['images'][i]=dict(im,bufferView=nv)
  B.extend(png_data);gilt=(i,tx)
  changes[k]['only_albedo_srgb_gain']={'delta_linear_for_gilt_texture':extra,'original_atlas_sha256':sha(original),'adjusted_atlas_sha256':sha(png_data),'dimensions':list(png.size)}
while len(B)%4:B.append(0)
j['buffers'][0]['byteLength']=len(B)
h=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();h+=b' '*(-len(h)%4)
new=struct.pack('<4sIIII',b'glTF',2,12+8+len(h)+8+len(B),len(h),0x4e4f534a)+h+struct.pack('<II',len(B),0x004e4942)+B
assert bytes(B[:size0])==bl
assert all(o[k]==j[k] for k in set(j)-{'materials','images','bufferViews','buffers'})
assert all(a==b for a,b in zip(o['bufferViews'],j['bufferViews']))
assert set(changes)==set(names)
(dest/'Kane-Rework.glb').write_bytes(new)
x=json.loads(side.read_text());backup=copy.deepcopy(x)
assert [k['name'] for k in x['materials']]==[k['name'] for k in o['materials']]
x['materials']=j['materials']
if gilt is not None:
 i,tx=gilt;bk=x['images'][i];x['images'][i]={k:v for k,v in bk.items() if k!='bufferView'}
 x['images'][i]['uri']='RW-KaneArmorGilt.png'
 (dest/'RW-KaneArmorGilt.png').write_bytes(png_data)
assert all(x[k]==backup[k] for k in set(x)-{'materials','images'})
(dest/'Kane-Rework.gltf').write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')))
r={'prior_glb':sha(raw),'trim_glb':sha(new),'unchanged_original_runtime_BIN_prefix_bytes':size0,'unchanged_accessors':len(j['accessors']),'changes':changes,'geometry':'No position, normal, UV, index, joint, animation, inverse bind or facial morph changes. The Vesper helm is a separate unchanged asset. Only a new locally color graded Gilt PNG plus four material values.', 'gltf_sha256':sha((dest/'Kane-Rework.gltf').read_bytes())}
(root/'work'/f'runtime-{stage}-materials.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
