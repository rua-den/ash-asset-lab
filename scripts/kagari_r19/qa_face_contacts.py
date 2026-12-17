"""Read-only bounded same-index contact sweeps for R19 applied through Blender MCP."""
from pathlib import Path
import bpy,math,json
from mathutils.bvhtree import BVHTree
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
s=bpy.context.scene;ob=s.objects;arm=ob['Armature'];face=ob['Superhero_Female']
f=Path('r19_face_roi.json')
if s.name=='R18b_runtime':
    p=[v.co*1000. for v in face.data.vertices]
    i=[q.index for q in face.data.polygons if any(1528.<p[j].z<1651. and abs(p[j].x)<72. and p[j].y<-31. for j in q.vertices)]
    f.write_text(json.dumps(i,separators=(',',':'))+'\n')
ids=json.loads(f.read_text())
H=('K_Hair','K_Hood','K_Collar','Eyebrows','Eyes')
meshes=[face]+[ob[k]for k in H]
for o in meshes:assert o.type=='MESH'
roi=[ids]+[list(range(len(o.data.polygons)))for o in meshes[1:]]
points=[];tri=[]
for o,t in zip(meshes,roi):
    P=[o.data.polygons[k].vertices[:]for k in t]
    V=sorted(set(j for z in P for j in z));T={j:i for i,j in enumerate(V)}
    points.append(V);tri.append([tuple(T[j]for j in z)for z in P])
graph=bpy.context.evaluated_depsgraph_get()
arm.hide_set(False);arm.data.pose_position='POSE'
tracks=tuple(arm.animation_data.nla_tracks)
all_keys=[o.data.shape_keys for o in ob if o.type=='MESH' and o.data.shape_keys]
def choose(name):
    for a in [arm,*all_keys]:
        if a.animation_data:
            a.animation_data.action=None
            for t in a.animation_data.nla_tracks:t.mute=(t.name!=name)
        if a!=arm:
            for v in a.key_blocks[1:]:v.value=0.
    for b in arm.pose.bones:b.matrix_basis.identity()
def sample():
    graph.update();trees=[]
    for o,V,T in zip(meshes,points,tri):
        e=o.evaluated_get(graph)
        p=[(e.matrix_world@e.data.vertices[i].co)*1000. for i in V]
        trees.append(BVHTree.FromPolygons(p,T,all_triangles=True))
    return [sorted((ids[i],j)for i,j in trees[0].overlap(t))for t in trees[1:]]
pairs=[]
for tr in tracks:
    choose(tr.name);t=tr.strips[0];lo,hi=t.frame_start,t.frame_end
    n={round(lo+x*(hi-lo),6)for x in (0.,.5,.99)}
    if tr.name in ('Idle_Loop','Walk_Loop','Sprint_Loop','Jog_Fwd_Loop','Jump_Start','Jump_Loop','Jump_Land','Roll') or tr.name.startswith('KGR_'):
        n.update(range(math.ceil(lo),math.floor(hi)+1))
    for f in sorted(n):
        s.frame_set(int(f),subframe=f-int(f));pairs.append((tr.name,f,sample()))
assert len(pairs)==658
obj={'tests':list(H),'roi_tris':len(ids),'samples':len(pairs),'poses':pairs}
Path(s.name+'.face-contacts.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')
choose(None);arm.data.pose_position='REST';s.frame_set(1);arm.hide_set(True);graph.update()
print('R19_FACE_CONTACT_SWEEP',s.name,len(ids),len(pairs),[sum(len(r[2][k])for r in pairs)for k in range(len(H))])
