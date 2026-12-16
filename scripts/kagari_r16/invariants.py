"""Read-only vertex-by-vertex invariance checks for the shipped R16 GLB."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_face_e'))
from finalize import read, values


def check(a_path,b_path):
    a,x,h=read(a_path)
    b,y,k=read(b_path)
    assert h=='ecd6334f9c86834e480f7ea7a1f1417d22661a6ef53c4a2440bae45ca4bd9095'
    assert a['skins']==b['skins'] and a['nodes']==b['nodes']
    assert a['animations']==b['animations']
    report={'source':h,'candidate':k,'unchanged_skins_and_clips':True,'meshes':{}}
    for node in a['nodes']:
        if 'mesh' not in node:
            continue
        name=node['name']
        index=node['mesh']
        affected=0
        low=float('inf')
        for i,p in enumerate(a['meshes'][index]['primitives']):
            q=b['meshes'][index]['primitives'][i]
            assert p.keys()==q.keys() and p['attributes']==q['attributes']
            attr=p['attributes']
            assert values(a,x,p['indices'])==values(b,y,q['indices'])
            for key,j in attr.items():
                if key not in ('NORMAL','POSITION'):
                    assert values(a,x,j)==values(b,y,j)
            base=values(a,x,attr['POSITION'])
            now=values(b,y,attr['POSITION'])
            n0=values(a,x,attr['NORMAL'])
            n1=values(b,y,attr['NORMAL'])
            assert len(base)==len(now)==len(n0)==len(n1)
            for old,new,v,w in zip(base,now,n0,n1):
                if old==new and v==w:
                    continue
                affected+=1
                low=min(low,old[1])
                assert name in ('K_Mantle','Superhero_Female','Eyebrows')
                if name=='Superhero_Female':
                    assert old[1]>1.620
                if name=='Eyebrows':
                    assert old[1]>1.665
            assert p.get('targets')==q.get('targets')
        report['meshes'][name]={'rows_changed':affected,'lowest_original_m':low if affected else None}
    return report


if __name__=='__main__':
    report=check(*map(Path,sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(report,indent=2)+'\n')
    print('R16_INVARIANTS',report['candidate'],{k:v for k,v in report['meshes'].items() if v['rows_changed']})
