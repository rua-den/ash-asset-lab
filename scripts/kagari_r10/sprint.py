"""R10 exact GLB: dense sprint seam check. Read-only evaluation after import."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import bpy
from mathutils.bvhtree import BVHTree

if not __debug__ or not bpy.app.background:
    raise RuntimeError('Use a disposable background QA process with assertions enabled')
src,sha,output=sys.argv[sys.argv.index('--')+1:]
assert sha256(Path(src).read_bytes()).hexdigest()==sha
bpy.ops.wm.read_factory_settings(use_empty=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(Path(src).resolve()))
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
arm,=[o for o in scene.objects if o.type=='ARMATURE']
instances=[arm]+[o.data.shape_keys for o in scene.objects if o.type=='MESH' and o.data.shape_keys]
for block in instances:
    if not block.animation_data:
        continue
    block.animation_data.action=None
    for tr in block.animation_data.nla_tracks:
        tr.mute=tr.name!='Sprint_Loop'
    if block!=arm:
        for key in block.key_blocks[1:]:
            key.value=0.
for bone in arm.pose.bones:
    bone.matrix_basis.identity()
strip,=arm.animation_data.nla_tracks['Sprint_Loop'].strips
objects={k:scene.objects[n] for k,n in [('cape','K_Cape_R2_Seamed'),('mantle','KGR_V4_Three_Panel_Mantle'),
    ('lapel','K_MantleLap'),('cowl','K_Collar'),('hood','K_Hood')]}
tri={k:[tuple(p.vertices) for p in o.data.polygons] for k,o in objects.items()}
assert len(objects['cape'].data.vertices)==36*43 and len(tri['cape'])==2940
key=objects['cape'].data.shape_keys.key_blocks['V12_FastCurtain']
first=[min(row)//43 for row in tri['cape']]
faces=[set(face) for face in tri['cape']]


def sample(t):
    frame=strip.frame_start+(strip.frame_end-strip.frame_start)*t
    scene.frame_set(int(frame),subframe=frame-int(frame))
    dg.update()
    assert abs(key.value-.94)<1.e-4
    trees={}
    for k,ob in objects.items():
        mesh=ob.evaluated_get(dg)
        trees[k]=BVHTree.FromPolygons([mesh.matrix_world@v.co for v in mesh.data.vertices],
                                       tri[k],all_triangles=True)
    cloth=trees.pop('cape')
    own=sum(i<j and faces[i].isdisjoint(faces[j]) for i,j in cloth.overlap(cloth))
    hits={}
    extra=0
    for k,tr in trees.items():
        pairs=cloth.overlap(tr)
        if pairs:
            starts=[first[i] for i,j in pairs]
            extra+=sum(row>=3 for row in starts)
            hits[k]={'pairs':len(pairs),'occupied_rows':sorted(set(starts))}
    return {'phase':round(t,6),'self':own,'free_cloth':extra,'details':hits}


rows=[sample(.999*i/96) for i in range(97)]
summary={'sha256':sha,'blender':bpy.app.version_string,'sprint_samples':len(rows),
         'non_adjacent_pairs':sum(r['self'] for r in rows),
         'pairs_beyond_attachment':sum(r['free_cloth'] for r in rows),
         'all_pairs':sum(q['pairs'] for r in rows for q in r['details'].values()),
         'samples':rows}
Path(output).write_text(json.dumps(summary,indent=2)+'\n')
print('SPRINT',sha,len(rows),summary['non_adjacent_pairs'],summary['pairs_beyond_attachment'],summary['all_pairs'])
