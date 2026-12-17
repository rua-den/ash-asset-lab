"""Fresh-process Blender import and rest / three poses per NLA track.

Geometry tests only. Not a full motion watch or collision-free guarantee.
Pass the exact review GLB, its SHA-256 and a JSON output path after --.
"""
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree

path, sha, receipt = sys.argv[sys.argv.index('--') + 1:]
assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == sha
bpy.ops.wm.read_factory_settings(use_empty=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
scene = bpy.context.scene
arm, = [obj for obj in scene.objects if obj.type == 'ARMATURE']
tracks = list(arm.animation_data.nla_tracks)
assert len(arm.data.bones) == 65 and len(tracks) == 53
arm.animation_data.action = None
for tr in tracks:
    tr.mute = True
hair = bpy.data.objects['K_Hair']
hood = bpy.data.objects['K_Hood']
eyes = bpy.data.objects['Eyes']
assert all(len(v.groups) == 1 and v.groups[0].group == hair.vertex_groups['Head'].index
           and v.groups[0].weight == 1 for v in hair.data.vertices)
assert all(len(t.strips) == 1 for t in tracks)
graph = bpy.context.evaluated_depsgraph_get()
required = [m for m in bpy.data.objects['K_Collar'].data.materials if m.name.startswith('KGR_R5_')]
assert len(required) == 7
assert all(i.packed_file for i in bpy.data.images if i.source == 'FILE')


def tree(ob, name=None):
    ev = ob.evaluated_get(graph)
    m = ev.data
    mat = m.materials.find(name) if name else 0
    assert mat >= 0
    return BVHTree.FromPolygons([ev.matrix_world @ v.co for v in m.vertices],
                                [f.vertices for f in m.polygons if f.material_index == mat])


def sample(f):
    scene.frame_set(int(f), subframe=f-int(f))
    graph.update()
    t = tree(hair)
    return len(t.overlap(tree(hood, 'KGR_R5_Oxblood'))), len(t.overlap(tree(eyes)))


rest = sample(1)
assert rest == (0,0), rest
counts = []
for tr in tracks:
    tr.mute = False
    strip = tr.strips[0]
    start, end = strip.frame_start, strip.frame_end
    for ratio in (0.,.5,.99):
        at = start + (end-start)*ratio
        counts.append((tr.name, ratio, *sample(at)))
    tr.mute = True
contacts = [list(row) for row in counts if row[2] or row[3]]
result = {'sha256':sha,'blender':bpy.app.version_string,'bones':len(arm.data.bones),
          'clips':len(tracks),'embedded_images':sum(bool(i.packed_file) for i in bpy.data.images),
          'hair_vertices':len(hair.data.vertices),'sampled_poses':len(counts),
          'rest_hair_vs_outer_hood_and_eyes':rest,
          'sample_fractions':[0.,.5,.99],
          'poses_with_intersections_clip_fraction_hood_eye_pairs':contacts,
          'scope':'Triangle pairs: hair vs outer hood and eyeballs only; no full clip or collar clearance claim.'}
Path(receipt).write_text(json.dumps(result,indent=2)+'\n')
assert not contacts, contacts
print('R5_REIMPORT_OK',len(tracks),len(counts),len(contacts))
