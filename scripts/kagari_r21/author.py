"""R21 authored sealed neutral lip heightfield. Actual modelling via live Blender MCP only."""
import bpy,bmesh, math, pathlib, json, numpy as np
from mathutils import Vector,geometry
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background
s=bpy.context.scene;assert s.name=='R19D4F_runtime'
D=pathlib.Path(globals().get('R21_SRC_DIR','../r21')); REC=pathlib.Path(globals().get('R21_RECEIPT_DIR',D))
spec=json.loads((D/'R21-selected-map.json').read_text())
assert spec['verified_glTF_triangle_index_identical'] and spec['projected_proper_or_touch']==0
o=s.objects['Superhero_Female'];m=o.data;a=s.objects['Armature']
assert m.shape_keys is None and len(a.data.bones)==65 and len(a.animation_data.nla_tracks)==53
R20_ONLY_DEFINE=True;exec((D/'source_topology.py').read_text())
P,_,W,K,_,_,_,cavity,_=cavity_source(m)
R=set(spec['rows']);A=spec['points'];nb=len(A)
assert len(R)==1288 and nb==60 and cavity<=R and len(cavity)==432
F=[q.vertices[:]for q in m.polygons];OUT=set(range(len(F)))-R
assert len(OUT)==9182
xyz=P[A];B=xyz[:,[0,2]]
assert np.max(np.abs(xyz-np.asarray(spec['point_pos'])))<.00013
# Left-coordinate first, z height second. Covariant with model front (−Y).
direction=float(np.sign(np.sum(B[:,0]*np.roll(B[:,1],-1)-B[:,1]*np.roll(B[:,0],-1))))
assert direction==1.0
def dist_in(x,z):
    p=np.asarray([x,z]);v=B-p
    Q=np.roll(B,-1,axis=0)-B
    h=np.clip(np.einsum('ij,ij->i',p-B,Q)/np.einsum('ij,ij->i',Q,Q),0.,1.)
    d=np.linalg.norm(p-(B+h[:,None]*Q),axis=-1).min()
    am=np.arctan2(v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1),np.sum(v*np.roll(v,-1,axis=0),axis=1)).sum()
    return float(d if abs(am)>3.14 else -d)
def mvc(p):
    v=B-p; d=np.linalg.norm(v,axis=1);dv=np.roll(v,-1,axis=0)
    θ=np.arctan2(v[:,0]*dv[:,1]-v[:,1]*dv[:,0],np.sum(v*dv,axis=1))
    u=np.tan(θ*.5);w=(u+np.roll(u,1))/d
    return w/w.sum()
def seam(x):
    return 1590.10+.16*np.cos(np.pi*x/18.)-.10*np.exp(-(x/3.)**2)
pts=[tuple(w)for w in B]
constraints=[(i,(i+1)%nb) for i in range(nb)]
last=None
for x in np.arange(-17.9,18.2,1.17):
    mid_id=None
    for dz in (-3.20,-2.13,-1.25,-.58,-.24,0.,.24,.58,1.25,2.13,3.20):
        z=seam(x)+dz
        if dist_in(x,z)>.32:
            if dz==0.:mid_id=len(pts)
            pts.append((float(x),float(z)))
    if mid_id is not None:
        if last is not None:constraints.append((last,mid_id))
        last=mid_id
for t,z in enumerate(np.arange(1576.3,1605.0,1.25)):
 for x in np.arange(-23.4+(t%2)*.55,24.1,1.28):
    if abs(x)<18.4 and abs(z-seam(x))<3.52:continue
    if dist_in(x,z)>.38 and min(math.hypot(x-q,z-r)for q,r in pts)>.38:pts.append((float(x),float(z)))
Q,edges,TT,oidV,_,_=geometry.delaunay_2d_cdt([Vector(x)for x in pts],constraints,[list(range(nb))],1,.000004)
qm=np.array([tuple(z)for z in Q])
mp={i:v for v,hits in enumerate(oidV)for i in hits}
assert len(mp)==len(pts) and len(qm)==len(pts) and len(set(mp.values()))==len(mp)
assert np.max(np.abs(qm[[mp[j]for j in range(nb)]]-B))<.0002
ic={mp[j]:j for j in range(nb)}
def tw_e(t):return ((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))
tri=[]
for f in TT:
    assert len(f)==3
    k,j,i=f;u,v=qm[j]-qm[k],qm[i]-qm[k]
    x=u[0]*v[1]-u[1]*v[0]
    assert abs(x)>.001
    tri.append((k,j,i)if x>0 else (k,i,j))
