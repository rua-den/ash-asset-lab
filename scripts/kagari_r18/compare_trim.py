"""Read-only checks against the verified R17e assembly; no contact inflation per pose."""
import sys,json
from pathlib import Path
a,b=[json.loads(Path(f).read_text()) for f in sys.argv[1:]]
assert a['bones']==b['bones']==65
assert a['clips']==b['clips']==53
assert a['total_samples']==b['total_samples']==658
assert a['landmarks']==b['landmarks'] and a['sample_scope']==b['sample_scope']
assert [(c['name'],c['samples']) for c in a['motion']]==[(c['name'],c['samples']) for c in b['motion']]
assert a["rest"]==b["rest"]
def table(x,pair):
    return {(c['name'],d[0]):d[1][pair] for c in x['motion'] for d in c['hits'] if pair in d[1]}
al=[]
for key in a['pairs']:
    A=table(a,key);B=table(b,key)
    w=[(t,A.get(t,0),v) for t,v in B.items() if v>A.get(t,0)]
    print(key, 'poses',len(A),len(B),'pairs',sum(A.values()),sum(B.values()),'worse',w)
    al.extend((key,t) for t in w)
assert not al
