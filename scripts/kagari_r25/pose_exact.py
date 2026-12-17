"""Blender MCP read-only exact runtime comparison against the R21 GLB.

Requires a disposable R24 packed GLB reimport, then imports the exact R21
face into its own temporary scene to acquire before attribute/indices.
No saved project/model/rig edits made; baseline evaluated using the *same*
candidate exact original armature on an otherwise unmodified shadow mesh.
"""
from collections import Counter,defaultdict
from pathlib import Path
from mathutils.bvhtree import BVHTree
import bpy,json,math
from mathutils import Vector
import numpy as np
from hashlib import sha256

assert bpy.context.screen and not bpy.app.background and bpy.types.blendermcp_server.running
s=bpy.context.scene
o=s.objects['Superhero_Female']; a=s.objects['Armature']
assert len(a.data.bones)==65 and len(a.animation_data.nla_tracks)==53 and len(o.data.polygons)==10894
P=np.asarray([tuple(v.co) for v in o.data.vertices],np.float32)
F=tuple(tuple(p.vertices)for p in o.data.polygons)
left0=set(bpy.data.objects)
base=Path(R21_EXACT_GLB)
assert sha256(base.read_bytes()).hexdigest()=='cea5dfcf3879be76942a227b727bec6e9966763138ae22843ae68496c2350134'
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(base))
left=set(bpy.data.objects)-left0
o0,=[x for x in left if x.type=='MESH' and x.name.startswith('Superhero_Female.')]
P0=np.asarray([tuple(v.co) for v in o0.data.vertices],np.float32)
F0=tuple(tuple(p.vertices)for p in o0.data.polygons)
assert F==F0 and len(P0)==len(P)
assert np.array_equal(np.array([tuple(p.uv)for p in o.data.uv_layers[0].data]),
                      np.array([tuple(p.uv)for p in o0.data.uv_layers[0].data]))
for b in left:bpy.data.objects.remove(b,do_unlink=True)
sc=globals().get('R25_CASE',s.name)
assert o.matrix_world==a.matrix_world
shadow=o.copy();shadow.name='R25_QA_R21_SHADOW'
shadow.data=o.data.copy();s.collection.objects.link(shadow);shadow.hide_render=True
shadow.data.vertices.foreach_set('co',P0.ravel());shadow.data.update()
K=[tuple(v)for v in np.rint(P0*1.e7).astype(int)]
weld=[frozenset(K[i]for i in p)for p in F]
change=np.linalg.norm(P-P0,axis=1)>.000001
ids=[i for i,f in enumerate(F) if i>=len(F)-1712 or np.any(change[list(f)])]
G=[F[i]for i in ids]
external=('K_Hair','K_Hood','K_Collar','Eyebrows','Eyes','K_Wraps','K_Gloves')
E=[s.objects[n]for n in external]
EE=[[tuple(f.vertices)for f in obj.data.polygons]for obj in E]
shape=[ob.data.shape_keys for ob in s.objects if ob.type=='MESH' and ob.data.shape_keys]
g=bpy.context.evaluated_depsgraph_get()
R21_PATCH=set(range(len(F)-1712,len(F)))
cache={}
for i,row in enumerate(K):cache.setdefault(row,[]).append(i)
boundary=Counter()
for f in F[-1712:]:
    for i,j in zip(f,(*f[1:],f[0])):
        boundary[tuple(sorted((K[i],K[j])))]+=1
edge={pt for e,z in boundary.items() if z==1 for pt in e}
assert len(edge)==60
links=defaultdict(list)
for ab,amount in boundary.items():
    if amount==1:
        x,y=ab;links[x].append(y);links[y].append(x)
assert set(links)==edge and all(len(w)==2 for w in links.values())
ring=[min(edge)]
ring.append(min(links[ring[0]]))
while True:
    k=[q for q in links[ring[-1]] if q!=ring[-2]][0]
    if k==ring[0]:break
    assert k not in ring
    ring.append(k)
assert len(ring)==60
rim=[cache[k][0]for k in ring]
joints=a.data.bones['Head'].matrix_local.inverted()
tix=np.asarray(F[-1712:],int)
def choose(n):
    for b in [a,*shape]:
        if b.animation_data:
            b.animation_data.action=None
            for tr in b.animation_data.nla_tracks:tr.mute=(tr.name!=n)
        if b!=a:
            for z in b.key_blocks[1:]:z.value=0.
    for b in a.pose.bones:b.matrix_basis.identity()
def read(o,M):
    q=o.evaluated_get(g)
    return [(M@(q.matrix_world@v.co))*1000. for v in q.data.vertices]
def faces(points,others):
    core=BVHTree.FromPolygons(points,G,all_triangles=True)
    allf=BVHTree.FromPolygons(points,F,all_triangles=True)
    inside={tuple(sorted((ids[x],y)))for x,y in core.overlap(allf) if not weld[ids[x]]&weld[y]}
    return inside, [{(ids[x],y)for x,y in core.overlap(t)}for t in others]
def shape_check(X,Y):
    def normals(P):
        q=np.array(P)[tix]
        return np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    u,v=normals(X),normals(Y)
    nu,nv=np.linalg.norm(u,axis=1),np.linalg.norm(v,axis=1)
    ang=np.sum(u*v,axis=1)/np.maximum(1.e-20,nu*nv)
    err=0.
    for k in edge:
        L=cache[k]
        if len(L)>1:
            err=max(err,max(float((Y[L[0]]-Y[i]).length) for i in L))
    return float(.5*nv.min()),float(ang.min()),err, int(len(F)-1712+np.argmin(ang))
