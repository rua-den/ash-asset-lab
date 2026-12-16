"""Append only authorized local mesh/skin and face base-color deltas to exact D."""
from copy import deepcopy
from pathlib import Path
import hashlib,json,struct,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'kagari_goal_combat'))
from graft import read,dump,dense,max_delta

BASE='adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d'
GEOM={'Superhero_Female','Eyes','Eyebrows'}
STRAP='K_LeatherRig'
FACE_MATERIALS={'MI_Eyes','MI_Superhero_Female'}
COMP={5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'}
LANE={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

def values(g,b,i):
    a=g['accessors'][i];q=g['bufferViews'][a['bufferView']]
    n=LANE[a['type']];code=COMP[a['componentType']]
    fmt=struct.Struct('<'+code*n)
    stride=q.get('byteStride',fmt.size)
    start=q.get('byteOffset',0)+a.get('byteOffset',0)
    assert q['buffer']==0 and not 'sparse' in a
    return [fmt.unpack_from(b,start+k*stride)for k in range(a['count'])]

def indices(g,b,p):return [x[0]for x in values(g,b,p['indices'])]

def run(orig,native,out):
    a,b,d_sha=read(orig);n,nb,ns=read(native)
    assert d_sha==BASE
    g=deepcopy(a);binary=bytearray(b)
    lookup=lambda k,key:{r[key]:i for i,r in enumerate(k)}
    an=lookup(a['nodes'],'name');nn=lookup(n['nodes'],'name')
    as_,=a['skins'];ns_,=n['skins']
    joints=lambda d,s:[d['nodes'][x]['name']for x in s['joints']]
    jn=joints(a,as_);assert len(jn)==65 and jn==joints(n,ns_)
    assert max_delta(dense(a,b,as_['inverseBindMatrices'],'MAT4'),dense(n,nb,ns_['inverseBindMatrices'],'MAT4'))<2e-6
    take={}
    def spill(src,kind):
        q=deepcopy(n[kind][src]);k=(kind,src)
        if k in take:return take[k]
        if kind=='bufferViews':
            start=q.get('byteOffset',0);span=q['byteLength']
            assert q['buffer']==0 and not q.get('extensions')
            binary.extend(b'\0'*(-len(binary)%4))
            q['byteOffset']=len(binary)
            binary.extend(nb[start:start+span])
        else:
            assert kind in ('accessors','images')
            assert 'sparse' not in q and 'uri' not in q
            q['bufferView']=spill(q['bufferView'],'bufferViews')
        i=len(g[kind]);g[kind].append(q);take[k]=i;return i

    stats={};allowed_meshes=set()
    for name in sorted(GEOM|{STRAP}):
        am=a['nodes'][an[name]]['mesh'];nm=n['nodes'][nn[name]]['mesh']
        assert name in an and name in nn
        old=a['meshes'][am];fresh=n['meshes'][nm]
        allowed_meshes.add(am)
        assert len(old['primitives'])==len(fresh['primitives'])==1
        op,=old['primitives'];src,=fresh['primitives'];dst,=g['meshes'][am]['primitives']
        x=op['attributes'];y=src['attributes']
        assert x.keys()==y.keys(),(name,x,y)
        assert indices(a,b,op)==indices(n,nb,src),(name,'index order')
        assert len(values(a,b,x['POSITION']))==len(values(n,nb,y['POSITION']))
        direct={'JOINTS_0','WEIGHTS_0'} if name==STRAP else {'POSITION','NORMAL'}
        for k in x.keys()-direct:
            assert max_delta(values(a,b,x[k]),values(n,nb,y[k]))<2e-6,(name,k)
        if name in GEOM:
            av=values(a,b,x['POSITION']);nv=values(n,nb,y['POSITION'])
            assert max_delta(av,nv)<.012
            changed=[i for i,(v,w) in enumerate(zip(av,nv)) if max(abs(t-u) for t,u in zip(v,w))>1e-6]
            assert changed and all(av[i][1]>1.50 for i in changed),(name,len(changed))
            stats[name]={'gltf_split_vertices_moved':len(changed),'changed_attributes':sorted(direct)}
        else:
            av=values(a,b,x['POSITION'])
            aj=values(a,b,x['JOINTS_0']);aw=values(a,b,x['WEIGHTS_0'])
            nj=values(n,nb,y['JOINTS_0']);nw=values(n,nb,y['WEIGHTS_0'])
            weights=lambda j,w:{jn[k]:z for k,z in zip(j,w) if z>1e-6}
            changed=[i for i in range(len(av))if weights(aj[i],aw[i])!=weights(nj[i],nw[i])]
            assert changed and all(av[i][1]>.78 for i in changed)
            assert all(set(weights(nj[i],nw[i]))<= {'thigh_r','pelvis'} for i in changed)
            stats[name]={'gltf_split_skin_vertices_changed':len(changed),'changed_attributes':sorted(direct)}
        for k in direct:dst['attributes'][k]=spill(y[k],'accessors')

    pa=lookup(a['materials'],'name');pn=lookup(n['materials'],'name');allowed_mat=set()
    for name in sorted(FACE_MATERIALS):
        i=pa[name];j=pn[name];allowed_mat.add(i)
        key='pbrMetallicRoughness';slot='baseColorTexture'
        original=g['materials'][i][key][slot]
        other=n['materials'][j][key][slot]
        tex=deepcopy(g['textures'][original['index']])
        new_tex=n['textures'][other['index']]
        assert 'extensions' not in tex and 'extensions' not in new_tex
        tex['source']=spill(new_tex['source'],'images')
        original['index']=len(g['textures'])
        g['textures'].append(tex)

    for k in ('nodes','skins','scenes','scene','asset','animations','samplers'):
        assert a[k]==g[k],k
    assert all(x==y for i,(x,y) in enumerate(zip(a['meshes'],g['meshes']))if i not in allowed_meshes)
    assert all(x==y for i,(x,y) in enumerate(zip(a['materials'],g['materials']))if i not in allowed_mat)
    for k in ('images','textures','accessors','bufferViews'):
        assert a[k]==g[k][:len(a[k])],k
    assert bytes(binary[:len(b)])==b
    dump(out,g,binary)
    q,z,sha=read(out);assert q['animations']==a['animations'] and z[:len(b)]==b
    assert len(q['animations'])==53
    out.with_name('exact-d-lock.json').write_text(json.dumps({'original':d_sha,'candidate':sha,'delta_native':ns,
        'old_bin_exact_prefix_bytes':len(b),'appended_bin_bytes':len(z)-len(b),'old_bin_sha256':hashlib.sha256(b).hexdigest(),
        'exact_rig_nodes_inverse_binds':True,'exact_animations':len(q['animations']),'mesh_deltas':stats,
        'only_base_color_material_indices':sorted(FACE_MATERIALS)},indent=2)+'\n')
    print('KAGARI_DF_EXACT_D_LOCK',sha,len(z)-len(b))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
