"""Graft the new shoulder mesh and only 8×11 authorized lower-body tracks."""
from copy import deepcopy
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_goal_combat'),str(HERE)]
from graft import read,dense,dump,max_delta
from choreography import MOVES

SHA='c5ca2434ddaeaeab86d33df361e5495bcfc9e47e4bc30dbfb77cc9b172207884'
LEGS={n+'_'+s for s in ('l','r') for n in ('thigh','calf','foot','ball','ball_leaf')}
ALLOWED={(k,'rotation') for k in LEGS}|{('pelvis','translation')}

def graft(old,native,out):
    a,orig,s=read(old);n,b,ns=read(native)
    assert s==SHA
    assert len(a['animations'])==53 and len(n['animations'])==8
    g=deepcopy(a);binary=bytearray(orig)
    fa={v['name']:v for v in a['nodes']}
    na={v['name']:v for v in n['nodes']}
    assert len(fa)==len(na)==88 and fa.keys()==na.keys()
    os=a['skins'][0];zs=n['skins'][0]
    assert [a['nodes'][i]['name'] for i in os['joints']]==[n['nodes'][i]['name'] for i in zs['joints']]
    assert max_delta(dense(a,orig,os['inverseBindMatrices'],'MAT4'),dense(n,b,zs['inverseBindMatrices'],'MAT4'))<2e-6
    cache={}
    def cp(kind,i):
        k=(kind,i)
        if k in cache:return cache[k]
        r=deepcopy(n[kind][i])
        if kind=='bufferViews':
            assert r['buffer']==0 and 'extensions' not in r
            q=r.get('byteOffset',0);size=r['byteLength']
            binary.extend(b'\0'*(-len(binary)%4))
            r['byteOffset']=len(binary);binary.extend(b[q:q+size])
        else:
            if 'bufferView' in r:r['bufferView']=cp('bufferViews',r['bufferView'])
            for typ,fields in r.get('sparse',{}).items():
                if typ in ('indices','values'):fields['bufferView']=cp('bufferViews',fields['bufferView'])
        j=len(g[kind]);g[kind].append(r);cache[k]=j
        return j
    node='K_Mantle'
    idx=fa[node]['mesh']
    x=deepcopy(n['meshes'][na[node]['mesh']])
    prior=a['meshes'][idx]
    assert x.get('extras')==prior.get('extras')
    x['weights']=prior['weights']
    oldmat={a['materials'][p['material']]['name']:p['material'] for p in prior['primitives']}
    for p in x['primitives']:
        p['material']=oldmat[n['materials'][p['material']]['name']]
        assert {'POSITION','WEIGHTS_0','JOINTS_0','TEXCOORD_0'}.issubset(p['attributes'])
        p['attributes']={q:cp('accessors',i) for q,i in p['attributes'].items()}
        p['indices']=cp('accessors',p['indices'])
        p['targets']=[{q:cp('accessors',i) for q,i in c.items()}for c in p['targets']]
    g['meshes'][idx]=x
    maps={v['name']:v for v in n['animations']}
    changes={}
    for old_an,new_an in zip(a['animations'],g['animations']):
        name=old_an['name']
        if name not in MOVES:
            assert old_an==new_an
            continue
        src=maps[name]
        channels=lambda z,d:{(d['nodes'][v['target']['node']]['name'],v['target']['path']):v['sampler'] for v in z['channels']}
        oc=channels(old_an,a);nc=channels(src,n)
        assert oc.keys()==nc.keys()
        assert all(sum(1 for k,v in oc.items() if v==oc[q])==1 for q in ALLOWED)
        for q in sorted(ALLOWED):
            t=src['samplers'][nc[q]]
            u=new_an['samplers'][oc[q]]
            w=dense(a,orig,u['input'],'SCALAR')
            r=dense(n,b,t['input'],'SCALAR')
            assert len(w)==len(r)==MOVES[name]['end']+1
            assert max(abs((x[0]-r[0][0])-y[0]) for x,y in zip(r,w))<3e-6
            assert u.get('interpolation','LINEAR')==t.get('interpolation','LINEAR')=='LINEAR'
            assert a['accessors'][u['output']]['count']==n['accessors'][t['output']]['count']
            u['output']=cp('accessors',t['output'])
        for q in oc.keys()-ALLOWED:assert old_an['samplers'][oc[q]]==new_an['samplers'][oc[q]],(name,q)
        changes[name]=[list(q)for q in sorted(ALLOWED)]
    for k in ('materials','textures','images','samplers','nodes','skins','scenes','scene','asset'):assert a[k]==g[k],k
    assert all(p==q for i,(p,q)in enumerate(zip(a['meshes'],g['meshes']))if i!=idx)
    assert bytes(binary[:len(orig)])==orig
    dump(out,g,binary)
    q,final,sha=read(out)
    assert final[:len(orig)]==orig
    out.with_name('exact-k-lock.json').write_text(json.dumps({'candidate_sha256':sha,'original_sha256':s,'native_sha256':ns,
        'old_45_clips_untouched':True,'8_upper_and_cloth_channels_untouched':True,'new_topology_mesh':'K_Mantle',
        'source_textures_materials_preserved':True,'changed_only':changes},indent=2)+'\n')
    print('KGR_EXACT_K_LOCK',sha,flush=True)
if __name__=='__main__':graft(*map(Path,sys.argv[1:]))
