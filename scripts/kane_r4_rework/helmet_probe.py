"""Probe the real visibility drivers in Blender, including toggling on a file reopened with auto-execution off."""
from pathlib import Path
import sys,json,bpy
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);lab=argv[1];rig=bpy.data.objects['Armature'];helm=bpy.data.objects['01 • Vesper helm'];orig=rig['Helmet'];rows=[]
for on in [False,True,False,True]:
 rig['Helmet']=float(on);rig.update_tag();bpy.context.view_layer.update();bpy.context.scene.frame_set(bpy.context.scene.frame_current);bpy.context.view_layer.update()
 ev=helm.evaluated_get(bpy.context.evaluated_depsgraph_get())
 rows.append({'requested':on,'surfaces_hidden_render':bool(ev.hide_render),'surfaces_hidden_viewport':bool(ev.hide_viewport)})
rig['Helmet']=orig
drivers=[{'output':f.data_path,'expression':f.driver.expression,'source':[(v.name,[(t.id.name,t.data_path) for t in v.targets if t.id]) for v in f.driver.variables]} for f in helm.animation_data.drivers] if helm.animation_data else []
valid=all(row['surfaces_hidden_render'] is not row['requested'] and row['surfaces_hidden_viewport'] is not row['requested'] for row in rows)
data={'engine':bpy.app.version_string,'helm_object':helm.name,'rows':rows,'drivers':drivers,'follows_requested_visibility':valid};print(data);(root/'work'/('helmet-'+lab+'.json')).write_text(json.dumps(data,indent=2))
