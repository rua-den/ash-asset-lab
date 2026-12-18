"""Translate locally authorized artist handoff into an exact runtime test input; never alter the mesh."""
import sys,json,hashlib,numpy as np
from pathlib import Path
W=Path(sys.argv[1]);D=W/'work'/(sys.argv[2] if len(sys.argv)>2 else 'collar-outer-reviewed')
assert D.name in ('collar-outer-reviewed','collar-round-reviewed')
M=D/'outer-cuff-runtime.npz';z=np.load(M,allow_pickle=False)
assert np.array_equal(z['matrix_local'],np.eye(4)) and np.array_equal(z['matrix_world'],np.eye(4))
assert np.array_equal(z['normals'][z['triangles']],z['loop_normals'][z['triangle_loops']])
s=json.loads((D/'sew-map.json').read_text());rc=json.loads((D/'geo-interface.json').read_text())
p=np.load(W/'work/probe-OrbitalPearl.npz')['04 • Oath scarf']
assert hashlib.sha256(p.tobytes()).hexdigest()==rc['old_scarf_positions_sha256']
assert hashlib.sha256(z['V'].tobytes()).hexdigest()==rc['positions_sha256']
a=np.asarray([[x['supplement'],x['oldA']] for x in s['end_caps']],'i4')
b=[]
for x in s['mid_underside']:
 u=x['t'];v=p[x['oldA']]*(1-u)+p[x['oldB']]*u;v0=z['V'][x['supplement']]
 b.append(float(np.linalg.norm(v-v0)))
assert max(b)<3.e-7 and len(b)==17 and np.array_equal(z['V'][a[:,0]],p[a[:,1]])
np.savez_compressed(D/'normalized.npz',positions=z['V'],normals=z['normals'],triangles=z['triangles'],
 triangle_uv=z['uv'][z['triangle_loops']],native_weights=z['weights_head_spine03'],
 stock_scarf_basis_sha256=rc['old_scarf_positions_sha256'],stock_sew_pairs=a)
print('Cuff topology unchanged',len(z['V']),len(z['triangles']),'2 exact end anchors',len(b),'mid seams tolerance maximum',max(b),'meters')
