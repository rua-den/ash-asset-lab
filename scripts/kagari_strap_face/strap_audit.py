"""Evaluated continuous-motion strap samples; not animation or material edits."""
import json,sys,hashlib
from pathlib import Path
from math import isfinite
import bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_goal_combat'),str(HERE.parent/'kagari_cloak_v11')]
from author import stage
from audit import surface
CLIPS=('Idle_Loop','Jump_Start','Jump_Loop','Jump_Land','Sprint_Loop')

def run(out):
    arm=bpy.data.objects['Armature']
    strap=bpy.data.objects['K_LeatherRig']
    outfit=bpy.data.objects['K_Outfit']
    hardware=bpy.data.objects['K_Hardware']
    cape=bpy.data.objects['K_Cape']
    dg=bpy.context.evaluated_depsgraph_get()
    edges=[tuple(e.vertices)for e in strap.data.edges]
    rest=[(strap.data.vertices[i].co-strap.data.vertices[j].co).length for i,j in edges]
    band={i for i,v in enumerate(strap.data.vertices)if v.co.z>.78}
    upper_buckle=tuple(v.index for v in hardware.data.vertices if v.co.z>.78)
    output={}
    for clip in CLIPS:
        t=arm.animation_data.nla_tracks[clip]
        start=min(s.frame_start for s in t.strips);end=max(s.frame_end for s in t.strips)
        samples=[]
        for k in range(round(2*(end-start))+1):
            f=start+.5*k
            stage(arm,cape,clip,f)
            a=surface(strap,dg);p=surface(outfit,dg);slot=surface(hardware,dg)
            measured=[]
            for (i,j),r in zip(edges,rest):
                if r<.001 or i not in band or j not in band:continue
                d=(a.coords[i]-a.coords[j]).length
                measured.append((d-r,d/r,d,r,[i,j]))
            d,ratio,posed,ref,ids=max(measured)
            crosses=sum(1 for q,i in a.tree.overlap(p.tree) if all(j in band for j in a.tri[q]))
            clasp=[]
            for i in upper_buckle:
                pos=slot.coords[i]
                _point,_normal,_index,distance=a.tree.find_nearest(pos)
                if distance is not None:clasp.append(distance)
            samples.append({'frame':f,'max_extension_m':d,'edge_ratio':ratio,'edge_posed_m':posed,
                'edge_rest_m':ref,'edge_vertices':ids,'severe_edges':sum(e[0]>.020 and e[1]>2 for e in measured),
                'upper_band_outfit_overlap_pairs':crosses,'upper_buckle_max_nearest_strap_m':max(clasp)})
        worst=max(samples,key=lambda r:r['max_extension_m'])
        output[clip]={'evaluated_half_frames':len(samples),'witnesses':samples,
            'severe_frames':sum(v['severe_edges']>0 for v in samples),'worst':worst,
            'overlap_frames':sum(bool(v['upper_band_outfit_overlap_pairs'])for v in samples),
            'max_buckle_gap_m':max(v['upper_buckle_max_nearest_strap_m']for v in samples)}
        print("KAGARI_DF_STRAP",clip,len(samples),round(worst['max_extension_m']*1000,3),
              "severe",output[clip]['severe_frames'],"outfit-contact",output[clip]['overlap_frames'],flush=True)
    h=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    out.write_text(json.dumps({'blend_sha256':h,'half_frame_evaluation':True,'clips':output},indent=2)+'\n')

if __name__=='__main__':run(Path(sys.argv[sys.argv.index('--')+1]))
