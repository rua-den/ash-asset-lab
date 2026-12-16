"""Read-only animation and intersection probes on a fresh GLB, not a visual sign-off.
Usage: blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 4
       -P scripts/kagari_r17/trim.py -- file.glb hash results.json
"""
import hashlib
import json
from pathlib import Path
import sys
import math
from collections import Counter
import bpy
from mathutils.bvhtree import BVHTree

if not __debug__:
    raise RuntimeError('Run the checks without -O or -OO')

path,sha,dest = sys.argv[sys.argv.index('--')+1:]
assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
bpy.ops.wm.read_factory_settings(use_empty=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
sc=bpy.context.scene
arm,=[o for o in sc.objects if o.type=='ARMATURE']
all_keys=[o.data.shape_keys for o in sc.objects if o.type=='MESH' and o.data.shape_keys]
tracks=list(arm.animation_data.nla_tracks)
assert len(arm.data.bones)==65 and len(tracks)==53 and len(all_keys)==3
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert sorted(len(o.key_blocks)-1 for o in all_keys)==[2,2,9]
graph=bpy.context.evaluated_depsgraph_get()
hair=sc.objects['K_Hair']
assert all(len(v.groups)==1 and v.groups[0].group==hair.vertex_groups['Head'].index
           and v.groups[0].weight==1 for v in hair.data.vertices)
# Check old and candidate contact on the visible cuff band and jaw.
# Restrict the shell to newly added triangles, not the neck underneath.
collar=sc.objects['K_Collar'].data
new=sum(p.material_index==0 for p in collar.polygons)==3692
assert sum(p.material_index==0 for p in collar.polygons) in (3300,3692)
items={'hair':'K_Hair','face':'Superhero_Female','upper':'K_Collar',
       'body':'K_Outfit.001','sleeve':'K_Wraps','bib':'K_Collar'}
pairs=('upper:hair','upper:face','bib:face','sleeve:body')
if new:
    items['lip']='K_Collar'
    pairs+=('lip:hair','lip:face')
corners={}
for key,name in items.items():
    m=sc.objects[name].data
    groups=[p for p in m.polygons]
    if key in ('upper','lip'):
        groups=[p for p in groups if p.material_index==0]
        groups=groups[3300:] if key=='lip' else groups[:3300]
    elif key=='bib':
        groups=[p for p in groups if p.material_index==1]
    elif key=='sleeve':
        groups=[p for p in groups if p.material_index in (3,4) and .413<=abs(p.center.x)<=.439]
    elif key=='face':
        groups=[p for p in groups if p.center.z>1.548]
    corners[key]=[p.vertices[:] for p in groups]
    assert corners[key],key

def inspect():
    graph.update()
    trees={}
    for k,name in items.items():
        ob=sc.objects[name].evaluated_get(graph)
        trees[k]=BVHTree.FromPolygons([ob.matrix_world@p.co for p in ob.data.vertices],corners[k],all_triangles=True)
    ans={}
    for key in pairs:
        x,y=key.split(':')
        value=len(trees[x].overlap(trees[y]))
        if value:ans[key]=value
    return ans

def choose(name=None):
    for ob in [arm]+all_keys:
        if ob.animation_data:
            ob.animation_data.action=None
            for tr in ob.animation_data.nla_tracks:tr.mute=tr.name!=name
        if ob!=arm:
            for key in ob.key_blocks[1:]:key.value=0
    for b in arm.pose.bones:b.matrix_basis.identity()

choose()
sc.frame_set(1)
rest=inspect()
hits=Counter()
dense_hits=Counter()
motion=[]
pose_count=0
dense_count=0
dense={'Sprint_Loop','Jog_Fwd_Loop','Jump_Land','Jump_Loop','Jump_Start','Roll','Idle_Loop','Walk_Loop'}
for tr in tracks:
    assert len(tr.strips)==1
    s=tr.strips[0]
    choose(tr.name)
    is_dense=tr.name in dense or tr.name.startswith('KGR_')
    positions={round(s.frame_start+v*(s.frame_end-s.frame_start),6) for v in (0.,.5,.99)}
    if is_dense:positions.update(range(math.ceil(s.frame_start),math.floor(s.frame_end)+1))
    rows=[]
    for f in sorted(positions):
        sc.frame_set(int(f),subframe=f-int(f))
        result=inspect()
        hits.update(result.keys())
        pose_count+=1
        if is_dense:
            dense_hits.update(result.keys())
            dense_count+=1
        if result:rows.append([round(f,3),result])
    motion.append(dict(name=tr.name,samples=len(positions),dense=is_dense,hits=rows))
out=dict(sha256=sha,blender=bpy.app.version_string,bones=len(arm.data.bones),clips=len(tracks),
         landmarks=[0,.5,.99],dense_count=dense_count,total_samples=pose_count,
         sample_scope='3 fractions each; every Blender frame for dense clips, with synchronized morph tracks.',
         interpretation='Triangle pair hits, including hidden intersections under attached fittings; not visual glitch counts.',
         pairs=pairs,rest=rest,hits_by_pose=dict(hits),dense_hits_by_pose=dict(dense_hits),motion=motion)
Path(dest).write_text(json.dumps(out,separators=(',',':'))+'\n')
print('R17_TRIM',sha,len(tracks),pose_count,rest,dict(hits),flush=True)
assert pose_count==658 and dense_count>0
