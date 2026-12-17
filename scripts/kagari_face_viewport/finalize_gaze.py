"""Append a topology-preserving R6 face/hair update to exact R5."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'kagari_face_e'))
from finalize import dense, dump, read, max_delta, values  # noqa: E402

R5='5227dde4f8b1a1426c2f8ffcc7688b5e540fb389373da37cae7a9ead14c80b50'
TARGETS={'Eyebrows':(.0042,1.61),'Eyes':(1e-6,1.62),
         'K_Hair':(.031,1.51),'Superhero_Female':(.0024,1.502)}

def build(base,portrait,out):
    a,ab,ha=read(base); n,nb,hn=read(portrait)
    assert ha==R5
    dest=deepcopy(a); buf=bytearray(ab); seen={}
    def idx(doc,name):
        return next(x['mesh'] for x in doc['nodes'] if x.get('name')==name)
    def joints(doc):
        return [doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    aj,nj=joints(a),joints(n)
    assert len(aj)==len(nj)==65 and set(aj)==set(nj)
    ai=dense(a,ab,a['skins'][0]['inverseBindMatrices'],'MAT4')
    ni=dense(n,nb,n['skins'][0]['inverseBindMatrices'],'MAT4')
    assert max_delta(ai,[ni[nj.index(j)] for j in aj])<2e-5
    def app(key,q):
        i=len(dest[key]);dest[key].append(q);return i
    def copy(i,key):
        memo=(key,i)
        if memo in seen:return seen[memo]
        q=deepcopy(n[key][i])
        if key=='bufferViews':
            assert q['buffer']==0
            span=q.get('byteOffset',0);end=span+q['byteLength']
            buf.extend(bytes(-len(buf)%4));q['byteOffset']=len(buf)
            buf.extend(nb[span:end])
        elif key=='textures':
            assert 'extensions' not in q
            q['source']=copy(q['source'],'images')
            if 'sampler' in q:
                sample=n['samplers'][q['sampler']]
                if sample not in dest['samplers']:app('samplers',sample)
                q['sampler']=dest['samplers'].index(sample)
        else:
            assert 'sparse' not in q and 'uri' not in q
            q['bufferView']=copy(q['bufferView'],'bufferViews')
        seen[memo]=app(key,q)
        return seen[memo]

    def skin(doc, blob, p, names):
        u=p['attributes']
        return [{names[j]:w for j,w in zip(J,W) if w>1e-6}
            for J,W in zip(values(doc,blob,u['JOINTS_0']),values(doc,blob,u['WEIGHTS_0']))]

    changed=set()
    stats={}
    for name,(bound,level) in TARGETS.items():
        oi=idx(a,name); nn=idx(n,name)
        changed.add(oi)
        p,=a['meshes'][oi]['primitives']; q,=n['meshes'][nn]['primitives']
        x=deepcopy(p)
        u,v=p['attributes'],q['attributes']
        assert values(a,ab,p['indices'])==values(n,nb,q['indices']),name
        w0,w1=skin(a,ab,p,aj),skin(n,nb,q,nj)
        assert len(w0)==len(w1)
        assert all(all(abs(x.get(k,0)-y.get(k,0))<1e-6 for k in x.keys()|y.keys())
                   for x,y in zip(w0,w1)),name
        p0=values(a,ab,u['POSITION']);p1=values(n,nb,v['POSITION'])
        delta=[max(abs(x-y) for x,y in zip(s,t)) for s,t in zip(p0,p1)]
        assert max(delta)<bound and all(d<1.e-6 for d,p in zip(delta,p0) if p[1]<level),name
        authored_attrs=('POSITION','NORMAL') if name!='Eyes' else ()
        for k in authored_attrs:
            x['attributes'][k]=copy(v[k],'accessors')
        for k in u:
            if k.startswith('TEXCOORD_') and (name!='Eyebrows' or k!='TEXCOORD_0'):
                assert max_delta(values(a,ab,u[k]),values(n,nb,v[k]))<1e-6,name
        if name=='Eyebrows':
            # Their original material did not have a texture. R6 uses the
            # first UV set so the bake works in Godot; keep the raw extra UVs.
            x['attributes']['TEXCOORD_0']=copy(v['TEXCOORD_0'],'accessors')
            for k in list(x['attributes']):
                if k.startswith('COLOR_'):x['attributes'].pop(k)
        if name!='K_Hair':
            original=deepcopy(a['materials'][x['material']])
            native=n['materials'][q['material']]
            assert native['name']==original['name']
            pbr=original['pbrMetallicRoughness']; src=native['pbrMetallicRoughness']
            t=deepcopy(src['baseColorTexture']); assert t.get('texCoord',0)==0
            t['index']=copy(t['index'],'textures');pbr['baseColorTexture']=t
            if name=='Eyebrows':
                pbr.pop('baseColorFactor',None)
            if name in ('Eyebrows','Eyes'):
                pbr['roughnessFactor']=src['roughnessFactor']
                original['extensions']=deepcopy(native['extensions'])
            x['material']=app('materials',original)
        dest['meshes'][oi]['primitives']=[x]
        stats[name]={'vertices':len(p0),'max_component_mm':round(max(delta)*1000,4),
            'indices_and_joint_weights_unchanged':True}
    tris=lambda dc:sum(dc['accessors'][p['indices']]['count']//3
                       for m in dc['meshes'] for p in m['primitives'])
    assert tris(a)==tris(dest)==57107
    unchanged=len(dest['meshes'])-len(changed)
    assert unchanged==18
    assert all(x==y for i,(x,y) in enumerate(zip(a['meshes'],dest['meshes'])) if i not in changed)
    assert set(n.get('extensionsUsed',[])).issubset(a.get('extensionsUsed',[]))
    dump(out,dest,buf)
    r,b,hr=read(out)
    assert b[:len(ab)]==ab
    for k in ('nodes','skins','scenes','scene','animations'):
        assert a.get(k)==r.get(k),k
    assert len(r['animations'])==53
    result={'r5_glb_sha256':ha,'native_unanimated_export_sha256':hn,'r6_glb_sha256':hr,
        'r5_bin_exact_prefix_bytes':len(ab),'appended_bytes':len(b)-len(ab),
        'exact_rig_and_animation_clips':len(r['animations']),'exact_unchanged_meshes':unchanged,
        'triangles_before_and_after':tris(r),'mesh_edits':stats}
    out.with_name('exact-r5-lock.json').write_text(json.dumps(result,indent=2)+'\n')
    print('R6_GRAFT_OK',hr,len(b))

if __name__=='__main__':
    assert __debug__
    build(*map(Path,sys.argv[1:4]))
