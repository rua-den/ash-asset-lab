"""Replace only exact locked V1.2 cape geometry/material/shape streams in GLB."""
from bisect import bisect_right
from copy import deepcopy
import hashlib,json,struct,sys
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_cloak_v11'))
s=spec_from_file_location('GLB_LOCKED_UTIL',HERE.parent/'kagari_cloak_v11'/'graft.py')
U=module_from_spec(s);s.loader.exec_module(U)

BASE='678f5e4bd65c28c9bcd81bd91567a04a3d518d263421406946737888d66cb684'
CORRECTIVES=['V12_UpperGuard','V12_ReachingGuard','V12_FastCurtain']
ALLOW=[{'Death01','Pistol_Reload'},{'PickUp_Table'},{'Sprint_Loop'}]

def run(base,native,out):
    d,b,bs=U.read(base)
    r,n,ns=U.read(native)
    assert bs==BASE
    rd=deepcopy(d);data=bytearray(b)
    z0=U.node(d,'K_Cape');z1=U.node(r,'K_Cape')
    k=z0['mesh'];old=d['meshes'][k];new=r['meshes'][z1['mesh']]
    original=old['extras']['targetNames']
    assert len(original)==6 and new['extras']['targetNames']==original+CORRECTIVES
    assert list(z0.get('matrix',[]))==list(z1.get('matrix',[]))==[]
    for key,v in [('translation',[0.,0.,0.]),('rotation',[0.,0.,0.,1.]),('scale',[1.,1.,1.])]:
        assert max(abs(a-b) for a,b in zip(z0.get(key,v),z1.get(key,v)))<1e-6
    j0,j1=d['skins'][z0['skin']],r['skins'][z1['skin']]
    assert [d['nodes'][j]['name']for j in j0['joints']]==[r['nodes'][j]['name']for j in j1['joints']]
    assert len(j0['joints'])==65
    ib0=U.components(d,b,j0['inverseBindMatrices'],'MAT4')
    ib1=U.components(r,n,j1['inverseBindMatrices'],'MAT4')
    assert max(abs(x-y) for a,e in zip(ib0,ib1) for x,y in zip(a,e))<2e-6

    def embed(raw,meta):
        data.extend(b'\0'*(-len(data)%4))
        o=len(data);data.extend(raw)
        rd['bufferViews'].append(dict(meta,buffer=0,byteOffset=o,byteLength=len(raw)))
        return len(rd['bufferViews'])-1
    look={}
    def view(i):
        if i not in look:
            a=r['bufferViews'][i];u=a.get('byteOffset',0)
            assert a['buffer']==0 and 'extensions' not in a
            look[i]=embed(n[u:u+a['byteLength']],a)
        return look[i]
    ind={}
    def acc(i):
        if i not in ind:
            a=deepcopy(r['accessors'][i])
            if 'bufferView' in a:a['bufferView']=view(a['bufferView'])
            if 'sparse' in a:
                for key in ('indices','values'):a['sparse'][key]['bufferView']=view(a['sparse'][key]['bufferView'])
            rd['accessors'].append(a);ind[i]=len(rd['accessors'])-1
        return ind[i]
    copies={}
    def resource(kind,idx):
        key=(kind,idx)
        if key in copies:return copies[key]
        o=deepcopy(r[kind][idx])
        if kind=='textures':
            assert 'extensions' not in o
            if 'sampler' in o:o['sampler']=resource('samplers',o['sampler'])
            o['source']=resource('images',o['source'])
        elif kind=='images':
            assert 'uri' not in o and o['mimeType'] in ('image/png','image/jpeg')
            o['bufferView']=view(o['bufferView'])
        a=rd.setdefault(kind,[])
        if kind in ('textures','samplers') and o in a:
            z=a.index(o)
        else:
            a.append(o);z=len(a)-1
        copies[key]=z
        return z
    def patch_tids(o):
        for k,v in o.items():
            if k.endswith('Texture') and isinstance(v,dict) and 'index' in v:
                assert v.get('texCoord',0)==0
                v['index']=resource('textures',v['index'])
            elif k=='extensions':
                for e in v:
                    if e not in rd.setdefault('extensionsUsed',[]):rd['extensionsUsed'].append(e)
                patch_tids(v)
            elif isinstance(v,dict):patch_tids(v)

    cap=deepcopy(new)
    cap['name']=old['name']
    assert len(cap['primitives'])==len(old['primitives'])==1
    assert len(cap['weights'])==9 and not any(old['weights'])
    # A native export after enabling all tracks may copy the evaluated
    # rest-screen preview weights into defaults; keep the locked neutral
    # defaults and use the actual output animation channels below.
    cap['weights']=old['weights']+[0.]*3
    p=cap['primitives'][0];op=old['primitives'][0]
    mat=deepcopy(r['materials'][p['material']])
    assert mat['name']=='K_Cape_V12_Burgundy_Weave' and mat.get('doubleSided')==True
    patch_tids(mat)
    rd['materials'].append(mat)
    p['material']=len(rd['materials'])-1
    assert set(p['attributes'])==set(op['attributes'])
    p['indices']=acc(p['indices'])
    p['attributes']={k0:acc(v)for k0,v in p['attributes'].items()}
    p['targets']=[{k0:acc(v)for k0,v in q.items()}for q in p['targets']]
    rd['meshes'][k]=cap

    def weights(a,all_nodes,n0):
        channel,=[x for x in a['channels'] if x['target']['path']=='weights']
        assert all_nodes[channel['target']['node']].get('name')==n0
        return a['samplers'][channel['sampler']]
    def scalars(k0,bin,i):
        return [v[0] for v in U.components(k0,bin,i,'SCALAR')]
    modifies={}
    worst_equivalence=0.
    new_acts={a['name']:a for a in r['animations']}
    for a,a0 in zip(rd['animations'],d['animations']):
        name=a0['name'];assert name==a['name']
        o=weights(a0,d['nodes'],'K_Cape')
        z=weights(new_acts[name],r['nodes'],'K_Cape')
        sm=weights(a,rd['nodes'],'K_Cape')
        ot=scalars(d,b,o['input']);nt=scalars(r,n,z['input'])
        ov=scalars(d,b,o['output']);nv=scalars(r,n,z['output'])
        assert o.get('interpolation','LINEAR')==z.get('interpolation','LINEAR')=='LINEAR'
        assert len(ot)*6==len(ov) and len(nt)*9==len(nv)
        assert abs(ot[0]-nt[0])<3e-6 and abs(ot[-1]-nt[-1])<3e-6,(name,ot[-1],nt[-1])
        assert all(x<y for x,y in zip(nt,nt[1:]))
        for m,t in enumerate(nt):
            i=max(0,min(len(ot)-2,bisect_right(ot,t)-1))
            w=max(0.,min(1.,(t-ot[i])/(ot[i+1]-ot[i])))
            oldrow=[(1-w)*ov[i*6+j]+w*ov[(i+1)*6+j]for j in range(6)]
            greatest=max(abs(x-y)for x,y in zip(oldrow,nv[m*9:m*9+6]))
            worst_equivalence=max(worst_equivalence,greatest)
            assert greatest<5e-5,(name,m,greatest)
            for j in range(3):
                v=nv[m*9+6+j]
                assert -1e-5<=v<=1.00001
                if abs(v)>1e-5:
                    assert name in ALLOW[j],(name,j,m,v)
                    modifies.setdefault(name,set()).add(CORRECTIVES[j])
        sm['output']=acc(z['output'])
        if ot!=nt:sm['input']=acc(z['input'])
    assert set(modifies)==set.union(*ALLOW),modifies
    rd['buffers'][0]['byteLength']=len(data)
    U.encode(out,rd,bytes(data))
    z,p,sha=U.read(out)
    for key in ('nodes','skins','scenes','scene','asset'):
        assert z[key]==d[key],key
    for key in ('accessors','bufferViews','materials','images','textures','samplers'):
        assert z[key][:len(d[key])]==d[key],key
    assert z['meshes'][:k]==d['meshes'][:k] and z['meshes'][k+1:]==d['meshes'][k+1:]
    assert p[:len(b)]==b
    for x,y in zip(d['animations'],z['animations']):
        assert x['name']==y['name'] and x['channels']==y['channels']
        protected={c['sampler'] for c in x['channels'] if c['target']['path']!='weights'}
        assert all(x['samplers'][j]==y['samplers'][j] for j in protected)
    rec={'baseline_sha256':bs,'native_export_sha256':ns,'candidate_sha256':sha,
        'unchanged_non_cape_meshes_materials_textures_and_binary_prefix':True,
        'unchanged_base_skeleton_and_all_non_cape_animation_streams':True,
        'original_six_morph_weight_stream_worst_interpolation_error':worst_equivalence,
        'new_cloak_only_animation_channels':{k:sorted(v)for k,v in modifies.items()},
        'new_cape_material_slots':1,'bones':65,'clips':len(z['animations'])}
    out.with_name('v12-glb-lock.json').write_text(json.dumps(rec,indent=2)+'\n')
    print("V12_GLTF_LOCK_OK",sha,flush=True)

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
