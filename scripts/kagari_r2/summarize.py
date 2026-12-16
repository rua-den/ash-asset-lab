"""Build QA receipt from the actual paired renders and raw dense probes."""
import json
import math
from pathlib import Path
import sys

def stats(r):
    def count(src, *nodes):
        return sum(any(f[src][k]>0 for k in nodes) for f in r)
    def proxy(obj):
        return max(f[obj]['deep_pct'] for f in r)
    xyz=[]
    for axis in range(3):
        values=[f['tip_pelvis_local'][axis] for f in r]
        xyz.append(round(1000*(max(values)-min(values)),2))
    return {'samples':len(r),'hem_range_pelvis_mm_xyz':xyz,
          'cape_boot_pairs_frames':count('cape_bvh_face_pairs','K_Boots'),
          'cape_trouser_pairs_frames':count('cape_bvh_face_pairs','K_Outfit'),
          'pouch_wrap_or_glove_pairs_frames':count('pouch_bvh_face_pairs','K_Wraps','K_Gloves'),
          'cape_proxy_max_pct':round(proxy('cape_vs_proxy'),2),'pouch_proxy_max_pct':round(proxy('pouch_vs_proxy'),2)}

def main(parts):
    base,candidate,godot,log,out=(Path(p) for p in parts)
    a,b,c,d=[json.loads(f.read_text()) for f in (base,candidate,godot,log)]
    assert not c['pilot'] and c['body_hand_pose_sync']
    assert c['capture_count']==257 and c['viewport']==[1920,1080] and c['renderer']=='gl_compatibility'
    assert c['r1_sha256']==d['r1_glb_sha256'] and c['r2_sha256']==d['r2_glb_sha256']
    assert c['transition_blend_s']==.4 and d['skin_hierarchy_rest_inverse_binds_identical']
    assert all(x['weight_endpoint_delta_max']<=.0005 for x in c['loop_endpoints'].values())
    assert set(a['clips'])==set(b['clips'])
    results={}
    for clip in a['clips']:
        l=a['clips'][clip];r=b['clips'][clip]
        assert [f['frame'] for f in l]==[f['frame'] for f in r]
        results[clip]={'R1':stats(l),'R2':stats(r)}
    for name in ('Jog_Fwd_Loop','Sprint_Loop'):
        x,y=[results[name][i] for i in ('R1','R2')]
        assert y['cape_boot_pairs_frames']<x['cape_boot_pairs_frames']
        assert math.dist([0.,0.,0.],y['hem_range_pelvis_mm_xyz'])>50.
    stop_sequence=c['sequences'][2]
    assert stop_sequence['shot'][-1]==39
    stop=stop_sequence['frames']
    # AirLoad's exact clip blend is monotonic once the canonical running pose
    # enters a 0.4s blend; there is no instant reset of the sheet at that cut.
    assert stop[39]['clip']=='Idle_Loop' and stop[39]['tracks'][0]>.7
    assert stop[50]['tracks'][0]<.18 and stop[52]['tracks'][0]<.025
    settle=[{'frame':i,'AirLoad':stop[i]['tracks'][0]} for i in (37,38,39,40,42,45,48,50,51,52,65)]
    summary={'observed_clips':results,'samples_each_model':a['samples'],
              'Godot_runtime_cape_loop_endpoint_check':c['loop_endpoints'],'Godot_stop_frames':settle,
              'Godot_blend_duration_s':c['transition_blend_s'],
              'added_cloth_active_clips':[k for k,v in d['new_cape_weight_streams'].items() if v['active']],
              'original_joint_streams_equal':d['unchanged_joint_streams'],
              'scope':'Local asset-lab samples. BVH overlapping face pairs are a contact proxy; not screen coverage or proof for all scenes.'}
    out.write_text(json.dumps(summary,indent=2)+'\n')
    print('R2_QA_SUMMARY_OK',out.name)

if __name__=='__main__':main(sys.argv[1:])
