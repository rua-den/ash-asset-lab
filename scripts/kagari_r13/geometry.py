"""Read-only preflight for R12 → R13. Compare indexed corners, not Blender row order.
A negative dot identifies a large local rotation, not necessarily a true inversion.
"""
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_face_e'))
from finalize import read, values

R12 = '83b8cc7003ae4a39c23543dc946f62440d13827a6aa478f6209884e66290a614'


def compare(base, candidate):
    if not __debug__:
        raise ValueError('Run with assertions')
    a,b,source=read(base)
    g,h,digest=read(candidate)
    assert source == R12
    for field in ('animations','skins','nodes','scenes'):
        assert a[field] == g[field]
    names=[a['nodes'][j]['name'] for j in a['skins'][0]['joints']]
    assert len(names)==len(set(names))==65
    report={'source':source,'candidate':digest,'triangles':0,'material_changes':{},'streams':{}}

    def get(doc,data,p):
        corner=np.array(values(doc,data,p['indices']),dtype=int).ravel()
        attrs=p['attributes']
        x={key:np.array(values(doc,data,z))[corner] for key,z in attrs.items()}
        assert np.isfinite(x['POSITION']).all()
        u=x['POSITION'].reshape(-1,3,3)
        w=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
        return x,w

    for node in a['nodes']:
        m=node.get('mesh')
        if m is None:
            continue
        name=node['name']
        old,new=(d['meshes'][m]['primitives'] for d in (a,g))
        assert len(old)==len(new)
        for i,(p,q) in enumerate(zip(old,new)):
            key=f'{name}:{i}'
            if p['material']!=q['material'] or a['materials'][p['material']]!=g['materials'][q['material']]:
                edited=g['materials'][q['material']]['name']
                assert edited.startswith('KGR_R13_') and name in {
                    'Eyebrows','K_Hood','K_Mantle','K_MantleLap','K_Collar','K_TunicPanels','K_Tailoring','K_Wraps','K_Gloves'}
                report['material_changes'][key]=edited
            x,w=get(a,b,p)
            y,v=get(g,h,q)
            report['triangles']+=len(v)
            if len(v)>len(w):
                assert (name,i) in (('K_Hood',2),('K_Hair',0))
                assert (np.linalg.norm(v[len(w):],axis=1)>1.e-12).all()
                head=names.index('Head')
                start=3*len(w)
                joints=y['JOINTS_0'][start:]
                weights=y['WEIGHTS_0'][start:]
                assert np.allclose((weights*(joints==head)).sum(axis=1),1.,rtol=1e-6)
                assert np.isfinite(y['TEXCOORD_0'][start:]).all()
                report.setdefault('added_faces',{})[key]=len(v)-len(w)
                v=v[:len(w)]
                y={k:vals[:start] for k,vals in y.items()}
            assert x.keys()==y.keys() and w.shape==v.shape
            assert np.max(np.abs(x['TEXCOORD_0']-y['TEXCOORD_0'])) < 1.e-6
            max_shift=0.
            for j in range(0,len(x['JOINTS_0']),8192):
                def weights(z):
                    js=z['JOINTS_0'][j:j+8192]
                    ws=z['WEIGHTS_0'][j:j+8192]
                    data=np.zeros((len(js),65))
                    for k in range(4):
                        data[np.arange(len(js)),js[:,k].astype(int)]+=ws[:,k]
                    return data
                old_skin,new_skin=weights(x),weights(y)
                shift=np.abs(old_skin-new_skin)
                max_shift=max(max_shift,float(np.max(shift)))
                assert max_shift<1.e-5
            diff=np.linalg.norm(x['POSITION']-y['POSITION'],axis=1)
            if diff.max()<1.e-6:
                continue
            assert name in ('K_Hair','K_Hood','Superhero_Female')
            l,r=np.linalg.norm(w,axis=1),np.linalg.norm(v,axis=1)
            valid=l>1.e-12
            dots=(w*v).sum(axis=1)
            flips=valid & (dots<0.)
            collapse=valid & (r<1.e-12)
            ratio=r[valid]/l[valid]
            item={'peak_skin_transfer':max_shift,'triangles':len(w),'shift_max_mm':float(diff.max()*1000.),
                  'new_degenerate':int(collapse.sum()),'turns_over_90':int(flips.sum()),
                  'min_relative_area':float(ratio.min()),'max_relative_area':float(ratio.max())}
            if flips.any():
                item['inspect_mm_xyz']=np.round(x['POSITION'].reshape(-1,3,3)[flips].mean(axis=1)[:10]*1000.,2).tolist()
            report['streams'][key]=item
    assert 68312 < report['triangles'] <= 69900
    return report


if __name__=='__main__':
    doc=compare(*map(Path,sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(doc,indent=2)+'\n')
    print('GEOMETRY',doc['candidate'],doc['triangles'])
    for k,m in doc['streams'].items():
        if m['turns_over_90'] or m['new_degenerate'] or m['min_relative_area']<.35:
            print(k,m)
