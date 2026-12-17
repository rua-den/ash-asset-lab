import bpy,bmesh,math,json,hashlib,collections
from pathlib import Path
from mathutils import Vector
C=bpy.context;D=bpy.data;s=C.scene
arm=D.objects['Armature']
actor=[o for o in s.objects if o.type=='MESH' and o.parent==arm]
face=next(o for o in actor if o.name.startswith('16'))
hair=next(o for o in actor if o.name.startswith('17'))
brows=next(o for o in actor if o.name.startswith('19'))
helmet=next(o for o in actor if o.name.startswith('01'))
head=[o for o in actor if o.name[:2] in ('16','17','18','19','20')]
report={'file':Path(D.filepath).name,'blender':bpy.app.version_string,'sha256':hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest(),'character_meshes':len(actor),'bones':len(arm.data.bones),'nla_tracks':len(arm.animation_data.nla_tracks),'actions':len(D.actions),'images_embedded':sum(bool(i.packed_file) for i in D.images),'shape_keys':list(face.data.shape_keys.key_blocks.keys()),'mesh_audit':[]}
assert len(actor)==31 and len(D.actions)==45 and len(arm.data.bones)==65
assert C.active_object==face and face.visible_get() and C.workspace.name=='01 Portrait'
assert len(face.data.shape_keys.key_blocks)==6
assert report['images_embedded']==17
assert s.camera and len([o for o in s.objects if o.type=='LIGHT'])==7
assert not any(i.source=='FILE' and not i.packed_file for i in D.images)
for mat in D.materials:
 if mat.use_nodes:assert all(l.is_valid for l in mat.node_tree.links),mat.name
bone_names=set(arm.data.bones.keys())
for o in sorted(actor,key=lambda o:o.name):
 m=o.data
 assert any(mod.type=='ARMATURE' and mod.object==arm for mod in o.modifiers),o.name
 assert m.uv_layers and len(m.vertices)>0 and len(m.polygons)>0
 bone_index={vg.index for vg in o.vertex_groups if vg.name in bone_names}
 errs=[abs(sum(g.weight for g in v.groups if g.group in bone_index)-1) for v in m.vertices]
 assert max(errs)<.002,(o.name,max(errs))
 assert all(math.isfinite(c) for v in m.vertices for c in v.co)
 report['mesh_audit'].append(dict(name=o.name,vertices=len(m.vertices),polygons=len(m.polygons),triangles=sum(len(p.vertices)-2 for p in m.polygons),max_bone_weight_error=max(errs)))
report['base_vertices']=sum(m['vertices'] for m in report['mesh_audit'])
report['base_polygons']=sum(m['polygons'] for m in report['mesh_audit'])
report['base_triangles']=sum(m['triangles'] for m in report['mesh_audit'])
report['edit_mode']={}
def toggle(worn):
 arm['Helmet']=worn;arm.update_tag();C.view_layer.update()
 assert helmet.hide_viewport==helmet.hide_render== (not worn)
 assert all(o.hide_viewport==o.hide_render==worn for o in head)
 assert all(o.visible_get()==(not worn) for o in head)
 assert helmet.visible_get()==worn
for worn in [True,False,True,False]:toggle(worn)
report['helmet_toggles']=4
for ob in [face,hair,brows]+[o for o in actor if o.name.startswith('02')]:
 bpy.ops.object.select_all(action='DESELECT')
 ob.select_set(True);C.view_layer.objects.active=ob
 assert bpy.ops.object.mode_set(mode='EDIT')=={'FINISHED'}
 bm=bmesh.from_edit_mesh(ob.data)
 assert len(bm.verts)>0 and len(bm.faces)>0
 bm.verts.ensure_lookup_table()
 vert=bm.verts[min(len(bm.verts)-1,512)]
 save=vert.co.copy()
 vert.select_set(True);vert.co.x+=.0005
 bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
 assert vert.select and (vert.co-save).length>.00049
 vert.co=save;vert.select_set(False);bmesh.update_edit_mesh(ob.data,loop_triangles=False,destructive=False)
 report['edit_mode'][ob.name]='Vertex selected, moved 0.5 mm and restored in a disposable session'
 bpy.ops.object.mode_set(mode='OBJECT')
 C.view_layer.update()
def points(ob):
 ev=ob.evaluated_get(C.evaluated_depsgraph_get())
 return [v.co.copy() for v in ev.data.vertices]
before=points(face)
report['shape_key_max_displacement_mm']={}
for key in list(face.data.shape_keys.key_blocks)[1:]:
 val=key.value; key.value=1
 C.view_layer.update()
 pts=points(face)
 delta=max((p-q).length for p,q in zip(pts,before))
 report['shape_key_max_displacement_mm'][key.name]=round(delta*1000,4)
 assert delta>.0002,key.name
 if key.name.startswith('Brow Lift'):assert abs(brows.data.shape_keys.key_blocks[key.name].value-1)<1e-5
 key.value=val
 C.view_layer.update()
assert all(d.driver.is_valid for o in head+[helmet] for d in o.animation_data.drivers)
# Compare skinning to the undeformed vertex with all expression keys neutral.
for key in list(face.data.shape_keys.key_blocks)[1:]:key.value=0
C.view_layer.update()
# The action test only evaluates weighted base vertices, not render subdivision.
for o in actor:
 for modifier in o.modifiers:
    if modifier.type=="SUBSURF":modifier.show_viewport=False
tracks=arm.animation_data.nla_tracks
assert len(tracks)==len(D.actions)==45
report['animation_check']=[]
for t in tracks:t.mute=True
for t in tracks:
 t.mute=False
 frame=int((t.strips[0].frame_start+t.strips[0].frame_end)/2)
 s.frame_set(frame)
 deps=C.evaluated_depsgraph_get()
 ev=face.evaluated_get(deps)
 expected=arm.pose.bones['Head'].matrix@arm.data.bones['Head'].matrix_local.inverted()@face.data.vertices[5020].co
 actual=ev.data.vertices[5020].co
 drift=(actual-expected).length
 assert drift<.00001,(t.name,frame,drift)
 assert all(math.isfinite(x) for b in arm.pose.bones for x in b.head)
 report['animation_check'].append(dict(track=t.name,frame=frame,head_vertex_error_mm=round(drift*1000,5)))
 t.mute=True
report['status']='PASS'
for ob in head:
 if ob.name[:2]=='20':continue
 assert ob.data.uv_layers.get('Kane.Paint')
 assert ob.data.attributes.get('PaintMask')
assert D.node_groups['Kane R4 | Art direction'].nodes['Art influence'].outputs[0].default_value==1
assert not any(o.type=='EMPTY' and o.empty_display_type=='IMAGE' for o in s.objects)
assert s.camera==D.objects['Kane | Portrait']
assert all(len(o.data.uv_layers)>0 for o in actor)
assert not s.use_nodes or not any(n.type=='IMAGE' for n in s.node_tree.nodes)
print('UV and render checks passed')
print('QA',json.dumps({k:v for k,v in report.items() if k not in ['animation_check','mesh_audit']},ensure_ascii=False))
(Path(D.filepath).parent/'QA.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
