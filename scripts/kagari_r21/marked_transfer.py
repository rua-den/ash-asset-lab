"""Append an authored neutral mouth patch to the exact R19 runtime.

Native Blender proof has an exterior primitive plus a *temporary* marked
new mouth primitive with identical shading. The packer preserves the
original face draw/material and all exterior/rig bytes, dropping only
a reviewed set of old triangle IDs. It never creates artwork, topology
or deformations. Produce a replay-tested asset from exact selected bytes.
"""
from collections import Counter, defaultdict
from copy import deepcopy
from itertools import product
from hashlib import sha256
from pathlib import Path
import argparse
import json
import struct
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_r7'))
from lock import CUT, dense, dump, max_delta, read, values, weight_names

R19='8c9cd725af1ac41b6edcef10c45b368713710253c8e9d05358fe93e7a924921e'
MARK='KGR_R21_Mouth_Patch_Proof'
ATTR={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0',*(f'TEXCOORD_{i}'for i in range(5)),*(f'COLOR_{i}'for i in range(3))}
COMP={5121:'B',5123:'H',5125:'I',5126:'f'}
LANE={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}


def part(doc):
    node,=[n for n in doc['nodes'] if n.get('name')=='Superhero_Female' and 'mesh' in n]
    assert node['skin']==0
    mesh=doc['meshes'][node['mesh']]
    assert 'weights' not in mesh
    return mesh['primitives']


def chunk(doc, raw, key):
    v=doc['bufferViews'][key]
    start=v['byteOffset']
    return raw[start:start+v['byteLength']]


def gltf_rows(doc, raw, p):
    a=p['attributes'];assert a.keys()==ATTR and not p.get('targets') and p.get('mode',4)==4
    ids=np.asarray(values(doc,raw,p['indices']),dtype=int).reshape(-1,3)
    data={k:np.asarray(values(doc,raw,j)) for k,j in a.items()}
    j=[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    assert len(j)==len(set(j))==65
    weights=weight_names(doc,raw,a,j)
    assert ids.max()<len(data['POSITION'])
    return ids,data,weights


def key(t):
    i,j,k=map(int,t)
    return min((i,j,k),(j,k,i),(k,i,j))


def make_links(source, keep, exterior):
    fa,a,w=source
    fb,b,v=exterior
    i0=np.unique(fa[keep])
    i1=np.unique(fb)
    space=defaultdict(list)
    def bucket(row):
        return tuple(np.rint(row*1000.).astype(int))
    for i in i0:
        space[bucket(a['POSITION'][i])].append(i)
    lookup={}
    for j in i1:
        P=b['POSITION'][j];U=b['TEXCOORD_0'][j];N=b['NORMAL'][j]
        coords=bucket(P)
        options=[i for d in product((-1,0,1),repeat=3)
                 for i in space.get(tuple(c+x for c,x in zip(coords,d)),())]
        eligible=[]
        for i in options:
            old,new=w[i],v[j]
            if [k for k,u in old]!=[k for k,u in new]:
                continue
            if max(abs(x-y) for (k,x),(l,y) in zip(old,new))>1.5e-5:
                continue
            dp=float(np.linalg.norm(P-a['POSITION'][i]))
            du=float(np.max(abs(U-a['TEXCOORD_0'][i])))
            dn=float(np.linalg.norm(N-a['NORMAL'][i]))
            if dp<2.5e-6 and du<9.e-7 and dn<.009:
                eligible.append((dp+du+dn,int(i)))
        assert eligible,('Exterior vertex was edited or export attributes lost',int(j),P.tolist(),U.tolist())
        lookup[int(j)]=min(eligible)[1]
    target=Counter(key(t) for t in fa[keep])
    trial=Counter(key(tuple(lookup[q] for q in t)) for t in fb)
    assert target==trial,(len(target-trial),len(trial-target))
    return lookup


def edges(surface, pts):
    bb=np.rint(pts*1e7).astype(int)
    count=Counter()
    for i,j,k in surface:
        for a,b in ((i,j),(j,k),(k,i)):
            q,r=tuple(bb[a]),tuple(bb[b])
            assert q!=r
            count[tuple(sorted((q,r)))]+=1
    return count


def boundary(count):
    e={x for x,k in count.items()if k==1}
    links=defaultdict(list)
    for a,b in e:
        links[a].append(b);links[b].append(a)
    assert len(links)==len(e) and all(len(i)==2 for i in links.values())
    u=min(links)
    order=[u, min(links[u])]
    while (n:=next(iter(set(links[order[-1]])-{order[-2]})))!=u:
        assert n not in order
        order.append(n)
    assert len(order)==len(e)
    return e,order


def convert(v, a, b):
    assert a['type']==b['type']
    fmt=lambda j:1. if j['componentType']==5126 else {5121:255.,5123:65535.}[j['componentType']]
    if a['componentType']!=5126:assert a.get('normalized',False)
    if b['componentType']!=5126:assert b.get('normalized',False)
    f=fmt(b)/fmt(a)
    if b['componentType']==5126:return [float(w)*f for w in v]
    return [int(round(float(w)*f))for w in v]


def run(base, native, mask, dest):
    assert not dest.exists()
    source,S,h=read(base)
    candidate,C,sha=read(native)
    assert h==R19
    assert len(source['meshes'])==len(candidate['meshes'])==22 and not candidate.get('animations')
    src,=part(source)
    vis,patch=None,None
    for q in part(candidate):
        if candidate['materials'][q['material']]['name']==MARK:
            assert patch is None
            patch=q
        else:
            assert vis is None
            vis=q
    assert vis is not None and patch is not None
    def semantic(doc,raw,p):
        witness={}
        def visit(o):
            if not isinstance(o,dict):
                return o
            d={}
            for k,v in o.items():
                if k.endswith('Texture') and isinstance(v,dict):
                    info=dict(v);t=doc['textures'][info.pop('index')]
                    pic=doc['images'][t['source']]
                    sample=doc['samplers'][t['sampler']] if 'sampler' in t else {}
                    assert set(t)<={'sampler','source','name'}
                    payload=chunk(doc,raw,pic['bufferView'])
                    witness[k]=(pic['bufferView'],payload)
                    check=sha256(payload).hexdigest()
                    d[k]=(info,sample,pic['mimeType'],check)
                else:
                    d[k]=visit(v)
            return d
        material=dict(doc['materials'][p['material']])
        name=material.pop('name')
        return name,visit(material),witness
    mat0,base_mat,old_images=semantic(source,S,src)
    mat1,old_mat,app_images=semantic(candidate,C,vis)
    mat2,new_mat,new_images=semantic(candidate,C,patch)
    assert mat0==mat1 and mat2==MARK and base_mat==old_mat==new_mat, 'Temporary marker changed rendered surface'
    assert set(old_images)==set(app_images)==set(new_images)
    assert all(app_images[k][1]==new_images[k][1] for k in app_images), 'Marker altered shaders'
    a,b=(doc['skins'][0]for doc in (source,candidate))
    j=[source['nodes'][i]['name']for i in a['joints']]
    k=[candidate['nodes'][i]['name']for i in b['joints']]
    assert len(j)==len(k)==65 and set(j)==set(k)
    old=dense(source,S,a['inverseBindMatrices'],'MAT4')
    new=dense(candidate,C,b['inverseBindMatrices'],'MAT4')
    assert max_delta(old,[new[k.index(n)]for n in j])<2.e-5
    source_rows=gltf_rows(source,S,src)
    old_face,X,oldw=source_rows
    _,Y,neww=gltf_rows(candidate,C,vis)
    new_face,Z,patchw=gltf_rows(candidate,C,patch)
    cut=json.loads(mask.read_text())
    gone=np.asarray(cut['patch_source_faces'],dtype=int)
    assert len(gone)==len(np.unique(gone)) and 500<len(gone)<2200
    assert gone.min()>=0 and gone.max()<len(old_face)
    keep=np.ones(len(old_face),dtype=bool);keep[gone]=False
    links=make_links(source_rows,keep,gltf_rows(candidate,C,vis))
    # Original edge loops may contain interior cracks; only one physically
    # welded outside ring participates in attaching the new patch.
    b0=edges(old_face[~keep],X['POSITION'])
    b1=edges(old_face[keep],X['POSITION'])
    seam={e:k for e,k in b0.items() if k==1 and b1.get(e)==1}
    sep,P=boundary(seam)
    new_edges=edges(new_face,Z['POSITION'])
    assert set(new_edges.values())<={1,2}
    _,Q=boundary(new_edges)
    assert len(P)==len(Q)==cut['boundary_edges']
    p,q=np.asarray(P),np.asarray(Q)
    options=[np.roll(v,t,axis=0)for v in (q,q[::-1])for t in range(len(q))]
    closest=min(options,key=lambda r:float(np.sum((p-r)**2)))
    assert np.linalg.norm(closest-p,axis=1).max()<18.,'Patch boundary did not weld to retained face'
    # Match welded boundary positions to exact original source positions.
    seam_map={tuple(v):k for v,k in zip(closest,p)}
    outside=defaultdict(list)
    for i in np.unique(old_face[keep]):
        outside[tuple(np.rint(X['POSITION'][i]*1e7).astype(int))].append(i)
    data=Z['POSITION'].copy()
    worst={'normal_degrees':0.,'uv':0.,'weight':0.}
    for i,v in enumerate(data):
        code=tuple(np.rint(v*1e7).astype(int))
        if code not in seam_map:
            continue
        nearby=outside[tuple(seam_map[code])]
        def uvm(j):
            return max(float(np.max(abs(Z[k][i]-X[k][j])))
                      for k in ATTR if k.startswith('TEXCOORD_'))
        j0=min(nearby,key=uvm)
        data[i]=X['POSITION'][j0]
        dp=uvm(j0)
        nx=X['NORMAL'][j0];nz=Z['NORMAL'][i]
        dn=float(np.degrees(np.arccos(np.clip(np.dot(nx,nz)/(np.linalg.norm(nx)*np.linalg.norm(nz)),-1.,1.))))
        t0=dict(oldw[j0]);t1=dict(patchw[i]);dw=max(abs(t0.get(n,0.)-t1.get(n,0.)) for n in t0.keys()|t1.keys())
        worst['normal_degrees']=max(worst['normal_degrees'],dn)
        worst['uv']=max(worst['uv'],dp)
        worst['weight']=max(worst['weight'],dw)
        assert dp<1.e-4 and dw<2.e-5, ('Patch boundary changed UV/skin',int(i),dp,dw)
        assert dn<13.0,('Patch boundary perceptible hard discontinuity',int(i),dn)
    assert 0<len(new_face)<=2*len(gone)
    projected=data[new_face][:,:,(0,1)]
    U=projected[:,1]-projected[:,0];V=projected[:,2]-projected[:,0]
    xy2=(U[:,0]*V[:,1]-U[:,1]*V[:,0])*(1000.**2)
    assert xy2.min()>1.e-5, ('Patch has a fold or invalid winding',float(xy2.min()))
    patch_edges=edges(new_face,data)
    T,_=boundary(patch_edges)
    assert T==sep and set(patch_edges.values())<={1,2}
    region=data[np.unique(new_face)]
    assert abs(region[:,0]).max()<.039 and region[:,1].min()>1.566 and region[:,1].max()<1.61
    assert region[:,2].min()>.050 and region[:,2].max()<.104
    added=sorted(set(new_face.flatten()))
    first=len(X['POSITION'])
    rmap={i:first+k for k,i in enumerate(added)}
    G=deepcopy(source);dest_p,=part(G)
    joined=old_face[keep].flatten().tolist()+[rmap[i]for i in new_face.flatten()]
    shapes={}
    altered={}
    def append(acc, rows, replace=False):
        q=G['accessors'][acc];v=q['bufferView']
        assert q.get('byteOffset',0)==0 and 'sparse' not in q and not G['bufferViews'][v].get('byteStride')
        n=LANE[q['type']]
        style=struct.Struct('<'+COMP[q['componentType']]*n)
        packet=bytearray() if replace else bytearray(chunk(G,S,v))
        assert v not in altered and v>=11605
        for row in rows:
            assert len(row)==n
            packet.extend(style.pack(*row))
        new_total=(0 if replace else q['count'])+len(rows)
        assert len(packet)==new_total*style.size
        q['count']=new_total
        if replace:
            if 'min' in q:q['min']=[min(v[i]for v in rows)for i in range(n)]
            if 'max' in q:q['max']=[max(v[i]for v in rows)for i in range(n)]
        else:
            if 'min' in q:
                q['min']=[min(x,min(row[i]for row in rows))for i,x in enumerate(q['min'])]
            if 'max' in q:
                q['max']=[max(x,max(row[i]for row in rows))for i,x in enumerate(q['max'])]
        altered[v]=bytes(packet)
    append(dest_p['indices'],[(int(i),)for i in joined],True)
    append(dest_p['attributes']['POSITION'],[data[i]for i in added])
    append(dest_p['attributes']['NORMAL'],[Z['NORMAL'][i]for i in added])
    for key1 in ATTR:
        if not key1.startswith(('COLOR_','TEXCOORD_')):continue
        src_t=candidate['accessors'][patch['attributes'][key1]]
        dst_t=G['accessors'][dest_p['attributes'][key1]]
        append(dest_p['attributes'][key1],[convert(Z[key1][i],src_t,dst_t)for i in added])
    ji,wi=[],[]
    for i in added:
        weights=patchw[i]
        assert 1<=len(weights)<=2 and {k for k,v in weights}<={'Head','neck_01'}
        ji.append([j.index(n)for n,v in weights]+[0]*(4-len(weights)))
        wi.append([v for n,v in weights]+[0.]*(4-len(weights)))
    append(dest_p['attributes']['JOINTS_0'],ji)
    append(dest_p['attributes']['WEIGHTS_0'],wi)
    assert len(altered)==len(ATTR)+1
    out=bytearray(S[:CUT])
    assert G['bufferViews'][11605]['byteOffset']==CUT
    for i in range(11605,len(G['bufferViews'])):
        out.extend(bytes(-len(out)%4))
        raw=altered[i] if i in altered else chunk(source,S,i)
        G['bufferViews'][i]['byteOffset']=len(out)
        G['bufferViews'][i]['byteLength']=len(raw)
        out.extend(raw)
    dump(dest,G,out)
    report,body,digest=read(dest)
    assert body[:CUT]==S[:CUT]
    for attr in ('animations','skins','scenes','scene','nodes','materials','textures','images','samplers','meshes'):
        assert report.get(attr)==source.get(attr)
    for i in range(11605,len(G['bufferViews'])):
        if i not in altered:
            assert chunk(source,S,i)==chunk(report,body,i)
    src_keys=np.rint(X['POSITION'][old_face[~keep]]*1.e7).astype(int).tolist()
    dst_keys=np.rint(data[new_face]*1.e7).astype(int).tolist()
    locator=dest.with_suffix('.patch-locator.json')
    locator.write_text(json.dumps({'old':src_keys,'new':dst_keys},separators=(',',':'))+'\n')
    rec={'source':h,'native':sha,'packed':digest,'preserved_exterior_triangles':len(old_face)-len(gone),
         'replaced_patch_triangles_before':len(gone),'native_patch_triangles':len(new_face),
         'appended_patch_vertices':len(added),'mouth_boundary_edges':len(P),'joints':65,
         'motions':53,'original_draw_and_material':True,
         'twice_minimum_projected_triangle_area_mm2':float(xy2.min()),
         'max_patch_boundary_attribute_error':worst,
         'replay_locator':locator.name}
    dest.with_suffix('.patch-pack.json').write_text(json.dumps(rec,indent=2)+'\n')
    print('R21 CLOSED PATCH',digest,len(new_face),'patch triangles',len(added),'new rows')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    cli=argparse.ArgumentParser()
    for n in ('source','native','mask','dest'):cli.add_argument(n,type=Path)
    a=cli.parse_args()
    run(a.source,a.native,a.mask,a.dest)
