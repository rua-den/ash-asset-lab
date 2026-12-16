"""Append checked Blender animation data to exact locked V1.2 GLB.

38-byte adjustments not assumed: use only parsed glTF data. Keep all original
nodes, skin, animations, and bytes. Optionally swap only allowlisted garment
mesh/material descriptors for the chosen look; all weights/inverse binds lock.
"""
import copy
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
from choreography import MOVES

BASE='cefaa0ff0883c65b298cccd94b23f38f06aa5cef75516f5c2b3bfc5391001750'
LOOK={'K_Hood','K_Collar','K_Mantle','K_MantleLap','K_Outfit','K_Tailoring',
      'K_TunicPanels','K_TrouserDetail','K_Filigree','K_Wraps','K_Boots','K_BootWelts','K_Cape'}

def read(path):
    raw=path.read_bytes()
    m,v,s,n,chunk=struct.unpack_from('<4sIIII',raw)
    assert (m,v,s,chunk)==(b'glTF',2,len(raw),0x4e4f534a)
    count,t=struct.unpack_from('<II',raw,20+n)
    assert count+28+n==len(raw) and t==0x004e4942
    return json.loads(raw[20:20+n]),raw[28+n:],hashlib.sha256(raw).hexdigest()

def dump(path,g,b):
    g['buffers'][0]['byteLength']=len(b)
    j=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    j+=b' '*(-len(j)%4)
    b=bytes(b)+b'\0'*(-len(b)%4)
    path.write_bytes(struct.pack('<4sIIII',b'glTF',2,len(j)+len(b)+28,len(j),0x4e4f534a)
                     +j+struct.pack('<II',len(b),0x004e4942)+b)

