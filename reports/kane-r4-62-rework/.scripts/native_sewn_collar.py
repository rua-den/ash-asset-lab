"""Replay only the reviewed sewn wool shape on the exact published Orbital Blender source."""
import bpy, sys, numpy as np, json, hashlib
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1]
S=bpy.context.scene;assert S.get('Rework milestone')=='GoalOrbitalPearl'
SHA=lambda b:hashlib.sha256(b).hexdigest()
assert SHA(Path(bpy.data.filepath).read_bytes())=='d274019bc8c6855bb7aa9919f74e678028e7f4b83ff6e09552336e5148ec2f06'
sys.path.insert(0,str(R/'studio'));from common import base,finish
old=bpy.data.objects['04 • Oath scarf'];rig=bpy.data.objects['Armature'];D=R/'work'/(A[2] if len(A)>2 else 'collar-outer-reviewed');assert D.name in ('collar-outer-reviewed','collar-round-reviewed')
Q=D/'outer-cuff-runtime.npz';z=np.load(Q,allow_pickle=False);meta=json.loads((D/'geo-interface.json').read_text())
snap={o.name:base(o) for o in S.objects if o.type=='MESH' and o.name[:2].isdigit()}
assert len(snap)==31 and len(rig.data.bones)==65 and len(bpy.data.actions)==45 and SHA(snap[old.name].tobytes())==meta['old_scarf_positions_sha256']
assert np.array_equal(np.asarray(old.matrix_world),z['matrix_world']) and np.array_equal(np.asarray(old.matrix_local),z['matrix_local'])
V=z['V'];Wt=z['weights_head_spine03'];polys=[z['corners'][a:b].tolist() for a,b in zip(z['starts'],np.r_[z['starts'][1:],len(z['corners'])])]
assert len(V)==1106 and len(polys)==1120 and SHA(V.tobytes())==meta['positions_sha256']
m=bpy.data.meshes.new('Oath / sewn wool cuff');m.from_pydata(V.tolist(),[],polys);m.update()
name='04 • Oath outer roll study';o=bpy.data.objects.new(name,m);old.users_collection[0].objects.link(o);o.parent=old.parent
o.matrix_parent_inverse=old.matrix_parent_inverse.copy();o.matrix_local=old.matrix_local.copy()
for i,k in enumerate(('Head','spine_03')):
 G=o.vertex_groups.new(name=k)
 for j,w in enumerate(Wt[:,i]):
  if w>0:G.add([j],float(w),'REPLACE')
mod=o.modifiers.new('Original Kane rig','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=False
m.materials.append(bpy.data.materials['R4 • Oxblood'])
uv=m.uv_layers.new(name='PlateUV');uv.active_render=True;uv.data.foreach_set('uv',z['uv'].ravel())
for f in m.polygons:f.use_smooth=True
m.update();m.calc_loop_triangles()
assert np.array_equal(np.asarray([t.vertices for t in m.loop_triangles]),z['triangles'])
assert np.array_equal(np.asarray([t.loops for t in m.loop_triangles]),z['triangle_loops'])
assert np.max(np.abs(np.asarray([q.vector[:] for q in m.corner_normals])-z['loop_normals']))<2.e-6
for channel in ('hide_render','hide_viewport'):
 driver=o.driver_add(channel).driver;d=driver.variables.new();d.type='SINGLE_PROP';d.name='worn';d.targets[0].id=rig
 d.targets[0].data_path='["Helmet"]';driver.expression='worn > 0.5'
assert all(np.array_equal(base(bpy.data.objects[k]),s) for k,s in snap.items())
finish(R,'Goal'+tag,{'scope':'Append only reviewed raised Oath scarf fold; use stock Oxblood and original skinned bones. Fold off with helm, original scarf present in both states.', 'raw_peer_npz_sha256':SHA(Q.read_bytes()),
   'work_branch_parent':'930bd96b29ca40bd09c4840ea92bfc35f81de3b7','intact_old_meshes':len(snap),'original_animation_count':len(bpy.data.actions),
   'uv_and_topology_reproduced':True,'vertices':len(V),'original_helm_flag_hides_only_supplement':True},'Kane-R3-Body-Side.png')
