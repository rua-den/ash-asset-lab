"""Build verified native rework GLB from the source packed R4 and real Blender checkpoint.
Call via python runtime.py WORK_DIR CANONICAL_GLB GODOT_DIR. Uses scipy, numpy, Pillow, C99.
Creates small branch sidecars referencing original bytes plus self-contained binary for portable delivery.
"""
import os,sys,struct,json,hashlib,copy,ctypes,subprocess,io
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image
from scipy import ndimage
root=Path(sys.argv[1]).resolve();source=Path(sys.argv[2]).resolve();out=Path(sys.argv[3]).resolve();out.mkdir(parents=True,exist_ok=True);cores=Path(__file__).resolve().parent
work=root/'work';b0=np.load(work/'mesh-baseline.npz');b1=np.load(work/'mesh-rework.npz')
raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='2b51898f599e32e17302d5244a4fb0d0d92532d30dfdc4aaedac82b634ff6d68'
L=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+L]);bin0=raw[28+L:];extra=bytearray();summary={'original_sha256':hashlib.sha256(raw).hexdigest(),'meshes':{},'uv_atlas':{},'preserved_skin_morph_animation_buffers':True}
def align(v):v.extend(b'\0'*(-len(v)%4))
def ac(i):
 a=j['accessors'][i];b=j['bufferViews'][a['bufferView']];n={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[a['type']];dt={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];sz=np.dtype(dt).itemsize
 return np.ndarray((a['count'],n),dtype=dt,buffer=bin0,offset=b.get('byteOffset',0)+a.get('byteOffset',0),strides=(b.get('byteStride',n*sz),sz)).copy()
def adddata(buf,target=None):
 align(extra);o=len(extra);extra.extend(buf);bv={'buffer':1,'byteOffset':o,'byteLength':len(buf)}
 if target:bv['target']=target
 j['bufferViews'].append(bv);return len(j['bufferViews'])-1
def putac(i,a):
 field=j['accessors'][i];field['bufferView']=adddata(np.asarray(a,dtype='<f4').tobytes(),34962);field.pop('byteOffset',None)
 if 'min'in field:field['min']=a.min(0).tolist();field['max']=a.max(0).tolist()
def norm(a):
 l=(a*a).sum(1)**.5;return a/np.maximum(l[:,None],1e-14)
def triangle_normal(pos,ix):
 v=np.cross(pos[ix[:,1]]-pos[ix[:,0]],pos[ix[:,2]]-pos[ix[:,0]]);acc=np.zeros(pos.shape,dtype=float)
 for k in range(3):np.add.at(acc,ix[:,k],v)
 return norm(acc)
def rotate(n,a,b):
 ax=np.cross(a,b);dot=np.clip((a*b).sum(1),-1,1);ok=dot>-.999
 r=n.copy();r[ok]=n[ok]+np.cross(ax[ok],n[ok])+np.cross(ax[ok],np.cross(ax[ok],n[ok]))/(1+dot[ok,None]);return norm(r).astype('f4')
# Compile only local, included raster source.
so=work/'paint.so';subprocess.run(['cc','-O3','-shared','-fPIC',str(cores/'render_atlas.c'),'-lm','-o',str(so)],check=True)
dll=ctypes.CDLL(str(so));dll.raster.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*9+[ctypes.c_int]*2+[ctypes.c_float];dll.raster.restype=None
dll.add_linear_colour.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*5+[ctypes.c_float]*3
dll.add_linear_colour.restype=None

pal_path=work/"goal-pbr.json"; palette=json.loads(pal_path.read_text()) if pal_path.exists() else {}; summary["goal_materials"]=palette
refs=[np.asarray(Image.open(root/('goal/Kane-R3-Head-'+k+'.png')).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS),dtype='u1') for k in ('Front','Side')]
def bc(a):return a.ctypes.data_as(ctypes.c_void_p)
textures={}
native={'Kane_Face':16,'Kane_Brows':19,'Kane_Hair':17,'Kane_Strands':18,'Kane_Wisps':20}
for m in j['meshes']:
 ids=[k for k in b0.files if '@'not in k and (int(k[:2])==native[m['name']] if m['name'] in native else int(k[:2]) not in [1,16,17,18,19,20])]
 old=np.concatenate([b0[k] for k in ids]);new=np.concatenate([b1[k] for k in ids]);tree=cKDTree(old);errs=[];changed=0;ct=0
 for p in m['primitives']:
  at=p['attributes'];pos=ac(at['POSITION']);bl=pos[:,[0,2,1]].copy();bl[:,1]*=-1;dis,ind=tree.query(bl);errs.append(float(dis.max()))
  if dis.max()>2e-5:raise ValueError((m['name'],dis.max()))
  after=new[ind].copy();after=after[:,[0,2,1]].copy();after[:,2]*=-1;d=(after-pos);changed+=int(np.count_nonzero(np.linalg.norm(d,axis=1)>.0001));ct+=len(d)
  tri=ac(p['indices']).astype('i4').reshape(-1,3);n=ac(at['NORMAL']);mat=j['materials'][p['material']]
  if np.max(np.abs(d))>.00004:
   nn=rotate(n.astype(float),triangle_normal(pos,tri),triangle_normal(after,tri));putac(at['NORMAL'],nn);putac(at['POSITION'],after)
  if mat['name'] not in ['Kane_Skin','Kane_Ash']:continue
  uv=ac(at['TEXCOORD_0']).astype('f4');ix=j['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'];image=j['images'][ix];bv=j['bufferViews'][image['bufferView']];a=bv.get('byteOffset',0);img=np.asarray(Image.open(io.BytesIO(bin0[a:a+bv['byteLength']])).convert('RGB')).copy(order='C');h,w=img.shape[:2];mask=np.zeros((h,w),'u1');tag=ids[0];keys=(['RW.Front.w','RW.Side.w'] if mat['name']=='Kane_Skin' else ['RW.Hair.F','RW.Hair.S'])
  fw=np.ascontiguousarray(b1[tag+'@'+keys[0]][ind],'f4');sw=np.ascontiguousarray(b1[tag+'@'+keys[1]][ind],'f4');coords=np.ascontiguousarray(new[ind],'f4')
  dll.raster(len(tri),w,h,*[bc(q) for q in (uv,coords,fw,sw,tri,img,mask,refs[0],refs[1])],1024,1024,.80 if mat['name']=='Kane_Skin' else .82)
  rear_key=tag+'@RW.Hair.Back'
  if rear_key in b1.files:
   # Dorsal brush comes from the supplied OWNER Body-Back head crop, not an inferred view.
   back=np.ascontiguousarray(np.asarray(Image.open(work/'Owner-Back-Pigment.png').convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)),dtype='u1')
   rear=np.ascontiguousarray(b1[rear_key][ind],'f4');zero=np.zeros_like(rear);rpos=coords.copy();rpos[:,0]=.002-rpos[:,0];r_mask=np.zeros_like(mask)
   dll.raster(len(tri),w,h,*[bc(q) for q in (uv,rpos,rear,zero,tri,img,r_mask,back,back)],1024,1024,.91)
   mask=np.maximum(mask,r_mask);summary['owner_rear_pigment_texels']=int(r_mask.sum())
  def lateral_ref_pass(srcimg,weights,stat):
   sw2=np.ascontiguousarray(weights[ind],dtype='f4');fw2=np.zeros_like(sw2);m2=np.zeros_like(mask)
   if isinstance(srcimg,str): image2=np.ascontiguousarray(np.asarray(Image.open(work/srcimg).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)),dtype='u1')
   else:image2=srcimg
   dll.raster(len(tri),w,h,*[bc(q) for q in (uv,coords,fw2,sw2,tri,img,m2,image2,image2)],1024,1024,1.)
   np.maximum(mask,m2,out=mask);summary[stat]=int(m2.sum())
  if tag+'@RW.Temple.Clean' in b1.files:
   lateral_ref_pass('Owner-Temples-Clean.png',b1[tag+'@RW.Temple.Clean'],'clean_skull_texels')
   lateral_ref_pass(refs[1],b1[tag+'@RW.Ear.Exclusive'],'real_ear_texels')
  if tag+'@RW.Hair.SideClean' in b1.files:lateral_ref_pass('Owner-Side-HairPigment.png',b1[tag+'@RW.Hair.SideClean'],'protected_side_hair_texels')
  sil=tag+'@RW.GoalSilver'
  if sil in b1.files and mat['name']=='Kane_Ash':
   ww=np.ascontiguousarray(b1[sil][ind]*.26,'f4');zz=np.zeros_like(ww);silvermask=np.zeros_like(mask)
   # Original silver forelock vertex group only, no projection of a second or mirrored lock.
   donor=np.empty((1024,1024,3),'u1');donor[:]=[147,156,170]
   dll.raster(len(tri),w,h,*[bc(q) for q in (uv,coords,ww,zz,tri,img,silvermask,donor,donor)],1024,1024,1.)
   np.maximum(mask,silvermask,out=mask);summary['silver_forelock_atlas_texels']=int(silvermask.sum())
  under=tag+'@RW.NapeLustre'
  if under in b1.files and m['name']=='Kane_Hair':
   # Actual support of the native cap-only attribute, matching the Blender albedo operation.
   weights=np.ascontiguousarray(b1[under][ind],'f4');nr=np.zeros_like(mask)
   dll.add_linear_colour(len(tri),w,h,*[bc(q) for q in (uv,weights,tri,img,nr)],.026,.0225,.0247)
   np.maximum(mask,nr,out=mask);summary['nape_lustre_albedo_texels']=int(nr.sum())
  # Guard only two-texel border outside changed UV regions.
  dist,xy=ndimage.distance_transform_edt(~mask.astype(bool),return_indices=True);ed=(dist>0)&(dist<=1.5);img[ed]=img[xy[0][ed],xy[1][ed]]
  dest=out/('RW-'+image['name']+'.jpg');Image.fromarray(img).save(dest,quality=94,subsampling=0,optimize=True);textures[ix]=(dest.name,dest.read_bytes());image['mimeType']='image/jpeg'
  summary['uv_atlas'][image['name']]={'width':w,'height':h,'reglazed_texels':int(mask.sum()),'format':'JPEG 4:4:4 q94'}
  mat['pbrMetallicRoughness']['roughnessFactor']=.60 if mat['name']=='Kane_Skin' else .515
 summary['meshes'][m['name']]={'exported_verts':ct,'moved_gt_0.1mm':changed,'max_mapping_error_m':max(errs)}
