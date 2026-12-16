"""Graft the Blender 5 output's K_Cape mesh into an exact R2 GLB.
Only cloak geometry/normal/UV/skin/morph accessors and approved cloak weights are replaced. Baseline
binary prefix and every body track, shader, image, joint and other mesh
are untouched, even if the new Blender exporter changes global output.
"""
from bisect import bisect_right
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import struct
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from channels import AIR_WINDOWS

R2="e288dc4c63bf32c91237f89f156eef7350faf00fcfa30fa0386d67236e4addb6"

def read(path):
    raw=path.read_bytes()
    n,j=struct.unpack_from('<II',raw,12)
    bn,bt=struct.unpack_from('<II',raw,n+20)
    assert raw[:4]==b'glTF' and j==0x4e4f534a and bt==0x004e4942 and bn+n+28==len(raw)
    return json.loads(raw[20:20+n]),raw[n+28:],hashlib.sha256(raw).hexdigest()

def encode(path,d,b):
    payload=json.dumps(d,separators=(',',':')).encode()
    payload+=b' '*((-len(payload))%4)
    data=b+b'\0'*((-len(b))%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(payload)+len(data),len(payload),0x4e4f534a)
                     +payload+struct.pack('<II',len(data),0x004e4942)+data)

def node(d,name):
    a,=[x for x in d['nodes'] if x.get('name')==name]
    return a

