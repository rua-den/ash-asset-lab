"""Keep every F animation and bind byte. Transplant four visual mesh payloads."""
import copy,hashlib,json,struct,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_goal_combat'))
from graft import read,dense,dump,max_delta

BASE='b7d4bb6a8b01af59a7604bb022651b90f05011986d324450b5c489a01f78b627'
VISUAL={'K_Mantle','K_MantleLap','K_Collar','K_Cape'}

def main(baseline,native,out):
    a,b,sha=read(baseline)
    n,nb,nsha=read(native)
    assert sha==BASE
    assert len(a['animations'])==53
    v=copy.deepcopy(a);bin=bytearray(b)
    fn={x['name']:x for x in a['nodes']}
    nn={x['name']:x for x in n['nodes']}
    assert fn.keys()==nn.keys() and len(fn)==88
    xs,=a['skins'];ns,=n['skins']
    assert len(xs['joints'])==65
    names=lambda d,skin:[d['nodes'][j]['name']for j in skin['joints']]
    assert names(a,xs)==names(n,ns)
    assert max_delta(dense(a,b,xs['inverseBindMatrices'],'MAT4'),
                     dense(n,nb,ns['inverseBindMatrices'],'MAT4'))<2e-6
    def append(bank,obj):
        i=len(v[bank]);v[bank].append(obj);return i
    seen={};views={}
    def add_view(i):
        if i not in views:
            meta=n['bufferViews'][i]
            start=meta.get('byteOffset',0);count=meta['byteLength']
            assert meta['buffer']==0 and 'extensions' not in meta
            bin.extend(b'\0'*(-len(bin)%4));off=len(bin)
            bin.extend(nb[start:start+count])
            views[i]=append('bufferViews',dict(meta,byteOffset=off))
        return views[i]
    def add_acc(i):
        if i not in seen:
            ac=copy.deepcopy(n['accessors'][i])
            if 'bufferView' in ac:ac['bufferView']=add_view(ac['bufferView'])
            for z in ac.get('sparse',{}):
                if z in ('indices','values'):ac['sparse'][z]['bufferView']=add_view(ac['sparse'][z]['bufferView'])
            seen[i]=append('accessors',ac)
        return seen[i]
    def accessor_sig(ac):
        return ac['type'],ac['count'],ac['componentType']
    report={}
    chosen=[]
    for name in sorted(VISUAL):
        l,m=fn[name],nn[name]
        idx=l['mesh']
        chosen.append(idx)
        lhs=a['meshes'][idx];rhs=n['meshes'][m['mesh']]
        assert lhs.get('extras')==rhs.get('extras'),name
        assert len(lhs['primitives'])==len(rhs['primitives']),name
        new_mesh=copy.deepcopy(lhs)
        stream_count=0
        for p,q in zip(new_mesh['primitives'],rhs['primitives']):
            assert a['materials'][p['material']]['name']==n['materials'][q['material']]['name'],name
            assert p.get('mode',4)==q.get('mode',4)==4
            assert p['attributes'].keys()==q['attributes'].keys() and all(t in p['attributes'] for t in ('POSITION','JOINTS_0','WEIGHTS_0','TEXCOORD_0'))
            assert accessor_sig(a['accessors'][p['indices']])==accessor_sig(n['accessors'][q['indices']]),name
            # The new morph can change Blender's vertex split order. Copy the
            # complete normalized primitive bundle while retaining exact F material.
            p['indices']=add_acc(q['indices'])
            p['attributes']={k:add_acc(v)for k,v in q['attributes'].items()}
            if 'targets' in p:
                assert len(p['targets'])==len(q['targets'])
                assert all(x.keys()==y.keys()for x,y in zip(p['targets'],q['targets']))
                p['targets']=[{k:add_acc(i)for k,i in t.items()}for t in q['targets']]
            stream_count+=1
        v['meshes'][idx]=new_mesh
        report[name]={'primitive_count':stream_count,
            'original_materials':True,'morph_targets':lhs.get('extras',{}).get('targetNames',[])}
    for k in ('asset','nodes','skins','scenes','scene','animations','materials','images','textures','samplers'):
        assert v[k]==a[k],k
    assert all(orig==cur for j,(orig,cur) in enumerate(zip(a['meshes'],v['meshes'])) if j not in chosen)
    for k in ('bufferViews','accessors'):assert v[k][:len(a[k])]==a[k],k
    assert bytes(bin[:len(b)])==b
    dump(out,v,bin)
    yy,bb,dig=read(out)
    assert yy['animations']==a['animations'] and bb[:len(b)]==b
    r={'model_sha256':dig,'f_baseline_sha256':sha,'native_sha256':nsha,
       'all_53_existing_f_animation_json_and_binary_contents_exact':True,
       'exact_joint_topology_skin_inverse_binds':True,'original_material_descriptors_retained':True,
       'non_target_mesh_descriptors_exact':True,'meshes':report,'stream_append_bytes':len(bb)-len(b)}
    out.with_name('exact-f-lock.json').write_text(json.dumps(r,indent=2)+'\n')
    print('KGR_V2_GLTF_LOCKED',dig,len(bb)-len(b),'new geometry bytes',flush=True)

if __name__=='__main__':
    paths=list(map(Path,sys.argv[1:]))
    assert not paths[2].exists()
    main(*paths)