def dense(d,b,i,expected):
    a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
    size={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[expected]
    assert a['type']==expected and a['componentType']==5126 and 'sparse' not in a
    stride=v.get('byteStride',4*size);offset=v.get('byteOffset',0)+a.get('byteOffset',0)
    return [struct.unpack_from('<'+'f'*size,b,offset+j*stride) for j in range(a['count'])]

def max_delta(a,b):
    assert len(a)==len(b)
    return max((abs(u-v) for x,y in zip(a,b) for u,v in zip(x,y)),default=0.)

def run(source,native,path,with_look):
    a,b,sha=read(source);n,nb,nsha=read(native)
    assert sha==BASE and with_look
    g=copy.deepcopy(a);out=bytearray(b)
    old={x['name']:i for i,x in enumerate(a['nodes'])}
    new={x['name']:i for i,x in enumerate(n['nodes'])}
    assert old.keys()==new.keys() and len(old)==len(a['nodes'])==88
    ns,=n['skins'];bs,=a['skins']
    names=lambda d,s:[d['nodes'][j]['name'] for j in s['joints']]
    rig=names(a,bs)
    assert names(n,ns)==rig and len(rig)==65
    assert max_delta(dense(a,b,bs['inverseBindMatrices'],'MAT4'),dense(n,nb,ns['inverseBindMatrices'],'MAT4'))<2e-6
    for name in old:
        x,y=a['nodes'][old[name]],n['nodes'][new[name]]
        for k,default in [('translation',[0.,0.,0.]),('rotation',[0.,0.,0.,1.]),('scale',[1.,1.,1.])]:
            assert max(abs(u-v) for u,v in zip(x.get(k,default),y.get(k,default)))<2e-5,(name,k,x,y)
        assert [a['nodes'][k]['name'] for k in x.get('children',[])]==[n['nodes'][k]['name'] for k in y.get('children',[])],name
    mapping={}
    def append(kind,x):
        rows=g.setdefault(kind,[]);i=len(rows);rows.append(x);return i
    def embed(raw,meta=None):
        out.extend(b'\0'*(-len(out)%4));p=len(out);out.extend(raw)
        return append('bufferViews',dict(meta or {},buffer=0,byteOffset=p,byteLength=len(raw)))
    def import_row(kind,i):
        t=(kind,i)
        if t in mapping:return mapping[t]
        x=copy.deepcopy(n[kind][i]);ident=None
        if kind=='bufferViews':
            off=x.get('byteOffset',0)
            assert x['buffer']==0 and 'extensions' not in x
            ident=embed(nb[off:off+x['byteLength']],x)
        if kind=='accessors':
            if 'bufferView' in x:x['bufferView']=import_row('bufferViews',x['bufferView'])
            if 'sparse' in x:
                for k in ('indices','values'):
                    sub=x['sparse'][k];sub['bufferView']=import_row('bufferViews',sub['bufferView'])
        if kind=='images':
            assert 'uri' not in x
            x['bufferView']=import_row('bufferViews',x['bufferView'])
        if kind=='textures':
            assert 'extensions' not in x
            x['source']=import_row('images',x['source'])
            if 'sampler' in x:x['sampler']=import_row('samplers',x['sampler'])
        if kind=='materials':
            def patch(d):
                for k,v in d.items():
                    if not isinstance(v,dict):continue
                    if k.endswith('Texture') and 'index' in v:v['index']=import_row('textures',v['index'])
                    else:patch(v)
                    if k=='extensions':
                        for e in v:
                            if e not in g.setdefault('extensionsUsed',[]):g['extensionsUsed'].append(e)
            patch(x)
        if kind=='samplers' and x in g.get(kind,[]):ident=g[kind].index(x)
        if ident is None:ident=append(kind,x)
        mapping[t]=ident
        return ident

    if with_look:
        for name in sorted(LOOK):
            mine=a['nodes'][old[name]]['mesh']
            z=copy.deepcopy(n['meshes'][n['nodes'][new[name]]['mesh']])
            zz=a['meshes'][mine]
            assert z['name']==zz['name'] or name=='K_Cape',(name,z['name'],zz['name'])
            assert len(z['primitives'])==len(zz['primitives'])
            if name in ('K_Mantle','K_Outfit'):
                target='ShoulderLift' if name=='K_Mantle' else 'SleeveTuck'
                assert z['extras']['targetNames']==['KGR_'+target+'_L','KGR_'+target+'_R']
                z['weights']=[0.,0.]
            else:assert z.get('extras')==zz.get('extras')
            z['name']=zz['name']
            if 'weights' in zz:z['weights']=zz['weights']
            for p,q in zip(z['primitives'],zz['primitives']):
                assert set(p['attributes'])==set(q['attributes']),name
                assert len(p.get('targets',[]))==(2 if name in ('K_Mantle','K_Outfit') else len(q.get('targets',[]))),name
                p['indices']=import_row('accessors',p['indices'])
                p['material']=import_row('materials',p['material'])
                p['attributes']={k:import_row('accessors',i) for k,i in p['attributes'].items()}
                if 'targets'in p:
                    p['targets']=[{k:import_row('accessors',i) for k,i in target.items()} for target in p['targets']]
            g['meshes'][mine]=z
    assert len(a['animations'])==45 and len(n['animations'])==8
    assert set(MOVES)=={an['name'] for an in n['animations']}
    rec={}
    for anim in n['animations']:
        sample=MOVES[anim['name']]['end']+1
        fresh=copy.deepcopy(anim)
        region=set();time={}
        for c in fresh['channels']:
            t=c['target'];name=n['nodes'][t['node']]['name'];path_=t['path']
            assert (name,path_) not in region and (name in rig or (path_=='weights' and name in ('K_Cape','K_Mantle','K_Outfit')))
            region.add((name,path_));t['node']=old[name]
        assert len(region)==(65*3+3)
        for s in fresh['samplers']:
            assert s.get('interpolation','LINEAR')=='LINEAR'
            source_time=s['input']
            if source_time not in time:
                t0=dense(n,nb,source_time,'SCALAR')
                assert len(t0)==sample
                assert max(abs(t[0]-(k+1)/30.) for k,t in enumerate(t0))<3e-6
                value=[k/30. for k in range(sample)]
                time[source_time]=append('accessors',{
                    'bufferView':embed(struct.pack('<'+'f'*sample,*value)),
                    'componentType':5126,'count':sample,'max':[value[-1]],'min':[0.],'type':'SCALAR'})
            s['input']=time[source_time]
            s['output']=import_row('accessors',s['output'])
        g['animations'].append(fresh)
        rec[anim['name']]={'samples_30fps':sample,'duration_s':(sample-1)/30.,'tracks':len(region)}
    assert len(g['animations'])==53 and g['animations'][:45]==a['animations']
    for k in ('nodes','skins','scenes','scene','asset'):
        assert g[k]==a[k],k
    for k in ('accessors','bufferViews','materials','images','textures','samplers'):
        assert g[k][:len(a[k])]==a[k],k
    assert bytes(out[:len(b)])==b
    changed=[a['nodes'][old[name]]['mesh'] for name in LOOK] if with_look else []
    assert all(g['meshes'][i]==a['meshes'][i] for i in range(len(a['meshes'])) if i not in changed)
    dump(path,g,out)
    q,exact,ds=read(path)
    assert q['animations'][:45]==a['animations'] and exact[:len(b)]==b
    (path.parent/'glb-lock.json').write_text(json.dumps({
        'baseline_sha256':sha,'native_sha256':nsha,'candidate_sha256':ds,
        'original_animation_json_and_binary_prefix_identical':True,
        'joints':65,'original_clips':45,'new_clips':rec,
        'visual_edit_nodes_allowlist':sorted(LOOK) if with_look else []},indent=2)+'\n')
    print('KGR_EXACT_GLTF',ds,len(rec),'new; 45 original clips byte-preserved')

if __name__=='__main__':
    paths=list(map(Path,sys.argv[1:4]))
    assert not paths[2].exists()
    run(*paths,'--look' in sys.argv[4:])