# Bone, morph, action and texture buffers remain byte-identical except the two authored UV atlases.
# Apply the separate Goal look coefficients as PBR values, not lights or environment changes.
for material in j['materials']:
 rec=palette.get(material['name'])
 if rec:
  pbr=material['pbrMetallicRoughness'];orig=pbr.get('baseColorFactor',[1,1,1,1]);pbr['baseColorFactor']=[max(0.,min(1.,orig[k]*rec['factor'][k])) for k in range(3)]+[orig[-1]]
  pbr['roughnessFactor']=rec['roughness']
# Optional portable output links every original unchanged byte, with changed surfaces in the extension section.
j['buffers'].append({'byteLength':len(extra)});src_extra=copy.deepcopy(j);ext=copy.deepcopy(j)
ext['buffers'][0].update(uri=source.name,byteLength=len(raw));ext['buffers'][1]['uri']='Kane-Rework.bin'
for v in ext['bufferViews']:
 if v['buffer']==0:v['byteOffset']=v.get('byteOffset',0)+28+L
for k,(name,b) in textures.items():ext['images'][k]={'name':ext['images'][k]['name'],'uri':name,'mimeType':'image/jpeg'}
(out/'Kane-Rework.gltf').write_text(json.dumps(ext,ensure_ascii=False,separators=(',',':')),encoding='utf8');(out/'Kane-Rework.bin').write_bytes(extra)
full=bytearray(bin0);align(full);base=len(full);full.extend(extra);j=src_extra
for v in j['bufferViews']:
 if v['buffer']==1:v['buffer']=0;v['byteOffset']+=base
for k,(name,b) in textures.items():
 align(full);j['bufferViews'].append({'buffer':0,'byteOffset':len(full),'byteLength':len(b)});full.extend(b);j['images'][k]={'name':j['images'][k]['name'],'bufferView':len(j['bufferViews'])-1,'mimeType':'image/jpeg'}
align(full);j['buffers']=[{'byteLength':len(full)}];js=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode('utf8');js+=b' '*(-len(js)%4);f=struct.pack('<4sII',b'glTF',2,28+len(js)+len(full))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(full),b'BIN\0')+full
dest=root/'delivery/Kane-Rework.glb';dest.write_bytes(f);summary.update(glb_sha256=hashlib.sha256(f).hexdigest(),glb_bytes=len(f),branch_data_bytes=len(extra),notes='PBR approximation; Cycles light and procedural BRDF responses cannot be identical in real time. Original morph, skin and animation buffer views are not overwritten.');(work/'runtime-qa.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
