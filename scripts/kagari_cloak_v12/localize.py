"""Locate inherited geometric contacts in cloth's original 43×31 coordinate lattice."""
from collections import Counter
from pathlib import Path
from math import ceil
import json,sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
from audit import surface,CONTACT_PARTS
from turntable import pose
CLIPS=('Death01','Pistol_Reload','PickUp_Table')
def run():
    c=bpy.data.objects['K_Cape'];a=c.parent
    rows={}
    names=CLIPS if '--clips' not in sys.argv else tuple(sys.argv[sys.argv.index('--clips')+1].split(','))
    for name in names:
        s=a.animation_data.nla_tracks[name].strips[0]
        k=ceil(s.frame_end-s.frame_start)
        step=.5 if '--half' in sys.argv else 1.
        frames=[s.frame_start+j*step for j in range(ceil((s.frame_end-s.frame_start)/step))]+[s.frame_end]
        rows[name]=[]
        hits=Counter()
        for t in frames:
            pose(name,t);dg=bpy.context.evaluated_depsgraph_get()
            m=surface(c,dg)
            out=[]
            for n in CONTACT_PARTS:
                if n in ('K_Mantle','K_Collar','K_MantleLap'):continue
                other=surface(bpy.data.objects[n],dg)
                pairs=m.tree.overlap(other.tree)
                if not pairs:continue
                ids={k for i,_ in pairs for k in m.tri[i]}
                us=[k%43/21.-1 for k in ids]
                vs=[min(1.,k//43/30.) for k in ids]
                near=[m.coords[k] for k in ids]
                center=[sum(v[j]for v in near)/len(near)for j in range(3)]
                hits[n]+=len(pairs)
                out.append({'object':n,'pair_count':len(pairs),'u_bounds':[min(us),max(us)],
                            'v_bounds':[min(vs),max(vs)],'uv_center':[sum(us)/len(us),sum(vs)/len(vs)],
                            'world_center':center})
            rows[name].append({'frame':float(t),'contacts':out})
        print("BASELINE_CLOAK_LOCALIZATION",name,len(frames),sum(bool(r['contacts'])for r in rows[name]),
              sorted(hits.items()),flush=True)
    Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':run()
