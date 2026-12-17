"""Read-only fixed-index 658-pose nasal skin overlap check in live Blender MCP."""
from pathlib import Path
import bpy,math,json
from mathutils.bvhtree import BVHTree
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
sc=bpy.context.scene;ob=sc.objects;arm=ob['Armature'];face=ob['Superhero_Female']
source=json.loads(Path('r19_nasal_reference.json').read_text());ids=source['part']
fs=[face.data.polygons[i].vertices[:] for i in ids]; assert fs==[tuple(v)for v in source['corners']]
marks=[set(tuple(source['weld'][k])for k in f)for f in fs]
points=sorted(set(k for t in fs for k in t));mp={q:i for i,q in enumerate(points)}
small=[tuple(mp[j]for j in f)for f in fs]
graph=bpy.context.evaluated_depsgraph_get()
arm.hide_set(False);arm.data.pose_position='POSE'
tracks=tuple(arm.animation_data.nla_tracks)
def choose(name):
    for a in [arm,*[x.data.shape_keys for x in ob if x.type=='MESH' and x.data.shape_keys]]:
        if a.animation_data:
            a.animation_data.action=None
            for t in a.animation_data.nla_tracks:t.mute=(t.name!=name)
        if a!=arm:
            for v in a.key_blocks[1:]:v.value=0.
    for b in arm.pose.bones:b.matrix_basis.identity()
def pairs():
    graph.update();E=face.evaluated_get(graph)
    p=[(E.matrix_world@E.data.vertices[i].co)*1000. for i in points]
    t=BVHTree.FromPolygons(p,small,all_triangles=True)
    return sorted([ids[i],ids[j]]for i,j in t.overlap(t)if i<j and not marks[i]&marks[j])
row=[]
for tr in tracks:
    choose(tr.name);st=tr.strips[0];lo,hi=st.frame_start,st.frame_end
    f={round(lo+x*(hi-lo),6)for x in (0.,.5,.99)}
    if tr.name in ('Idle_Loop','Walk_Loop','Sprint_Loop','Jog_Fwd_Loop','Jump_Start','Jump_Loop','Jump_Land','Roll') or tr.name.startswith('KGR_'):
        f.update(range(math.ceil(lo),math.floor(hi)+1))
    for n in sorted(f):
        sc.frame_set(int(n),subframe=n-int(n));row.append((tr.name,n,pairs()))
assert len(row)==658
res={'checked_triangles':len(small),'samples':len(row),'poses':row,'max_pairs':max(len(x[2])for x in row)}
Path(sc.name+'.nasal-motion.json').write_text(json.dumps(res,separators=(',',':'))+'\n')
choose(None);arm.data.pose_position='REST';sc.frame_set(1);arm.hide_set(True);graph.update()
print('R18_NASAL_SWEEP',sc.name,len(small),len(row),res['max_pairs'],'case pairs',sum(len(x[2])for x in row))
