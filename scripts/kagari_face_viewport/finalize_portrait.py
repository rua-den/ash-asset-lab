"""Add the reviewed R5 portrait deltas to the frozen R4 runtime GLB.

The rest of the model and the previous binary chunk remain unchanged.
Skin joint names and original inverse-bind matrices are verified first.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_face_e'))
from finalize import read, dump, dense, values, max_delta, COMP  # noqa: E402

PREVIOUS = 'c2e1ea5b1b2e0e83353824686a61bcf7448557af7e3c3c7bda4969c02f4392c6'
PS = {'Eyes': [.0035,1.58], 'Eyebrows': [.004,1.61],
      'Superhero_Female': [.004,1.50]}
FULL = {'K_Hair','K_Collar','K_Hood','K_MantleLap'}
SCENE_NODE_ALIAS = {'K_Mantle':'KGR_V4_Three_Panel_Mantle'}
MATERIAL_REF = {'KGR_Frame_Shade':'KGR_Frame_Shade', 'K_Brass.001':'K_Brass'}

def run(previous, authored, output):
    a, ab, ha = read(previous)
    n, nb, hn = read(authored)
    assert ha == PREVIOUS
    get = lambda d, kind: {x['name']: i for i,x in enumerate(d[kind]) if 'name' in x}
    an = get(a,'nodes')
    nn = get(n,'nodes')
    am = get(a,'materials')
    nas, = n['skins']
    aas, = a['skins']
    names = lambda d, s: [d['nodes'][i]['name'] for i in s['joints']]
    aj = names(a,aas); nj = names(n,nas)
    assert len(aj)==len(nj)==65 and set(aj)==set(nj)
    remap = [aj.index(x) for x in nj]
    bm = dense(a,ab,aas['inverseBindMatrices'],'MAT4')
    nm = dense(n,nb,nas['inverseBindMatrices'],'MAT4')
    assert max_delta(bm,[nm[nj.index(x)] for x in aj]) < 2e-5
    d=deepcopy(a); buf=bytearray(ab)
    cache={}
    def append(kind, value):
        v=len(d[kind]);d[kind].append(value);return v

    def raw(doc, binary, view_i):
        q=doc['bufferViews'][view_i]; of=q.get('byteOffset',0)
        assert q['buffer']==0
        return binary[of:of+q['byteLength']]

    def spill(rawbytes, bview):
        buf.extend(bytes(-len(buf)%4))
        q=deepcopy(bview)
        assert q['buffer']==0 and q['byteLength']==len(rawbytes)
        q['byteOffset']=len(buf)
        buf.extend(rawbytes)
        return append('bufferViews',q)

    def copy_view(i):
        k=('view',i)
        if k not in cache: cache[k]=spill(raw(n,nb,i),n['bufferViews'][i])
        return cache[k]

    def accessor(i):
        k=('accessor',i)
        if k not in cache:
            q=deepcopy(n['accessors'][i])
            assert 'sparse' not in q
            q['bufferView']=copy_view(q['bufferView'])
            cache[k]=append('accessors',q)
        return cache[k]

    def j_acc(i):
        v=values(n,nb,i); ac=deepcopy(n['accessors'][i]); ac.pop('byteOffset',None)
        assert ac['type']=='VEC4' and ac['componentType'] in (5121,5123)
        fmt=struct.Struct('<4'+COMP[ac['componentType']])
        blob=b''.join(fmt.pack(*(remap[c] for c in q)) for q in v)
        ac['bufferView']=spill(blob,{'buffer':0,'byteLength':len(blob),'target':34962})
        return append('accessors',ac)

    images={(q['mimeType'],sha256(raw(a,ab,q['bufferView'])).digest()):i for i,q in enumerate(a['images'])}
    def image(i):
        q=deepcopy(n['images'][i]); assert 'uri' not in q
        key=(q['mimeType'],sha256(raw(n,nb,q['bufferView'])).digest())
        if key not in images:
            q['bufferView']=copy_view(q['bufferView'])
            images[key]=append('images',q)
        return images[key]

    def tex(i):
        k=('texture',i)
        if k not in cache:
            q=deepcopy(n['textures'][i])
            assert 'extensions' not in q
            if 'sampler' in q:
                s=n['samplers'][q['sampler']]
                if s not in d['samplers']:append('samplers',s)
                q['sampler']=d['samplers'].index(s)
            q['source']=image(q['source'])
            if q not in d['textures']:append('textures',q)
            cache[k]=d['textures'].index(q)
        return cache[k]

    def slot(m):
        q=deepcopy(m); q['index']=tex(q['index']); return q

    def material(i):
        k=('material',i)
        if k not in cache:
            q=deepcopy(n['materials'][i]); name=q['name']
            if name in MATERIAL_REF:
                cache[k]=am[MATERIAL_REF[name]]
                return cache[k]
            # Keep exact original material extras for the face and hair.
            if name in ('MI_Eyes','MI_Superhero_Female','K_Hair'):
                old=deepcopy(a['materials'][am[name]])
                p=old['pbrMetallicRoughness']; r=q['pbrMetallicRoughness']
                p['baseColorTexture']=slot(r['baseColorTexture'])
                if name!='MI_Superhero_Female': p['roughnessFactor']=r['roughnessFactor']
                q=old
            else:
                assert name.startswith('KGR_R5_'),name
                p=q.get('pbrMetallicRoughness',{})
                for obj in (q,p,*q.get('extensions',{}).values()):
                    for field in list(obj):
                        if field.endswith('Texture'):obj[field]=slot(obj[field])
            cache[k]=append('materials',q)
        return cache[k]

    def weight_names(doc, blob, p, name_order):
        at=p['attributes'];j=values(doc,blob,at['JOINTS_0']);w=values(doc,blob,at['WEIGHTS_0'])
        assert all(abs(sum(x)-1)<1.e-5 for x in w)
        return [tuple(sorted((name_order[i],round(v,5)) for i,v in zip(ji,wi) if v>1e-6)) for ji,wi in zip(j,w)]

    keep=set(); report={}
    for name in sorted(set(PS)|FULL|set(SCENE_NODE_ALIAS)):
        oi=a['nodes'][an[name]]['mesh']; ni=n['nodes'][nn[SCENE_NODE_ALIAS.get(name,name)]]['mesh']
        keep.add(oi)
        start=a['meshes'][oi]['primitives']; upd=n['meshes'][ni]['primitives']
        stats=[]
        rebuilt=[]
        if name in PS or name in SCENE_NODE_ALIAS:
            assert len(start)==len(upd)
            for p,q in zip(start,upd):
                u,v=p['attributes'],q['attributes']
                assert values(a,ab,p['indices'])==values(n,nb,q['indices']),name
                old_w=weight_names(a,ab,p,aj); new_w=weight_names(n,nb,q,nj)
                assert all(tuple(k for k,_ in x)==tuple(k for k,_ in y)
                    and all(abs(u-v)<.000011 for (_,u),(_,v) in zip(x,y))
                    for x,y in zip(old_w,new_w)),name
                ref=values(a,ab,u['POSITION']); cand=values(n,nb,v['POSITION'])
                eps = [max(abs(p1-p2) for p1,p2 in zip(x,y)) for x,y in zip(ref,cand)]
                if name in PS:
                    bound,z=PS[name]
                    assert max(eps)<bound
                    assert all(e<1e-6 for e,x in zip(eps,ref) if x[1]<z)
                else:
                    assert all(e<1e-6 for e,x in zip(eps,ref) if x[1]<1.405)
                for key in u:
                    if key.startswith('TEXCOORD'):
                        assert max_delta(values(a,ab,u[key]),values(n,nb,v[key]))<1e-6
                x=deepcopy(p)
                for key in ('POSITION','NORMAL'):x['attributes'][key]=accessor(v[key])
                if name in SCENE_NODE_ALIAS:
                    x['attributes']['COLOR_0']=accessor(v['COLOR_0'])
                if name!='Eyebrows': x['material']=material(q['material'])
                rebuilt.append(x)
                stats.append({'max_mm':round(1000*max(eps),4),'n':len(cand)})
        else:
            for q in upd:
                assert 'targets' not in q and 'extensions' not in q
                at=q['attributes']; w=weight_names(n,nb,q,nj)
                if name=='K_Hair':assert set(w)=={(('Head',1.),)}
                if name=='K_Collar':
                    allowed={'spine_03','neck_01'}
                    if n['materials'][q['material']]['name'] in ('KGR_R5_MantleWine','KGR_R5_MantleRoll'):
                        allowed |= {'clavicle_l','clavicle_r'}  # retained folds retain B field
                    assert all(set(k for k,_ in row)<=allowed for row in w)
                x=deepcopy(q)
                x['indices']=accessor(q['indices'])
                x['attributes']={k:(j_acc(i) if k=='JOINTS_0' else accessor(i)) for k,i in at.items()}
                x['material']=material(q['material'])
                rebuilt.append(x)
                p=values(n,nb,at['POSITION'])
                stats.append({'n':len(p),'y_min_m':round(min(c[1] for c in p),5),
                    'y_max_m':round(max(c[1] for c in p),5)})
            if name=='K_MantleLap':
                def keys(doc, blob, ps, names):
                    # Sub-micron unchanged low skirt/edge, allowing re-split duplicate normals.
                    out=set()
                    for p in ps:
                        at=p['attributes']; w=weight_names(doc,blob,p,names)
                        for x,t,j in zip(values(doc,blob,at['POSITION']),values(doc,blob,at['TEXCOORD_0']),w):
                            if x[1]<1.405:out.add((x,t,j))
                    return out
                u,v=keys(a,ab,start,aj),keys(n,nb,upd,nj)
                def covered(x, ref):
                    pos,uv,skin=x
                    return any(skin==s and max(abs(a-b) for a,b in zip(pos,p))<1e-6
                        and max(abs(a-b) for a,b in zip(uv,t))<1e-6 for p,t,s in ref)
                assert all(covered(x,v) for x in u) and all(covered(x,u) for x in v)
        d['meshes'][oi]['primitives']=rebuilt
        report[name]=stats
    assert all(x==y for i,(x,y) in enumerate(zip(a['meshes'],d['meshes'])) if i not in keep)
    assert d['materials'][:len(a['materials'])]==a['materials']
    assert set(n.get('extensionsUsed',[])).issubset(a.get('extensionsUsed',[]))
    assert bytes(buf[:len(ab)])==ab
    dump(output,d,buf)
    c,cbin,hc=read(output)
    for kind in ('nodes','skins','scenes','scene','animations'):
        assert c.get(kind)==a.get(kind)
    assert len(c['animations'])==53
    assert cbin[:len(ab)]==ab
    out={'r4_glb_sha256':ha,'native_unanimated_export_sha256':hn,'r5_glb_sha256':hc,
         'exact_r4_bin_prefix_bytes':len(ab),'added_bytes':len(cbin)-len(ab),
         'rig_bones':len(aj),'exact_joint_nodes_skins_animations':len(c['animations']),
         'edited_meshes':report,'untouched_meshes':len(d['meshes'])-len(keep)}
    output.with_name('exact-r4-lock.json').write_text(json.dumps(out,indent=2)+'\n')
    print('R5_GRAFT_OK',hc,len(cbin))

if __name__=='__main__':
    assert __debug__
    run(*map(Path,sys.argv[1:4]))