uses=Counter(tuple(sorted(e))for face in tri for e in tw_e(face))
rim={tuple(sorted((mp[i],mp[(i+1)%nb])))for i in range(nb)}
assert set(e for e,t in uses.items()if t==1)==rim and max(uses.values())==2
assert len(qm)-len(uses)+len(tri)==1
assert all((mp[i],mp[(i+1)%nb])in set(e for f in tri for e in tw_e(f))for i in range(nb))
# Respect existing cheek and philtrum anterior slope where they sit outside
# the authored vermilion. Exclude old cavity triangles from every source ray.
body=sorted(set(range(len(F)))-cavity)
tree=BVHTree.FromPolygons([Vector(v)for v in P],[F[i]for i in body],all_triangles=True)
def old_y(x,z):
    v,_,i,_=tree.ray_cast(Vector((x,-140.,z)),Vector((0.,1.,0.)),80.)
    return float(v[1])if v is not None else None
uvs={k.name:np.asarray([tuple(u.uv)for u in k.data],np.float32)for k in m.uv_layers}
colors={k.name:np.asarray([tuple(u.color_srgb)for u in k.data],np.float32)for k in m.color_attributes}
anchor_loop=[spec['boundary_skin_uv_anchor'][str(i)]['representative_loop'] for i in A]
rawnorms=[v.vector.copy()for v in m.corner_normals]
G={v.index:tuple(sorted((g.group,float(g.weight))for g in v.groups))for v in m.vertices}
jH=o.vertex_groups['Head'].index;jN=o.vertex_groups['neck_01'].index
hw=np.array([dict(G[i])[jH]for i in A])
assert all(set(dict(G[i]))<={jH,jN}for i in A)
base=np.zeros((len(qm),3));uvals={k:[]for k in uvs};cvals={k:[]for k in colors};nerv=[]
for j,(x,z)in enumerate(qm):
   weights=None
   if j in ic:
      b=ic[j];base[j]=xyz[b];weights=np.eye(nb)[b]
   else:
      weights=mvc(np.array((x,z)))
      h=float(weights@xyz[:,1])
      d=dist_in(x,z)
      z0=seam(x);q=z-z0
      t=float(smooth(18.8,1.0,abs(x)))
      central_x=float(smooth(21.25,16.9,abs(x)))
      bot=old_y(x,1581.9);top=old_y(x,1599.7)
      if bot is None:bot=h
      if top is None:top=h
      base0=bot+(top-bot)*float(smooth(1580.,1600.,z))
      up_center=2.65+.38*np.exp(-((abs(x)-4.0)/3.1)**2)
      up=-1.55*(.33+.67*t)*np.exp(-((q-up_center)/1.43)**2)
      lo=-.78*(.30+.70*t)*np.exp(-((q+2.15)/1.52)**2)
      fold=1.04*(.22+.78*t)*np.exp(-(q/.52)**2)
      lips=base0+central_x*(up+lo+fold)
      shell=old_y(x,z)
      if shell is None:shell=h
      selected=float(smooth(8.4,5.2,abs(q))*smooth(22.0,18.85,abs(x)))
      val=shell+(lips-shell)*selected
      # Source outer face is already exact; lerp the first 2 mm to actual
      # ring anchors, then fade to the smooth closed mouth surface.
      cut=float(smooth(0.,2.2,d))
      base[j]=(x,h+(val-h)*cut,z)
      weights=mvc(np.array((x,z+(.65*t*float(smooth(8.,5.,abs(q)))*central_x*cut))))
   for k,buff in uvals.items():buff.append(weights@uvs[k][anchor_loop])
   for k,buff in cvals.items():buff.append(np.clip(weights@colors[k][anchor_loop],0.,1.))
   z=float(base[j,2]);x=float(base[j,0])
   sm=float(weights@hw)
   if j not in ic:
      mask=float(smooth(0.,4.5,dist_in(x,z)))*float(smooth(11.,7.2,abs(z-seam(x))))
      sm=sm+(.893-sm)*mask*.85
   nerv.append(float(np.clip(sm,.82,.964)))
assert np.isfinite(base).all()
# Exact-source rest scope: no altered exterior vertex, corner, UV or group.
target=m.copy();target.name='KGR_R21_Mouth_Patch_Scratch'
marker=m.materials[0].copy();marker.name='KGR_R21_Mouth_Patch_Proof';target.materials.append(marker)
bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
fv=bm.faces.layers.int.new('r21_oldface');vv=bm.verts.layers.int.new('r21_oldvert')
for f in bm.faces:f[fv]=f.index+1
for v in bm.verts:v[vv]=v.index+1
D0=bm.verts.layers.deform.active;assert D0 is not None
BUV={k:bm.loops.layers.uv[k]for k in uvs};BC={k:bm.loops.layers.color[k]for k in colors}
# Boundary in exact mesh is expected literally shared. If the import left a
# duplicate at position, use the lowest surviving exterior ID and preserve
# every exterior duplicate as-is. Weld validation is physical after export.
have=set(v for i in OUT for v in F[i])
retiring=set(v for i in R for v in F[i])-have
V={v.index:v for v in bm.verts}
staged=[]
for i,p in enumerate(base):
  if i in ic:
    b=A[ic[i]]
    use=min(set(W[K[b]])&have)
    staged.append(V[use])
  else:
    v=bm.verts.new(tuple(p/1000.))
    v[D0][jH]=nerv[i];v[D0][jN]=1.-nerv[i]
    staged.append(v)
