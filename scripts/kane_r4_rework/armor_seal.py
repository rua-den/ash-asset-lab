import json
from pathlib import Path
import numpy as np
P=Path('work')
files=['before-core','before-full-guide','guard-full-contacts','wing-full-contacts']
A=[np.load(P/('armor-pose-clearance-field-'+x+'.npz')) for x in files]
K=sorted(A[0].files)
assert all(set(x.files)==set(K) for x in A)
out={k:np.logical_or.reduce([a[k] for a in A]) if '#' in k else np.minimum.reduce([a[k] for a in A[:2]]) for k in K}
np.savez_compressed(P/'armor-pose-clearance-field-sealed.npz',**out)
(P/'armor-pose-clearance-field-sealed.json').write_text(json.dumps({'original_proximity':['70 named core poses','135 all-clip poses'],'extra_protected_polygons':['guard draft all-clip','wing draft all-clip'],'parts':{k:{'count':len(out[k]),'contact_frozen':int(out[k+'#contact_polygons'].sum()),'free_at_least_12mm':int(((out[k]>.012)&~out[k+'#contact_polygons']).sum())} for k in K if '#' not in k}},indent=2))
