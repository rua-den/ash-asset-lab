"""Repoint only selected existing primitive material refs; geometry stays byte-exact."""
from copy import deepcopy
from pathlib import Path
import hashlib,json,sys

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_goal_combat'),str(HERE)]
from graft import read,dump
from scope_v3 import BASE_GLB,SCOPED,PREFIX

def main(base,native,out):
    a,b,ah=read(base);s,sbin,sh=read(native)
    assert ah==BASE_GLB and not s.get('animations')
    g=deepcopy(a);bb=bytearray(b);cache={}
    material={x['name']:i for i,x in enumerate(s['materials'])}
    def bytes_view(d,buf,idx):
        v=d['bufferViews'][idx];base=v.get('byteOffset',0)
        return buf[base:base+v['byteLength']]
    def append(kind,obj):
        i=len(g[kind]);g[kind].append(obj);return i
    def paste(raw):
        bb.extend(b'\0'*(-len(bb)%4));i=len(bb);bb.extend(raw)
        return append('bufferViews',{'buffer':0,'byteOffset':i,'byteLength':len(raw)})
    def key(d,b,x):
        return x['mimeType'],hashlib.sha256(bytes_view(d,b,x['bufferView'])).digest()
    old_images={key(a,b,x):i for i,x in enumerate(a['images'])}
    def get(kind,i):
        mark=(kind,i)
        if mark in cache:return cache[mark]
        v=deepcopy(s[kind][i])
        if kind=='images':
            assert 'uri' not in v
            stamp=key(s,sbin,v)
            if stamp in old_images:
                cache[mark]=old_images[stamp]
                return old_images[stamp]
            v['bufferView']=paste(bytes_view(s,sbin,v['bufferView']))
            old_images[stamp]=len(g['images'])
        elif kind=='textures':
            assert 'extensions' not in v
            for k,k2 in [('source','images'),('sampler','samplers')]:
                if k in v:v[k]=get(k2,v[k])
        elif kind=='materials':
            assert v['name'].startswith(PREFIX)
            def link(m):
                for k,q in m.items():
                    if not isinstance(q,dict):continue
                    if k.endswith('Texture') and 'index' in q:
                        assert q.get('texCoord',0)==0
                        q['index']=get('textures',q['index'])
                    elif k=='extensions':
                        for y in q:
                            assert y in g.get('extensionsUsed',[])
                        link(q)
                    else:link(q)
            link(v)
        if kind in ('samplers','textures') and v in g[kind]:
            cache[mark]=g[kind].index(v)
        else:cache[mark]=append(kind,v)
        return cache[mark]
    report={};target_nodes={}
    for j,x in enumerate(a['nodes']):
        node=x['name']
        if node not in SCOPED:continue
        assert 'mesh' in x
        k=x['mesh']
        target_nodes[k]=node
        r=[]
        spec=SCOPED[node]
        for p,p2 in zip(a['meshes'][k]['primitives'],g['meshes'][k]['primitives']):
            old=a['materials'][p['material']]['name']
            if old in spec:
                after=PREFIX+spec[old]
                p2['material']=get('materials',material[after])
                assert dict(p2,material=p['material'])==p
                r.append([old,after])
            else:assert p2==p
        assert {t[0] for t in r}==spec.keys(),(node,r)
        report[node]=r
    assert len(report)==len(SCOPED)
    for k in ('asset','scenes','scene','nodes','skins','animations','accessors'):
        assert g[k]==a[k],k
    assert len(g['meshes'])==len(a['meshes'])
    for k,p,q in zip(range(len(a['meshes'])),a['meshes'],g['meshes']):
        if k not in target_nodes:assert p==q
        else:assert p.keys()==q.keys() and len(p['primitives'])==len(q['primitives'])
    assert bytes(bb[:len(b)])==b
    dump(out,g,bb)
    z,body,h=read(out)
    assert body[:len(b)]==b and len(z['animations'])==53
    assert z['animations']==a['animations'] and z['accessors']==a['accessors']
    r={'baseline_sha256':ah,'candidate_sha256':h,'native_material_probe_sha256':sh,
       'exact_geometry_vertices_skin_weights_morphs_and_existing_index_accessors':True,
       'exact_53_F_K_animation_streams_and_nodes':True,
       'unchanged_K_wraps_face_hair_eye_and_cape_appearance':True,
       'swapped_target_materials':report,'added_texture_payload_bytes':len(body)-len(b)}
    out.with_name('exact-k-material-lock.json').write_text(json.dumps(r,indent=2)+'\n')
    print('KGR_V3_K_GEOMETRY_PRESERVED',h,flush=True)

if __name__=='__main__':
    v=list(map(Path,sys.argv[1:]))
    assert not v[2].exists()
    main(*v)