def components(d,b,i,kind=None):
    a=d['accessors'][i]; view=d['bufferViews'][a['bufferView']]
    offs=a.get('byteOffset',0)+view.get('byteOffset',0)
    formats={5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'}
    fmt='<'+formats[a['componentType']]*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    assert 'sparse' not in a
    if kind:assert a['type']==kind
    size=struct.calcsize(fmt)
    stride=view.get('byteStride',size)
    return [struct.unpack_from(fmt,b,offs+stride*j) for j in range(a['count'])]

def install(rest,native,out):
    d,base,oldsha=read(rest)
    assert oldsha==R2
    r,new,newsha=read(native)
    base_root,b_new=node(d,'K_Cape'),node(r,'K_Cape')
    di,ri=base_root['mesh'],b_new['mesh']
    oldarc,src=d['meshes'][di],r['meshes'][ri]
    assert oldarc['extras']['targetNames']==src['extras']['targetNames']
    dsp,rsp=d['skins'][base_root['skin']],r['skins'][b_new['skin']]
    dn=[d['nodes'][i]['name'] for i in dsp['joints']]
    rn=[r['nodes'][i]['name'] for i in rsp['joints']]
    mapping=[dn.index(n) for n in rn]
    assert len(mapping)==65 and sorted(mapping)==list(range(65))
    dp=components(d,base,dsp['inverseBindMatrices'],'MAT4')
    rp=components(r,new,rsp['inverseBindMatrices'],'MAT4')
    err=max(abs(a-b) for i,j in enumerate(mapping) for a,b in zip(dp[j],rp[i]))
    assert err<3e-6, ('inverse bind frame mismatch',err)
    for k,defaults in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]:
        assert max(abs(a-b)for a,b in zip(base_root.get(k,defaults),b_new.get(k,defaults)))<1e-6
    assert 'matrix' not in base_root and 'matrix' not in b_new
    old_default=deepcopy(oldarc['weights'])
    assert all(float(w)==0 for w in old_default)
    store=bytearray(base)
    views={};access={}
    def new_view(data, template):
        store.extend(b'\0'*((-len(store))%4))
        pos=len(store);store.extend(data)
        m=dict(template,buffer=0,byteLength=len(data),byteOffset=pos)
        i=len(d['bufferViews'])
        d['bufferViews'].append(m)
        return i
    def view(i):
        if i in views:return views[i]
        v=r['bufferViews'][i]
        assert v['buffer']==0 and not v.get('extensions')
        p=v.get('byteOffset',0)
        m=new_view(new[p:p+v['byteLength']],v)
        views[i]=m
        return m
    def acc(i,joints=False):
        key=(i,joints)
        if key in access:return access[key]
        a=deepcopy(r['accessors'][i])
        if joints and mapping!=list(range(65)):
            z=components(r,new,i,'VEC4')
            if a['componentType']==5123:c='H'
            elif a['componentType']==5121:c='B'
            else:raise ValueError(a['componentType'])
            raw=b''.join(struct.pack('<'+c*4,*[mapping[k] for k in row]) for row in z)
            a['bufferView']=new_view(raw,{'target':34962})
            a.pop('byteOffset',None)
            if 'min' in a:a['min']=[min(mapping[row[j]]for row in z)for j in range(4)]
            if 'max' in a:a['max']=[max(mapping[row[j]]for row in z)for j in range(4)]
        else:
            if 'bufferView' in a:a['bufferView']=view(a['bufferView'])
            if 'sparse' in a:
                for k in ('indices','values'):a['sparse'][k]['bufferView']=view(a['sparse'][k]['bufferView'])
        m=len(d['accessors'])
        d['accessors'].append(a)
        access[key]=m
        return m
    material=d['materials'][oldarc['primitives'][0]['material']]['name']
    assert len(oldarc['primitives'])==len(src['primitives'])==1
    new_mesh=deepcopy(src)
    new_mesh['name']=oldarc['name']
    new_mesh['weights']=old_default
    for dst,m in zip(new_mesh['primitives'],src['primitives']):
        name=r['materials'][m['material']]['name']
        assert name==material
        dst['material']=oldarc['primitives'][0]['material']
        dst['indices']=acc(m['indices'])
        dst['attributes']={k:acc(i,k.startswith('JOINTS_')) for k,i in m['attributes'].items()}
        dst['targets']=[{k:acc(i) for k,i in target.items()} for target in m['targets']]
        assert not dst.get('extensions')
    d['meshes'][di]=new_mesh
    adjustable={'Jog_Fwd_Loop','Sword_Attack','Sword_Attack_RM'}|AIR_WINDOWS.keys()
    mapped={a['name']:a for a in r['animations']}
    changed=[]
    for a in d['animations']:
        name=a['name']
        if name not in adjustable:continue
        cap,=[c for c in a['channels'] if c['target']['path']=='weights']
        source=mapped[name]
        cn,=[c for c in source['channels'] if c['target']['path']=='weights']
        sampler=a['samplers'][cap['sampler']]
        src_s=source['samplers'][cn['sampler']]
        bt=[x[0] for x in components(d,base,sampler['input'])]
        nt=[x[0] for x in components(r,new,src_s['input'])]
        assert sampler.get('interpolation','LINEAR')==src_s.get('interpolation','LINEAR')=='LINEAR'
        old_w=[x[0] for x in components(d,base,sampler['output'])]
        new_w=[x[0] for x in components(r,new,src_s['output'])]
        assert len(old_w)==len(bt)*6 and len(new_w)==len(nt)*6
        assert old_w!=new_w, name
        assert abs(bt[0]-nt[0])<2e-6 and abs(bt[-1]-nt[-1])<2e-6, name
        assert all(x<y for x,y in zip(nt,nt[1:])), name
        if name not in AIR_WINDOWS:
            assert bt==nt, name
            assert all(x==y for i,(x,y) in enumerate(zip(old_w,new_w)) if i%6 not in (0,5)),name
        else:
            # Native Blender samples more densely for a formerly neutral
            # channel; all five other morphs must retain the old interpolation.
            for k,t in enumerate(nt):
                j=max(0,min(len(bt)-2,bisect_right(bt,t)-1))
                f=min(1.,max(0.,(t-bt[j])/(bt[j+1]-bt[j])))
                for axis in range(1,6):
                    orig=(1-f)*old_w[j*6+axis]+f*old_w[(j+1)*6+axis]
                    assert abs(orig-new_w[k*6+axis])<4e-6,(name,t,axis,orig,new_w[k*6+axis])
            if bt!=nt:sampler['input']=acc(src_s['input'])
        sampler['output']=acc(src_s['output'])
        changed.append(name)
    assert set(changed)==adjustable
    d['buffers'][0]['byteLength']=len(store)
    encode(out,d,bytes(store))
    g,p,sha=read(out)
    d0,_,__=read(rest)
    # Strong allowlist for JSON + exact binary prefix; old accessor/sampler
    # indices retain their original bytes. No changes to non-cloak streams.
    for k in g:
        if k not in ('accessors','meshes','buffers','bufferViews','animations'):assert g[k]==d0[k],k
    assert set(g)==set(d0)
    assert g['accessors'][:len(d0['accessors'])]==d0['accessors']
    assert g['bufferViews'][:len(d0['bufferViews'])]==d0['bufferViews']
    assert g['meshes'][:di]==d0['meshes'][:di] and g['meshes'][di+1:]==d0['meshes'][di+1:]
    for old,got in zip(d0['animations'],g['animations']):
        assert old['name']==got['name'] and old['channels']==got['channels']
        assert len(old['samplers'])==len(got['samplers'])
        allowed={j['sampler']for j in old['channels'] if j['target']['path']=='weights' and old['name'] in adjustable}
        assert all(a==b for i,(a,b) in enumerate(zip(old['samplers'],got['samplers'])) if i not in allowed)
    assert p[:len(base)]==base
    note={"r2_sha256":oldsha,"native_blender5_sha256":newsha,"candidate_sha256":sha,
          "body_json_and_binary_prefix_unchanged":True,"all_canonical_body_animation_samples_unchanged":True,"cloak_only_weight_curves_updated":changed,
          "cloak_only_mesh_index":di,"max_inverse_bind_difference":err,"joint_id_remap":mapping,
          "kept_material":material,"bones":len(mapping),"clips":len(g['animations'])}
    out.with_name('glb-lock.json').write_text(json.dumps(note,indent=2)+'\n')
    print("GLB_CLOAK_ONLY_OK",sha)

if __name__=='__main__':
    install(*map(Path,sys.argv[1:]))

