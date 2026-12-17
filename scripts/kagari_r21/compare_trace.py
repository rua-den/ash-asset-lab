"""Compare exact independent source/candidate full-motion contact traces."""
from collections import Counter
import argparse
import json
from pathlib import Path

D=argparse.ArgumentParser(__doc__)
D.add_argument('source',type=Path)
D.add_argument('candidate',type=Path)
D.add_argument('report',type=Path)
a=D.parse_args()
A=json.loads(a.source.read_text())
B=json.loads(a.candidate.read_text())
assert A['phase']=='old' and B['phase']=='new' and A['checks']==B['checks']
assert len(A['trace'])==len(B['trace'])==659
assert A['retained_roi_triangles']==B['retained_roi_triangles']
checks=A['checks'][2]
S=lambda phase:{'patch_self_contacts':0,'patch_vs_retained_contacts':0,
                'patch_vs_external_by_mesh':dict.fromkeys(checks,0),
                'rest':phase['trace'][0][2][:3]}
summary={'control':S(A),'candidate':S(B)}
new_near=[]
new_other=[]
retained_mismatches=[]
for l,r in zip(A['trace'],B['trace']):
    assert l[:2]==r[:2]
    if l[2][3]!=r[2][3]:
        retained_mismatches.append(l[:2])
    if r[2][0] or r[2][1]:
        new_near.append([*r[:2],*r[2][:2]])
    for src,rpt in ((l,summary['control']),(r,summary['candidate'])):
        rpt['patch_self_contacts']+=src[2][0]
        rpt['patch_vs_retained_contacts']+=src[2][1]
        for n,k in zip(checks,src[2][2]):rpt['patch_vs_external_by_mesh'][n]+=k
    for n,x,y in zip(checks,l[2][2],r[2][2]):
        if y>x:
            new_other.append([*r[:2],n,x,y])
summary.update({'poses_including_rest':659,'retained_mismatches':retained_mismatches,
                'candidate_near_self_or_retained':new_near,
                'candidate_external_contacts_increased':new_other,
                'note':'BVH triangle hit counts, not volume depth or proof of visibility.'})
a.report.write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v if not isinstance(v,list) else len(v)for k,v in summary.items()},indent=2))
if retained_mismatches or new_near or new_other:
    raise SystemExit(1)
