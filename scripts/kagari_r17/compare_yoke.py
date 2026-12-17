"""Compare contact pairs over aligned samples. Never infer visibility from counts."""
from pathlib import Path
import sys
import json

def compare(before,after):
    a,b=[json.loads(Path(p).read_text()) for p in (before,after)]
    assert a['bones']==b['bones']==65 and a['clips']==b['clips']==53
    assert a['pairs']==b['pairs'] and a['total_samples']==b['total_samples']==658
    assert [(m['name'],m['samples']) for m in a['motion']]==[(m['name'],m['samples']) for m in b['motion']]
    def counts(doc,key):
        return {(m['name'],stamp):hits[key] for m in doc['motion'] for stamp,hits in m['hits'] if key in hits}
    print('Old:',a['sha256'],'New:',b['sha256'])
    print('pair | rest before/after | poses before/after | triangles before/after | fewer | more | new poses | worst increase')
    for key in a['pairs']:
        left,right=counts(a,key),counts(b,key)
        delta={k:right.get(k,0)-left.get(k,0) for k in set(left)|set(right)}
        worse=sorted((v,k) for k,v in delta.items() if v>0)
        fewer=sum(x<0 for x in delta.values())
        created=set(right)-set(left)
        print(key, a['rest'].get(key,0), b['rest'].get(key,0), len(left),len(right),
              sum(left.values()),sum(right.values()),fewer,len(worse),len(created),
              worse[-1] if worse else '-')
        if created:
            print('new at',sorted(created)[:12])


if __name__=='__main__':
    compare(*sys.argv[1:3])
