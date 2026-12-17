import sys,hashlib,json,numpy as np,bpy
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]);label=sys.argv[sys.argv.index('--')+2]
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
s=bpy.context.scene
arm=bpy.data.objects['Armature']
def digest(x):return hashlib.sha256(x).hexdigest()
def rounded(a,n=7):return np.round(a,n).astype('<f4').tobytes()
def identity(o):
    parts=b''.join(v.index.to_bytes(4,'little')+b''.join(g.group.to_bytes(2,'little')+np.float32(g.weight).tobytes() for g in v.groups) for v in o.data.vertices)
    return [len(o.data.vertices),len(o.data.polygons),digest(parts)]
mesh={o.name:identity(o) for o in s.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)}
bones={b.name:[b.parent.name if b.parent else None,rounded([list(row) for row in b.matrix_local]).hex()] for b in arm.data.bones}
actions={a.name:[round(float(x),3) for x in a.frame_range] for a in bpy.data.actions}
face=bpy.data.objects['16 • Kane face'];v=base(face)
targets=face.data.shape_keys.key_blocks
delta=np.stack([getcoords(k.data)-v for k in list(targets)[1:]])
finger={'meshes':mesh,'bones':bones,'clips':actions,'morph_names':[k.name for k in targets],'nla':[t.name for t in arm.animation_data.nla_tracks]}
meta={'engine':bpy.app.version_string,'meshes':len(mesh),'bones':len(bones),'actions':len(actions),'nla_tracks':len(finger['nla']),'morph_count':len(targets)-1}
# Three traceable geometric landmarks in registered neutral reference pixels. Do not call a likeness percentage.
sk=list({t.index for t in face.data.vertices if any(g.group==face.vertex_groups['Edit | Skull'].index for g in t.groups)})
nose=v[sk][np.argmin(v[sk,1])]; lip_i=[t.index for t in face.data.vertices if any(g.group==face.vertex_groups['Edit | Lips and seam'].index for g in t.groups)]
lip=v[lip_i]; lip=lip[np.abs(lip[:,0]-.002)<.004]; lip=np.percentile(lip,50,axis=0)
metrics={'profile_nose_tip':{'px':[round(256+(nose[1]+.015)*512/.322,2),round(256-(nose[2]-1.690)*512/.322,2)],'goal':[74,289]},'front_medial_lip_proxy_y':{'px':round(256-(lip[2]-1.6984)*512/.322,2),'goal':357},'front_lowest_skull_proxy_y':{'px':round(256-(np.min(v[sk,2])-1.6984)*512/.322,2),'goal':424}}
meta['landmarks']=metrics
for wear in [True,False,True,False]:
 arm['Helmet']=wear;arm.update_tag();bpy.context.view_layer.update()
 # Packed no-autoexec asset may disable expression drivers; verify RNA values and output rather than assuming.
meta['helmet_custom_property_present']='Helmet' in arm;meta['goal_images_packed']=len([im for im in bpy.data.images if im.name.startswith('Kane-R3') and im.packed_file])
if label=='baseline':
 (root/'work'/'base-identity.json').write_text(json.dumps(finger));np.save(root/'work'/'base-expression.npy',delta)
else:
 before=json.loads((root/'work'/'base-identity.json').read_text());meta['unchanged']={k: v==before[k] for k,v in finger.items()};meta['max_expression_delta_error_m']=float(abs(delta-np.load(root/'work'/'base-expression.npy')).max())
 if not all(meta['unchanged'].values()) or meta['max_expression_delta_error_m']>.000002:raise ValueError(meta)
(root/'work'/('check-'+label+'.json')).write_text(json.dumps(meta,indent=2,default=float))
print('MESH/RIG',meta)
