"""Read-only rigged lash/brow root proximity comparison, live Blender MCP."""
import bpy,json,math,numpy as np
from pathlib import Path
from collections import defaultdict
from mathutils.bvhtree import BVHTree
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background
def measure_root_motion():
    sc=bpy.context.scene;ob=sc.objects
    arm=ob['Armature'];face=ob['Superhero_Female'];brow=ob['Eyebrows'];m=brow.data
    dg=bpy.context.evaluated_depsgraph_get()
    # Existing geometry's six-vertex tapered strands; identify root by UV
    # and stable component ID, not world silhouette or screen-space.
    U=np.empty((len(m.vertices),2));adj=defaultdict(set);seen=set();components=[]
    for loop in m.loops:U[loop.vertex_index]=m.uv_layers.active.data[loop.index].uv
    for e in m.edges:
        i,j=e.vertices;adj[i].add(j);adj[j].add(i)
    for i in range(len(m.vertices)):
        if i in seen:continue
        q=[i];seen.add(i)
        for x in q:
            for j in sorted(adj[x]-seen):q.append(j);seen.add(j)
        components.append(np.array(sorted(q)))
    lower=set()
    for q in components:
        if len(q)>6 and max(m.vertices[x].co.z for x in q)<1.665:
            lower.update(q)
    L=[p.vertices[:] for p in m.polygons if p.vertices[0] in lower]
    F=[p.vertices[:] for p in face.data.polygons if p.center.z>1.643]
    assert L and F
    idpath=Path.cwd()/'lash_root_hosts.json'
    category=json.loads(idpath.read_text()) if idpath.exists() else {}
    if not category:
        for q in components:
            if len(q)!=6:continue
            ids=q[np.argsort(U[q,1])[:2]];z=sum(m.vertices[i].co.z for i in ids)/2
            category[str(int(q[0]))]='lid' if U[ids,1].mean()<=.3 and z>.001*1654.3 else 'face'
        idpath.write_text(json.dumps(category,indent=2)+'\n')
    roots=[]
    for q in components:
        if len(q)==6:
            ids=tuple(int(x) for x in q[np.argsort(U[q,1])[:2]])
            roots.append((int(q[0]),ids,category[str(int(q[0]))]))
    assert len(roots)==118
    def data(o):
        E=o.evaluated_get(dg); W=E.matrix_world
        return [W@v.co for v in E.data.vertices]
    def check():
        dg.update();p=data(face);b=data(brow)
        h={'face':BVHTree.FromPolygons(p,F,all_triangles=True),'lid':BVHTree.FromPolygons(b,L,all_triangles=True)}
        return [round(h[k].find_nearest((b[u]+b[v])*.5)[3]*1000,5) for i,(u,v),k in roots]
    def motion(name):
        for a in [arm,*[o.data.shape_keys for o in ob if o.type=='MESH' and o.data.shape_keys]]:
            if a.animation_data:
                a.animation_data.action=None
                for tr in a.animation_data.nla_tracks:tr.mute=tr.name!=name
            if a!=arm:
                for k in a.key_blocks[1:]:k.value=0.
        for b in arm.pose.bones:b.matrix_basis.identity()
    arm.hide_set(False);arm.data.pose_position='POSE';motion(None);sc.frame_set(1)
    B=check();raw=[]
    for tr in arm.animation_data.nla_tracks:
        motion(tr.name);s=tr.strips[0];a,c=s.frame_start,s.frame_end
        ids={round(a+f*(c-a),6) for f in (0.,.5,.99)}
        if tr.name.startswith('KGR_') or tr.name in ('Idle_Loop','Walk_Loop','Sprint_Loop','Jog_Fwd_Loop','Jump_Start','Jump_Loop','Jump_Land','Roll'):
            ids.update(range(math.ceil(a),math.floor(c)+1))
        for f in sorted(ids):
            sc.frame_set(int(f),subframe=f-int(f));raw.append((tr.name,f,check()))
    assert len(raw)==658
    dest=Path.cwd()/(sc.name+'.lash-motion.json')
    x=np.array([t[-1] for t in raw]);idx=np.unravel_index(x.argmax(),x.shape)
    dest.write_text(json.dumps({'proximity_scope':'Euclidean root to exact host triangle in evaluated poses; not a visual edge signoff','roots':roots,'rest_mm':B,'poses':raw,'max_mm':float(x.max()), 'p95_mm':float(np.percentile(x,95)), 'max_pose':raw[idx[0]][:2]},separators=(',',':'))+'\n')
    print('LASH_ROOTS_658',dest.name,len(roots),len(raw),'max',float(x.max()),raw[idx[0]][:2],'p95',float(np.percentile(x,95)))
    motion(None);arm.data.pose_position='REST';sc.frame_set(1);arm.hide_set(True);dg.update()
measure_root_motion()
