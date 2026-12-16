"""Additional R8 read-only checks. Run AFTER the unchanged R7 reimport suite."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree

if not __debug__:
    raise RuntimeError('Do not disable assertions')
source, digest, output = sys.argv[sys.argv.index('--') + 1:]
assert sha256(Path(source).read_bytes()).hexdigest() == digest
bpy.ops.wm.read_factory_settings(use_empty=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(Path(source).resolve()))
scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
arm, = [o for o in scene.objects if o.type == 'ARMATURE']
hair, collar, train = (scene.objects[k] for k in ('K_Hair', 'K_Collar', 'K_Cape_R2_Seamed'))
stacks = [arm] + [o.data.shape_keys for o in scene.objects if o.type == 'MESH' and o.data.shape_keys]
tris = {m: [p.vertices[:] for p in m.data.polygons if m != collar or p.material_index == 1]
        for m in (train, hair, collar)}
assert all(tris.values())
defined = [frozenset(t) for t in tris[train]]
morph = train.data.shape_keys.key_blocks['V12_FastCurtain']


def tree(m):
    obj = m.evaluated_get(graph)
    return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices],
                                 tris[m], all_triangles=True)


def choose(name):
    for stack in stacks:
        if not stack.animation_data:
            continue
        stack.animation_data.action = None
        for tr in stack.animation_data.nla_tracks:
            tr.mute = tr.name != name
        if stack != arm:
            for key in stack.key_blocks[1:]:
                key.value = 0
    for bone in arm.pose.bones:
        bone.matrix_basis.identity()


def sample(f):
    scene.frame_set(int(f), subframe=f-int(f))
    graph.update()


count = 0
hits = {}
sail = []
dense = {'Idle_Loop', 'Walk_Loop', 'Sprint_Loop', 'Jog_Fwd_Loop',
         'Jump_Start', 'Jump_Loop', 'Jump_Land', 'Roll'}
for tr in arm.animation_data.nla_tracks:
    choose(tr.name)
    strip, = tr.strips
    start, end = strip.frame_start, strip.frame_end
    sprint = tr.name == 'Sprint_Loop'
    phases = {round(start + (end-start)*p, 6) for p in (0.,.5,.99)}
    if tr.name in dense or tr.name.startswith('KGR_'):
        phases.update(range(math.ceil(start), math.floor(end)+1))
    for frame in sorted(phases):
        sample(frame)
        assert abs(morph.value - (.94 if sprint else 0.)) < 1e-4, (tr.name, frame, morph.value)
        pairs = len(tree(hair).overlap(tree(collar)))
        if pairs:
            hits.setdefault(tr.name, []).append([round(frame,3), pairs])
        count += 1
    if sprint:
        for k in range(49):
            f = start + (end-start)*k*.999/48.
            sample(f)
            mesh = tree(train)
            overlaps = sum(i < j and defined[i].isdisjoint(defined[j]) for i,j in mesh.overlap(mesh))
            sail.append([round(f,4), overlaps])
assert count == 658 and len(sail) == 49
summary = {'sha256': digest, 'blender': bpy.app.version_string,
           'sample_count': count, 'sprint_nonadjacent_self_pairs': sail,
           'fast_curtain': '0.94 in sprint, 0 in other clips, sampled',
           'hair_linen_poses': sum(map(len, hits.values())), 'hair_linen_triangle_pairs': hits}
Path(output).write_text(json.dumps(summary, indent=2)+'\n')
print('R8_SUPPLEMENT', digest, count, 'sprint self-contacts', sum(r[1] for r in sail),
      'hair-linen poses', summary['hair_linen_poses'], 'clips', list(hits))
assert not any(row[1] for row in sail)
