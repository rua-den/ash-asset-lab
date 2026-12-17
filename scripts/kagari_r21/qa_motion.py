"""Read-only direct Blender MCP trace of published-form closed mouth runtime.

The locator contains exact inserted/removed polygon corner positions, not
assumed importer polygon ordinals. Evaluate rest and all declared stage poses.
"""
from collections import Counter, defaultdict
from pathlib import Path
import bpy
import json
import math
from mathutils.bvhtree import BVHTree

assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
assert 'patch_locator' in globals() and 'phase' in globals() and phase in ('old','new')
assert 'trace_path' in globals()
source=json.loads(Path(patch_locator).read_text())
s=bpy.context.scene
ob=s.objects
face=ob['Superhero_Female']
arm=ob['Armature']
g=bpy.context.evaluated_depsgraph_get()
S=face.data
def code(v):
    x,y,z=v
    return tuple(round(k*1.e7) for k in (x,z,-y))
def vd(q,r):
    return max(abs(x-y) for x,y in zip(q,r))
def fd(q,r):
    return max(vd(x,y) for x,y in zip(q,r))
ref={tuple(sorted(map(tuple,v)))for v in source[phase]}
assert len(ref)==len(source[phase]),'Proof locator has duplicate triangles'
T=[p.vertices[:]for p in S.polygons]
code0=[code(v.co)for v in S.vertices]
canonical=[tuple(sorted(code0[i]for i in p))for p in T]
pool={}
for t in (p.index for p in S.polygons
          if any(1550.e4<code0[i][1]<1625.e4 and abs(code0[i][0])<42.e4
                 and code0[i][2]>62.e4 for i in p.vertices)):
    pool.setdefault(canonical[t],[]).append(t)
resolved={}
for f in ref:
    hits=pool.get(f,())
    if not hits:
        # glTF importer may introduce a sub-micron coordinate round-trip.
        hits=[j for k,a in pool.items() if fd(f,k)<=3 for j in a]
    assert len(hits)==1,(phase,'unresolved triangle',f,hits)
    resolved[hits[0]]=f
M=set(resolved)
assert len(M)==len(ref)
R=set(pool_id for v in pool.values()for pool_id in v)|M
E=R-M
loc=[set(code0[x]for x in tri)for tri in T]
mesh_candidates=('K_Hair','K_Hood','K_Collar','Eyebrows','Eyes','K_Wraps','K_Gloves')
mesh_check=[(n,ob[n])for n in mesh_candidates if n in ob]
assert len(mesh_check)>=5
def subset(o, ids):
    t=[o.data.polygons[i].vertices[:]for i in ids]
    v=sorted(set(k for a in t for k in a)); mp={k:i for i,k in enumerate(v)}
    return o,v,[tuple(mp[k]for k in a)for a in t]
primitives=[subset(face,sorted(M)),subset(face,sorted(E))]
for n,o in mesh_check:
    primitives.append(subset(o,range(len(o.data.polygons))))
IDS=(sorted(M),sorted(E))
shapes=[o.data.shape_keys for o in ob if o.type=='MESH' and o.data.shape_keys]
arm.hide_set(False)
tracks=tuple(arm.animation_data.nla_tracks)
def select(n):
    for a in [arm,*shapes]:
        if a.animation_data:
            a.animation_data.action=None
            for t in a.animation_data.nla_tracks:t.mute=t.name!=n
        if a!=arm:
            for p in a.key_blocks[1:]:p.value=0.
    for b in arm.pose.bones:b.matrix_basis.identity()
def sample():
    g.update()
    def evalgeom(o, v, t):
        d=o.evaluated_get(g)
        p=[(d.matrix_world@d.data.vertices[i].co)*1000. for i in v]
        return  BVHTree.FromPolygons(p,t,all_triangles=True)
    mesh=[evalgeom(*r)for r in primitives]
    A,B=IDS
    ps,ls=mesh[:2]
    own=[(A[a],A[b])for a,b in ps.overlap(ps)if a<b and not loc[A[a]]&loc[A[b]]]
    bridge=[(A[a],B[b])for a,b in ps.overlap(ls)if not loc[A[a]]&loc[B[b]]]
    retained=[sorted((locid(B[a]),locid(B[b])))for a,b in ls.overlap(ls)
              if a<b and not loc[B[a]]&loc[B[b]]]
    other=[len(ps.overlap(x))for x in mesh[2:]]
    return [len(own),len(bridge),other,sorted(retained)]
def locid(i):
    return ':'.join(str(x)for c in canonical[i]for x in c)
select(None);arm.data.pose_position='REST';s.frame_set(1)
batch=[('REST',0,sample())]
arm.data.pose_position='POSE'
for track in tracks:
    select(track.name)
    q=track.strips[0];lo,hi=q.frame_start,q.frame_end
    fs={round(lo+x*(hi-lo),6)for x in (0.,.5,.99)}
    if track.name in ('Idle_Loop','Walk_Loop','Sprint_Loop','Jog_Fwd_Loop','Jump_Start','Jump_Loop','Jump_Land','Roll') or track.name.startswith('KGR_'):
        fs.update(range(math.ceil(lo),math.floor(hi)+1))
    for f in sorted(fs):
        s.frame_set(int(f),subframe=f-int(f))
        batch.append((track.name,f,sample()))
assert len(batch)==659
select(None);arm.data.pose_position='REST';s.frame_set(1);arm.hide_set(True);g.update()
result={'phase':phase,'patch_triangles':len(M),'retained_roi_triangles':len(E),
        'checks':['patch_self','patch_vs_face',[n for n,o in mesh_check],'retained_topology_hashes'],
        'reference':str(patch_locator),'trace':batch}
Path(trace_path).write_text(json.dumps(result,separators=(',',':'))+'\n')
print('KAGARI_R21_PATCH_TRACE',phase,len(M),len(batch),[sum(x[2][i]for x in batch)for i in (0,1)])
