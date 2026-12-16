"""Compare matched Blender 5 audit receipts; do not silently erase FAILs."""
import json,sys
from pathlib import Path

EXCLUDED_ATTACHMENT={"K_Mantle","K_MantleLap","K_Collar"}

def summary(frames):
    def count(*parts):
        return sum(any(x['contacts'].get(p,0)>0 for p in parts) for x in frames)
    return {
      "frames":len(frames),
      "any_actual_contact":sum(any(value for label,value in x["contacts"].items()
                                   if label not in EXCLUDED_ATTACHMENT) for x in frames),
      "actual_contact_parts":{label:{"frames":count(label),"peak_pairs":max(x['contacts'][label] for x in frames),
            "peak_frame":max(frames,key=lambda x:x["contacts"][label])["frame"]}
            for label in sorted(frames[0]["contacts"])
            if label not in EXCLUDED_ATTACHMENT and count(label)},
      "boot":count('K_Boots'), "clothes_body":count('K_Outfit','Superhero_Female'),
      "hand_wrap":count('K_Gloves','K_Wraps'), "pouch":count('K_Pouch'),
      "any_proxy_over_3mm":sum(x['proxy_inside_vertices_over_3mm']>0 for x in frames),
      "unsafe_self_pairs_max":max(x['self_pairs'] for x in frames),
      "hem_width_growth":max(x['hem_width_over_rest'] for x in frames),
      "arc_ratio_min_max":[min(x['arc_ratio']for x in frames),max(x['arc_ratio']for x in frames)]
    }

def main():
    base,candidate,out=map(Path,sys.argv[1:])
    r2,c=(json.loads(p.read_text()) for p in [base,candidate])
    assert r2['topology']['triangle_total']==c['topology']['triangle_total']
    assert r2['lock']==c['lock'], 'Protected-model fingerprint changed'
    assert r2['poses'].keys()==c['poses'].keys(), 'Different sample coverage'
    rows={name:{'R2':summary(r2['poses'][name]),'candidate':summary(vals)}for name,vals in c['poses'].items()}
    heels={}
    for clip in set(rows)&{'Jog_Fwd_Loop','Sprint_Loop'}:
        heels[clip]={}
        for side in ('L','R'):
            poses=c['poses'][clip]
            high=max(poses,key=lambda p:p['heel'][side]['world_up_heel_above_pelvis'])
            h=high['heel'][side]
            all_contacts=sum(p['heel'][side]['overlap_pairs']>0 for p in poses)
            min_clear=min(p['heel'][side]['nearest_vertex_to_cape_m'] for p in poses)
            foot=c['heels'][side]['foot_length_m']
            heels[clip][side]={'peak_frame':high['frame'],
                  'peak_3d_sample_distance_m':h['nearest_vertex_to_cape_m'],
                  'peak_side_orthographic_hem_distance_m':h['side_projected_hem_gap_m'],
                  'peak_side_gap_relative_to_foot_length':h['side_projected_hem_gap_m']/foot,
                  'min_3d_sample_distance_m':min_clear,
                  'frames_with_heel_triangle_pairs':all_contacts}
    c_bad=[(name,rec['candidate']['any_actual_contact'])
          for name,rec in rows.items()]
    result={"baseline_sha256":r2['blend_sha256'],"candidate_sha256":c['blend_sha256'],
             "scope_lock_passed":True,"bones":c['lock']['bone_count'],"clips_model":c['lock']['clip_count'],
             "runtime_samples_each":c["scored_frame_samples"],"topology":c["topology"],
             "rest_geometry":{"R2":r2["standing_basis"],"candidate":c["standing_basis"]},
             "heel_summary":heels,"clips":rows,
             "clip_count_tested":len(rows),
             "full_no_contact_verified": not any(value for _,value in c_bad) and
                       not any(val for key,val in c['rest']['contacts'].items() if key not in EXCLUDED_ATTACHMENT),
             "rest_actual_contacts": {key:val for key,val in c['rest']['contacts'].items()
                                      if key not in EXCLUDED_ATTACHMENT},
             "caution":"BVH contacts/proxy depths are geometric diagnostics, not screen pixel coverage. "
                       "Fast mixed-pose render and playback do not certify production game."}
    out.write_text(json.dumps(result,indent=2)+'\n')
    for name,k in sorted(c_bad,key=lambda p:-p[1])[:20]:
        print(name,k,rows[name])
    print("CLOAK_REPORT",out,len(rows),result["runtime_samples_each"],"frames per model")
if __name__=='__main__':
    main()

