"""Read-only preflight for R16 → R17. Compare indexed corners, not Blender row order.
A negative dot identifies a large local rotation, not necessarily a true inversion.
"""
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_face_e'))
from finalize import read, values

R16 = 'cbf58c0e72ea8d59dadc564836b61d65bd3b87cef4dd74fceba3561549f2ab5d'


def compare(base, candidate):
    if not __debug__:
        raise ValueError('Run with assertions')
    a,b,source=read(base)
    g,h,digest=read(candidate)
    assert source == R16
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
                assert edited.startswith('KGR_R17_') and name in {'K_Mantle','K_Collar','K_Hood','K_MantleLap','K_Cape','K_Boots','K_BootWelts','K_Belt','Superhero_Female'}
                report['material_changes'][key]=edited
            x,w=get(a,b,p)
            y,v=get(g,h,q)
            report['triangles']+=len(v)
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
            assert diff.max()==0 and np.array_equal(w,v) and max_shift==0
            assert np.array_equal(x['TEXCOORD_0'],y['TEXCOORD_0'])
            assert np.array_equal(x['NORMAL'],y['NORMAL'])
            report['streams'][key]={'triangles':len(w),'new_degenerate':0,
                                     'turns_over_90':0,'max_displacement':float(diff.max())}
    assert report['triangles'] == 69542
    return report


if __name__=='__main__':
    doc=compare(*map(Path,sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(doc,indent=2)+'\n')
    print('GEOMETRY',doc['candidate'],doc['triangles'])