erase=[f for f in bm.faces if f.index in R]
# Cache source byte-color as BMesh linear values so writeback of boundary
# loops exactly reproduces existing color bytes in target.
def srgb_to_linear(x):
   return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
for row in tri:
    f=bm.faces.new([staged[j]for j in row])
    f.material_index=1;f.smooth=True
    for l,j in zip(f.loops,row):
        for k,t in BUV.items():l[t].uv=uvals[k][j]
        for k,t in BC.items():
            q=cvals[k][j]
            l[t]=(srgb_to_linear(q[0]),srgb_to_linear(q[1]),srgb_to_linear(q[2]),q[3])
bmesh.ops.delete(bm,geom=erase,context='FACES_ONLY')
bmesh.ops.delete(bm,geom=[V[i]for i in retiring if V[i].is_valid],context='VERTS')
bm.normal_update();bm.to_mesh(target);bm.free();target.update()
ids=np.asarray([x.value-1 for x in target.attributes['r21_oldface'].data])
prev=np.asarray([x.value-1 for x in target.attributes['r21_oldvert'].data])
patch_ids=set(np.flatnonzero(ids<0).tolist())
retained=set(ids[ids>=0]);assert retained==OUT and len(patch_ids)==len(tri)
m0=np.array([tuple(v.co)for v in m.vertices],np.float32);m1=np.array([tuple(v.co)for v in target.vertices],np.float32)
assert np.array_equal(m1[prev>=0],m0[prev[prev>=0]])
assert {int(v)for v in prev if v>=0}==have
assert all(tuple(sorted((g.group,float(g.weight))for g in v.groups))==G[prev[v.index]]for v in target.vertices if prev[v.index]>=0)
nn=[v.vector.copy()for v in target.corner_normals]
prev_l=[];new_l=[]
bIDs={tuple(K[i]):j for j,i in enumerate(A)}
for tf in target.polygons:
    j=ids[tf.index]
    if j>=0:
      pf=m.polygons[j];w=pf.vertices[:]; got=tuple(prev[i]for i in tf.vertices)
      assert got in (w,w[1:]+w[:1],w[2:]+w[:2])and tf.material_index==pf.material_index
      dl={m.loops[l].vertex_index:l for l in pf.loop_indices}
      for l in tf.loop_indices:
        q=dl[prev[target.loops[l].vertex_index]]
        nn[l]=rawnorms[q]
        prev_l.append(q);new_l.append(l)
    else:
      assert tf.material_index==1
      for l in tf.loop_indices:
        q=prev[target.loops[l].vertex_index]
        if q>=0 and K[q]in bIDs:
          j=bIDs[K[q]]; nn[l]=rawnorms[anchor_loop[j]]
          for k,a0 in uvs.items():
             assert np.max(np.abs(np.asarray(target.uv_layers[k].data[l].uv)-a0[anchor_loop[j]]))<1e-6
          for k,a0 in colors.items():
             cb=np.asarray(target.color_attributes[k].data[l].color_srgb)
             assert np.max(np.abs(cb-a0[anchor_loop[j]]))<.0075,(k,cb,a0[anchor_loop[j]])
for k,arr in uvs.items():
    assert np.array_equal(np.array([tuple(target.uv_layers[k].data[i].uv)for i in new_l],np.float32),arr[prev_l])
for k,arr in colors.items():
    assert np.array_equal(np.array([tuple(target.color_attributes[k].data[i].color_srgb)for i in new_l],np.float32),arr[prev_l])
target.normals_split_custom_set(nn)
minimum=min(target.corner_normals[i].vector.dot(rawnorms[j])for i,j in zip(new_l,prev_l))
assert minimum>.99999
for nm in ('r21_oldface','r21_oldvert'):target.attributes.remove(target.attributes[nm])
assert target.validate(verbose=False)==False
target.update()
o.data=target;s.name='R21_sealed_neutral';bpy.context.view_layer.update()
rp={'patch_triangles':len(tri),'patch_interior_vertices':len(qm)-nb,'patch_boundary_count':nb,'outside_triangles':len(OUT),
  'source_removed':sorted(R),'source_rows_by_neo_face':list(map(int,ids)),'source_rows_by_neo_vertex':list(map(int,prev)),
  'patched_new_ids':sorted(patch_ids),'marker':marker.name,'patch_bounds_mm':[base.min(0).tolist(),base.max(0).tolist()],
  'native_exterior_normal_min_dot':float(minimum),'positive_projected_area_at_rest':True,'one_disk_no_inner_hole':True}
(REC/'R21-N1-author-receipt.json').write_text(json.dumps(rp,indent=2)+'\n')
print('R21 LIVE AUTHORED', {k:v for k,v in rp.items()if k not in ('source_removed','source_rows_by_neo_face','source_rows_by_neo_vertex','patched_new_ids')})
