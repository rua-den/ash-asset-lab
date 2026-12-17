import sys,json,hashlib,bpy
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene;report={'engine':bpy.app.version_string,'active_scene':s.name,'open_workspace':bpy.context.window.workspace.name if bpy.context.window else None,'workspaces':{},'original':{},'inferred':{},'unpacked_images':[],'packed_verified':0}
for ws in ['01 Portrait','02 Face','03 Profile','04 Compare']:
 w=bpy.data.workspaces[ws];report['workspaces'][ws]=[]
 for ar in [a for screen in w.screens for a in screen.areas]:
  sp=ar.spaces.active
  if ar.type=='VIEW_3D':
   report['workspaces'][ws].append({'type':ar.type,'camera':sp.camera.name if sp.camera else None,'perspective':sp.region_3d.view_perspective,'overlays':sp.overlay.show_overlays})
  elif ar.type=='IMAGE_EDITOR':report['workspaces'][ws].append({'type':ar.type,'image':sp.image.name if sp.image else None})
for o in s.objects:
 if o.type!='CAMERA' or not (o.name.startswith('RW Goal')or o.name.startswith('RW Inferred')):continue
 b=o.data.background_images[0];p=b.image.packed_file;assert o.data.show_background_images and b.show_background_image and p
 sha=hashlib.sha256(p.data).hexdigest();inf=o.name.startswith('RW Inferred')
 if inf:assert sha==o['Source SHA256']
 report['inferred' if inf else 'original'][o.name]={'packed':True,'image':b.image.name,'sha256':sha,'alpha':round(float(b.alpha),2),'front_display':b.display_depth=='FRONT','ortho':o.data.type=='ORTHO'}
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:report['unpacked_images'].append(im.name)
 elif im.packed_file:report['packed_verified']+=1
assert not report['unpacked_images'] and len(report['inferred'])==4 and len(report['original'])==6 and all(report['workspaces'].values())
print('REOPEN VERIFIED',report['open_workspace'],len(report['original']),len(report['inferred']),report['packed_verified']);(root/'work/final-cameras.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
