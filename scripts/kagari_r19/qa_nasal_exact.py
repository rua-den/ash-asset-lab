"""Read-only fixed-index BVH nasal skin pairs on saved/reimported exact GLB."""
import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background
S=bpy.context.scene;O=S.objects['Superhero_Female'];m=O.data
p=[v.co*1000. for v in m.vertices]
F=[w.vertices[:] for w in m.polygons]
n0=Path.cwd()/'r19_nasal_reference.json'
def cache(p,F):
    part=[i for i,t in enumerate(F) if any(1603.<p[j].z<1642. and p[j].y< -73. and abs(p[j].x)<28. for j in t)]
    weld=[tuple(int(round(a*10000)) for a in q) for q in p]
    return dict(part=part,weld=weld,corners=[F[i] for i in part])
if S.name=='R18b_runtime':
    payload=cache(p,F)
else:
    payload=json.loads(n0.read_text())
s=payload['part']
C=[F[i] for i in s]
assert C==[tuple(q) for q in payload['corners']]
ids=[set(tuple(payload['weld'][i]) for i in t) for t in C]
tree=BVHTree.FromPolygons(p,C,all_triangles=True)
pairs=sorted([s[i],s[j]] for i,j in tree.overlap(tree) if i<j and not ids[i]&ids[j])
if S.name=='R18b_runtime':
    payload['pairs']=pairs
    n0.write_text(json.dumps(payload,separators=(',',':'))+'\n')
    worse=[]
else:
    worse=sorted(set(map(tuple,pairs))-set(map(tuple,payload['pairs'])))
rec={'mode':'same inherited indices and vertex weld groups in exact Blender MCP GLB reimports',
     'source_pairs':len(payload['pairs']),'candidate_pairs':len(pairs),'checked_triangles':len(s),'new_pairs':worse}
Path.cwd().joinpath(S.name+'.nasal.json').write_text(json.dumps(rec,indent=2)+'\n')
print('R18_EXACT_NASAL',S.name,rec)
assert not worse
