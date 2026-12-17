"""Repackage one exact live-MCP-authored face diffuse PNG onto R21.

Does not open or edit any modeled mesh. Requires the same-source
Blender MCP native control for unchanged geometry/attribute proof.
"""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'kagari_r21'))
import marked_transfer as r
R21='cea5dfcf3879be76942a227b727bec6e9966763138ae22843ae68496c2350134'
C0='03b65e33331933ec8d088bfb3a40db0c0228fb10bef618b9fd17c853bcceb8ba'
EDITABLE={'baseColorTexture':26,'normalTexture':25,'metallicRoughnessTexture':40}
def semantic(doc,raw,p):
    d=deepcopy(doc['materials'][p['material']])
    data={}
    for k,v in (('normalTexture',d),('baseColorTexture',d['pbrMetallicRoughness']),
                ('metallicRoughnessTexture',d['pbrMetallicRoughness'])):
        tx=doc['textures'][v[k].pop('index')]
        assert set(tx)<={'sampler','source','name'}
        pic=doc['images'][tx['source']]
        v[k]['sampler']=doc['samplers'][tx['sampler']]
        data[k]=(tx['source'],r.chunk(doc,raw,pic['bufferView']))
        assert pic['mimeType']=='image/png'
    return d,data

def image_scope(packets,base,fx,X):
    # Choose the actual face footprint and mask out all other sampled atlas
    # triangles with a three-pixel outward guard. No broad rectangular bypass.
    from PIL import ImageDraw,ImageFilter
    uv=X['TEXCOORD_0']*2048.
    pos=X['POSITION']
    visible=Image.new('1',(2048,2048)); block=Image.new('1',(2048,2048))
    D,B=ImageDraw.Draw(visible),ImageDraw.Draw(block)
    for t in fx:
        x,z,f=pos[t].T
        face=all(abs(x)<.080) and all(z>1.515) and all(f>.010)
        target=D if face else B
        target.polygon([tuple(c)for c in uv[t]],fill=1)
    guard=np.asarray(visible,dtype=bool)&~np.asarray(block.filter(ImageFilter.MaxFilter(7)),dtype=bool)
    edits={}; receipts={}
    def rgba(payload):
        with Image.open(BytesIO(payload)) as im:
            assert im.format=='PNG' and im.size==(2048,2048)
            return np.array(im.convert('RGBA'))
    for k,(slot,A) in base.items():
        assert slot==EDITABLE[k]
        _,Q=packets[k]
        if A==Q:continue
        old,now=rgba(A),rgba(Q)
        assert np.array_equal(old[:,:,3],now[:,:,3]),(k,'alpha')
        delta=np.any(old[:,:,:3]!=now[:,:,:3],axis=-1)
        assert 0<int(delta.sum())<290000,(k,'changed region too broad',int(delta.sum()))
        extra=int((delta&~guard).sum());assert extra==0,(k,'protected UV footprint changed',extra)
        y,x=np.where(delta)
        edits[slot]=Q
        receipts[k]={'pixels':int(delta.sum()),'bounds_uv0':[int(x.min()),int(y.min()),int(x.max()),int(y.max())],
                     'picture_sha256':sha256(Q).hexdigest(),'protected_pixels_changed':0}
    return edits,receipts


def read(path):
    d,B,h=r.read(Path(path))
    p,=r.part(d)
    return d,B,h,p

def verify_mesh_control(N,n,C,c):
    # Another Blender export may assign new material or image index values;
    # every actual brush-free geometry stream, surface attribute and complete
    # rig must be exactly equal to the native control. Only image data can
    # differ here, and the packer never takes native transforms or meshes.
    assert len(C['meshes'])==len(N['meshes'])==22 and not C.get('animations') and not N.get('animations')
    for nm in ('skin','weights','matrix','translation','rotation','scale','children'):
        assert [(v['name'],v.get(nm))for v in N['nodes']]==[(v['name'],v.get(nm))for v in C['nodes']]
    assert N['skins']==C['skins']
    for before,after in zip(C['meshes'],N['meshes']):
        assert before.keys()==after.keys() and len(before['primitives'])==len(after['primitives'])
        for old,new in zip(before['primitives'],after['primitives']):
            assert old['attributes'].keys()==new['attributes'].keys()
            assert old.get('mode',4)==new.get('mode',4)==4
            pairs=[(old['indices'],new['indices'])]
            pairs.extend((old['attributes'][k],new['attributes'][k])for k in old['attributes'])
            for x,y in zip(old.get('targets',[]),new.get('targets',[]),strict=True):
                assert x.keys()==y.keys()
                pairs.extend((x[k],y[k])for k in x)
            for x,y in pairs:
                def access(doc,raw,k):
                    a=deepcopy(doc['accessors'][k])
                    streams=[]
                    spec=[a]
                    if 'sparse' in a:spec.extend(a['sparse'][t]for t in ('indices','values'))
                    for v in spec:
                        if 'bufferView' in v:
                            streams.append(r.chunk(doc,raw,v.pop('bufferView')))
                    return a,streams
                assert access(C,c,x)==access(N,n,y)

def transfer(source,control,native,dest):
    assert not dest.exists()
    d,D,h,p=read(source)
    C,c,H,q=read(control)
    N,n,hn,j=read(native)
    assert h==R21 and H==C0
    M0,V0=semantic(d,D,p)
    M1,V1=semantic(C,c,q)
    M2,V2=semantic(N,n,j)
    assert M0==M1==M2,'Face material factors or sampling changed'
    assert all(V0[k][1]==V1[k][1]for k in V0),'Control differs from R21 portrait payload'
    verify_mesh_control(N,n,C,c)
    fx,X,wx=r.gltf_rows(d,D,p)
    updates,scope=image_scope(V2,V0,fx,X)
    assert set(updates)=={26} and len(d['images'])==41
    idx=d['images'][26]['bufferView']
    assert idx>=11605
    G=deepcopy(d);B=bytearray(D[:r.CUT])
    assert d['bufferViews'][11605]['byteOffset']==r.CUT
    for key in range(11605,len(G['bufferViews'])):
        B.extend(bytes(-len(B)%4))
        raw=updates[26] if key==idx else r.chunk(d,D,key)
        v=G['bufferViews'][key];v['byteOffset']=len(B);v['byteLength']=len(raw)
        B.extend(raw)
    r.dump(dest,G,B)
    S,T,digest=r.read(dest)
    assert T[:r.CUT]==D[:r.CUT]
    for k in S:
        if k not in ('bufferViews','buffers'):assert S[k]==d[k],k
    exact=[k for k in range(len(d['bufferViews']))if r.chunk(S,T,k)!=r.chunk(d,D,k)]
    assert exact==[idx],exact
    w={'source':h,'native':hn,'packed':digest,'scope':scope,'changed_raw_buffer_views':exact,
       'geometry_rig_uv_actions_other_images_exact':True,'texture_slots':len(d['images'])}
    dest.with_suffix('.pack-receipt.json').write_text(json.dumps(w,indent=2)+'\n')
    print('R25 FACE DIFFUSE ONLY',digest,scope['baseColorTexture']['pixels'],'pixels')

if __name__=='__main__':
    assert __debug__ and len(sys.argv)==5
    transfer(*sys.argv[1:4],Path(sys.argv[4]))
