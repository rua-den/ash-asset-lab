"""Dense paired Blender diagnostic: same clip/frame/proxy for R1 and R2.
Nearest proxy with tolerance is not collision proof. Audit wrap, arm, leg,
trouser, boot, pouch contact separately against actual rendered geometry.
Usage: blender -b MODEL.blend -P audit_cloth.py -- receipt.json
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

CLIPS=['Idle_Loop','Walk_Loop','Walk_Formal_Loop','Jog_Fwd_Loop','Sprint_Loop','Sword_Attack','Roll','Crouch_Fwd_Loop']
NEIGHBOURS=['K_Outfit','K_Boots','K_Wraps','K_Gloves','K_Pouch','K_Mantle','K_MantleLap','K_Collar']

def bvh(obj,dg):
    ev=obj.evaluated_get(dg);me=ev.to_mesh()
    me.calc_loop_triangles()
    points=[ev.matrix_world@v.co for v in me.vertices]
    polys=[tuple(f.vertices) for f in me.loop_triangles]
    assert points and polys
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(points,polys,all_triangles=True),points

def near(points,shell):
    min_dist=float('inf')
    bad=0;max_inside=0.
    for p in points:
        co,n,k,distance=shell.find_nearest(p)
        if co is None:continue
        signed=(p-co).dot(n)
        min_dist=min(min_dist,distance)
        if signed<-.003 and distance<.12:
            bad+=1
            max_inside=max(max_inside,-signed)
    return {'vertices':len(points),'deep_vertices':bad,'deep_pct':bad*100./len(points),
            'min_dist_mm':1000.*min_dist,'max_signed_inside_mm':1000.*max_inside}

def read():
    from bpy import data,context
    scene=context.scene
    arm=data.objects['K_Cape'].parent;cape=data.objects['K_Cape'];pouch=data.objects['K_Pouch']
    shape=cape.data.shape_keys
    clip={t.name:t for t in arm.animation_data.nla_tracks}
    morph={t.name:t for t in shape.animation_data.nla_tracks} if shape else {}
    proxy=data.objects['_ProxyBody'];proxy.hide_set(False);proxy.hide_viewport=False
    result={}
    # Hold the same vertex indices in the lower 8% of cloth for every frame.
    # Dynamic 'lowest vertex' selection overstates movement by reordering folds.
    hem_indices=sorted(range(len(cape.data.vertices)),
        key=lambda i:cape.data.vertices[i].co.z)[:max(1,len(cape.data.vertices)//13)]
    def reset(name):
        for tracks in (clip,morph):
            for key,track in tracks.items():track.mute=key!=name
        if shape:
            for key in list(shape.key_blocks)[1:]:key.value=0.
        scene.frame_set(1)
    for name in CLIPS:
        reset(name)
        start=clip[name].strips[0].frame_start
        end=math.floor(clip[name].strips[0].frame_end+1e-5)
        rows=[]
        for f2 in range(int(start*2),int(end*2)+1):
            frame=f2/2
            scene.frame_set(int(frame),subframe=frame-int(frame))
            dg=context.evaluated_depsgraph_get()
            p,_=bvh(proxy,dg);ca,cap=bvh(cape,dg);pa,pa_pts=bvh(pouch,dg)
            cape_near=near(cap,p);pouch_near=near(pa_pts,p)
            samples={key:len(ca.overlap(bvh(data.objects[key],dg)[0])) for key in NEIGHBOURS}
            pouch_hits={key:len(pa.overlap(bvh(data.objects[key],dg)[0])) for key in ['K_Wraps','K_Gloves','K_Outfit']}
            local=arm.pose.bones['pelvis'].matrix.inverted()
            tips=[local@cap[i] for i in hem_indices]
            tip=sum(tips,Vector())/len(tips)
            rows.append({'frame':frame,'cape_vs_proxy':cape_near,'pouch_vs_proxy':pouch_near,
                         'cape_bvh_face_pairs':samples,'pouch_bvh_face_pairs':pouch_hits,
                         'tip_pelvis_local':[float(k) for k in tip]})
        result[name]=rows
        print('AUDIT_CLOTH', name,len(rows),flush=True)
    return result
if __name__=='__main__':
    output=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    raw=read()
    output.write_text(json.dumps({'renderer':'Blender CPU depsgraph','samples':sum(map(len,raw.values())),
                                  'tolerance_mm':3.,'clips':raw},indent=2)+'\n')