def aperture(P):
    if not globals().get('R25_APERTURE',False):
        return (0,0)
    B=BVHTree.FromPolygons(P,F,all_triangles=True)
    V=np.array([tuple(P[i])for i in rim])
    casts=miss=0
    for az,el in ((0.,0.),(-39.,0.),(39.,0.),(0.,-20.),(0.,16.)):
        a,e=math.radians(az),math.radians(el)
        out=np.array([math.cos(e)*math.sin(a),-math.cos(e)*math.cos(a),math.sin(e)])
        hor=np.array([math.cos(a),math.sin(a),0.])
        up=np.cross(out,hor)
        u,v=V@hor,V@up
        U,W=np.meshgrid(np.linspace(u.min(),u.max(),21),np.linspace(v.min(),v.max(),15))
        U,W=U.ravel(),W.ravel()
        on=np.zeros(len(U),bool)
        for (j,k) in zip(range(len(u)),(*range(1,len(u)),0)):
            if v[k]==v[j]:continue
            on^=((v[j]>W)!=(v[k]>W))&(U<(u[k]-u[j])*(W-v[j])/(v[k]-v[j])+u[j])
        Q=np.column_stack((U[on],W[on]))
        origins=Q[:,0,None]*hor+Q[:,1,None]*up+(max(V@out)+180.)*out
        D=Vector(-out)
        casts+=len(origins)
        miss+=sum(B.ray_cast(Vector(p),D,390.)[0] is None for p in origins)
    return (casts,miss)

def frame():
    g.update()
    W=(a.matrix_world@a.pose.bones['Head'].matrix@joints).inverted()
    U,V=read(shadow,W),read(o,W)
    others=[BVHTree.FromPolygons(read(ob,W),tri,all_triangles=True)for ob,tri in zip(E,EE)]
    f0,e0=faces(U,others);f1,e1=faces(V,others)
    dx=sorted(f1-f0)
    extra=[sorted(y-x)for x,y in zip(e0,e1)]
    removed=[len(x-y)for x,y in zip(e0,e1)]
    return dict(new_self=dx,rest_removed_self=len(f0-f1),new_cross=extra,removed_cross_count=removed,
      original_cross_count=[len(z)for z in e0],candidate_cross_count=[len(z)for z in e1],
      changed_patch_region_contact=sum(any(i in R21_PATCH for i in z)for z in dx),
      patch_area_angle_separation=shape_check(U,V),old_aperture=aperture(U),new_aperture=aperture(V))
a.hide_set(False);shadow.hide_set(False)
a.data.pose_position='REST';choose(None);s.frame_set(1)
rows=[('REST',0,frame())]
a.data.pose_position='POSE'
for tr in a.animation_data.nla_tracks:
    choose(tr.name);clip=tr.strips[0];lo,hi=clip.frame_start,clip.frame_end
    f={round(lo+x*(hi-lo),6)for x in (0.,.5,.99)}
    if tr.name in ('Idle_Loop','Walk_Loop','Sprint_Loop','Jog_Fwd_Loop','Jump_Start','Jump_Loop','Jump_Land','Roll') or tr.name.startswith('KGR_'):
        f.update(range(math.ceil(lo),math.floor(hi)+1))
    for n in sorted(f):
        if globals().get('R25_ONLY_ROLL') and not (tr.name=='Roll' and n in (11,12,13,14,15,16,17)):
            continue
        s.frame_set(int(n),subframe=n-int(n));rows.append((tr.name,n,frame()))
assert len(rows)==(8 if globals().get('R25_ONLY_ROLL') else 659)
choose(None);a.data.pose_position='REST';s.frame_set(1);g.update();a.hide_set(True)
m=shadow.data;bpy.data.objects.remove(shadow,do_unlink=True);bpy.data.meshes.remove(m)
changed=[sum(len(row[2]['new_cross'][i]) for row in rows)for i in range(len(E))]
new_states=[(n,f,external[i])for n,f,d in rows for i in range(len(E))
             if d['original_cross_count'][i]==0 and d['candidate_cross_count'][i]!=0]
metrics={'case':sc,'region_tris':len(ids),'samples':len(rows),'meshes':external,
         'new_same_face':sum(len(row[2]['new_self'])for row in rows),'new_cross_pair_instances':changed,
         'new_cross_pose_states':new_states,
         'min_actual_patch_3d_area_mm2':min(row[2]['patch_area_angle_separation'][0]for row in rows),
         'min_patch_normal_dot':min(row[2]['patch_area_angle_separation'][1]for row in rows),
         'max_shared_anchor_separation_mm':max(row[2]['patch_area_angle_separation'][2]for row in rows),
         'old_aperture_casts':sum(r[2]['old_aperture'][0]for r in rows),
         'old_aperture_misses':sum(r[2]['old_aperture'][1]for r in rows),
         'new_aperture_casts':sum(r[2]['new_aperture'][0]for r in rows),
         'new_aperture_misses':sum(r[2]['new_aperture'][1]for r in rows),'pose_records':rows}
p=Path('output')/(sc+'.exact-pose.json')
p.write_text(json.dumps(metrics,separators=(',',':'))+'\n')
print('R25_EXACT_POSE_QA',{k:v for k,v in metrics.items()if k!='pose_records'})
