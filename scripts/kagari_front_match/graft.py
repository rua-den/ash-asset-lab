"""Put only verified front textile materials onto the locked exact animated GLB."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import argparse,hashlib,json,sys,struct
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
# The two directories both have graft.py. __main__ resolves the sibling here.
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location("locked_glb_util",HERE.parent/'kagari_cloak_v11'/'graft.py')
U=module_from_spec(spec);spec.loader.exec_module(U)
import scope as S

def primitives(d,ob):
    n,=[n for n in d['nodes'] if n.get('name')==ob and 'mesh' in n]
    return d['meshes'][n['mesh']]['primitives']

def by_material(d,ob,name):
    return [p for p in primitives(d,ob) if d['materials'][p['material']]['name']==name]

def mesh_signatures(d,b,primitive):
    ps=U.components(d,b,primitive['attributes']['POSITION'],'VEC3')
    xyz=[tuple(round(f,6) for f in p) for p in ps]
    idx=[i[0] for i in U.components(d,b,primitive['indices'],'SCALAR')]
    return [(tuple(sorted(xyz[j] for j in idx[i:i+3])),tuple(idx[i:i+3]))
            for i in range(0,len(idx),3)]

def run(base,native,out):
    old,body,oldsha=U.read(base)
    src,images,_=U.read(native)
    assert oldsha==S.BASE_GLB and not src.get('animations')
    d=deepcopy(old)
    payload=bytearray(body)
    released={}
    cache={}
    def blob(source,im,buf):
        view=source['bufferViews'][im['bufferView']]
        a=view.get('byteOffset',0)
        return buf[a:a+view['byteLength']]
    seen_images={(im['mimeType'],hashlib.sha256(blob(old,im,body)).digest()):j
                 for j,im in enumerate(old['images']) if 'bufferView' in im}
    def append_view(data,template):
        payload.extend(b'\0'*(-len(payload)%4))
        offset=len(payload);payload.extend(data)
        meta=dict(template,buffer=0,byteOffset=offset,byteLength=len(data))
        d['bufferViews'].append(meta)
        return len(d['bufferViews'])-1
    def add(kind,i):
        key=(kind,i)
        if key in cache:return cache[key]
        q=deepcopy(src[kind][i])
        if kind=='textures':
            assert not q.get('extensions')
            if 'source' in q:q['source']=add('images',q['source'])
            if 'sampler' in q:q['sampler']=add('samplers',q['sampler'])
        if kind=='images':
            assert q['mimeType'] in ('image/png','image/jpeg') and 'uri' not in q
            binary=blob(src,q,images)
            marker=(q['mimeType'],hashlib.sha256(binary).digest())
            if marker in seen_images:
                cache[key]=seen_images[marker]
                return cache[key]
            seen_images[marker]=len(d['images'])
            q['bufferView']=append_view(binary,{})
        table=d.setdefault(kind,[])
        if kind in ('textures','samplers') and q in table:
            cache[key]=table.index(q)
            return cache[key]
        table.append(q)
        cache[key]=len(table)-1
        return len(table)-1
    def from_native(mid):
        if mid in released:return released[mid]
        m=deepcopy(src['materials'][mid])
        assert m['name'].startswith(S.PREFIX)
        def patch(y):
            if not isinstance(y,dict):return
            for key,v in y.items():
                if key.lower().endswith('texture') and isinstance(v,dict) and 'index' in v:
                    assert v.get('texCoord',0)==0,(m['name'],v)
                    v['index']=add('textures',v['index'])
                elif key=='extensions':
                    for ext in v:
                        used=d.setdefault('extensionsUsed',[])
                        if ext not in used:used.append(ext)
                    patch(v)
                elif isinstance(v,dict):patch(v)
        patch(m)
        d['materials'].append(m)
        released[mid]=len(d['materials'])-1
        return released[mid]

    changed={}
    for obj,scope in S.DYE.items():
        for old_mat,new_variant in scope.items():
            p,=by_material(d,obj,old_mat)
            source,=by_material(src,obj,S.PREFIX+new_variant)
            p['material']=from_native(source['material'])
            changed[obj]=sorted(set(changed.get(obj,[])+[old_mat]))
    obj,old_mat,name=S.SPLIT
    p,=by_material(d,obj,old_mat)
    oldp,=by_material(old,obj,old_mat)
    source,=by_material(src,obj,S.PREFIX+name)
    # Route exactly the same original triangle indices to a cloth thread
    # material. A position signature matches before mapping any indices;
    # vertex data don't get reserialized, even for this split.
    expected=Counter(k for k,_ in mesh_signatures(src,images,source))
    parts=[[],[]]
    for k,ii in mesh_signatures(old,body,oldp):
        active=expected[k]>0
        parts[active].extend(ii)
        if active:expected[k]-=1
    assert not any(expected.values()) and all(parts), (sum(expected.values()),list(map(len,parts)))
    source_access=old['accessors'][oldp['indices']]
    typ=source_access['componentType']
    fmt={5121:'B',5123:'H',5125:'I'}[typ]
    def index_run(idxs):
        raw=struct.pack('<'+fmt*len(idxs),*idxs)
        view=append_view(raw,{'target':34963})
        d['accessors'].append({'bufferView':view,'componentType':typ,'type':'SCALAR','count':len(idxs),
                               'min':[min(idxs)],'max':[max(idxs)]})
        return len(d['accessors'])-1
    p['indices']=index_run(parts[0])
    q=dict(deepcopy(p),indices=index_run(parts[1]),material=from_native(source['material']))
    primitives(d,obj).append(q)
    d['buffers'][0]['byteLength']=len(payload)
    U.encode(out,d,bytes(payload))
    z,data,h=U.read(out)
    for key in ('nodes','skins','animations','asset','scene','scenes'):
        assert z[key]==old[key],key
    for key in ('bufferViews','accessors','materials','images','textures','samplers'):
        start=old.get(key,[])
        assert z[key][:len(start)]==start,key
    assert data[:len(body)]==body
    nplates=0
    for node in (n for n in old['nodes'] if 'mesh' in n):
        ob=node['name']
        zs=primitives(z,ob)
        os=primitives(old,ob)
        if ob not in S.DYE:
            assert zs==os,ob
            continue
        assert len(zs)==len(os)+(1 if ob==obj else 0),ob
        for a,b in zip(os,zs):
            prev=old['materials'][a['material']]['name']
            if prev in S.DYE[ob]:
                assert z['materials'][b['material']]['name']==S.PREFIX+S.DYE[ob][prev]
                assert dict(b,material=a['material'])==a
                nplates+=1
            elif ob==obj and prev==old_mat:
                assert dict(b,indices=a['indices'])==a and z['materials'][zs[-1]['material']]['name']==S.PREFIX+name
                k=lambda prim:U.components(z,data,prim['indices'])
                aidx=k(a)
                joined=k(b)+k(zs[-1])
                col=lambda p:Counter(tuple(p[i:i+3]) for i in range(0,len(p),3))
                assert col(aidx)==col(joined)
            else:assert a==b,(ob,prev)
    receipt={"baseline_sha256":oldsha,"candidate_sha256":h,
        "same_original_binary_prefix":True,"same_body_clip_and_skin_tables":True,
        "unchanged_cape_mesh_material_and_morph_weights":True,"triangles_added":0,
        "changed_material_refs":changed,"direct_material_swaps":nplates,
        "split_cross_triangles":len(parts[1])//3,"retained_original_stud_triangles":len(parts[0])//3,
        "new_textures":len(z['textures'])-len(old['textures']),"bones":len(z['skins'][0]['joints']),
        "clips":len(z['animations'])}
    out.with_name('material-lock.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print("FRONT_GLTF_LOCK_OK",h,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('baseline','native','out'):p.add_argument(name,type=Path)
    a=p.parse_args()
    run(a.baseline,a.native,a.out)
