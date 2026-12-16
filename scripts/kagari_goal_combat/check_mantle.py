"""Sample isolated garment-to-clothed sleeve interaction, separate from cloak."""
import json,sys
from pathlib import Path
import bpy
from math import sqrt
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
import audit as QA
import author as A
from choreography import MOVES
def main(out):
    bpy.context.view_layer.update()
    arm=bpy.data.objects['Armature']
    cap=bpy.data.objects['K_Cape']
    mantle=bpy.data.objects['K_Mantle']
    outfit=bpy.data.objects['K_Outfit']
    dg=bpy.context.evaluated_depsgraph_get()
    coll={}
    for n,x in MOVES.items():
        loc=[]
        for frame in range(x['end']+1):
            A.stage(arm,cap,n,1+frame*.8)
            above={s:round(arm.pose.bones['lowerarm_'+s].head.z-arm.pose.bones['upperarm_'+s].head.z,3) for s in ('l','r')}
            m=QA.surface(mantle,dg);o=QA.surface(outfit,dg)
            hit=m.tree.overlap(o.tree)
            shoulders={s:0 for s in ('l','r')}
            for j,i in hit:
                # Use the original mantle's vertex indices to separate
                # shoulder triangles from intentionally close front neck lap.
                tri=m.tri[j]
                c=sum(mantle.data.vertices[k].co.x for k in tri)/3
                if abs(c)>.124:
                    shoulders['l' if c>0 else 'r']+=1
            loc.append({'frame':frame,'sleeve_overlap_pairs':shoulders,'all_mantle_outfit_pair_count':len(hit),'elbow_minus_shoulder_z':above})
        coll[n]=loc
        print('KGR_MANTLE_DIAG',n,'shoulder-contact frames',sum(bool(sum(q['sleeve_overlap_pairs'].values()))for q in loc),flush=True)
    out.write_text(json.dumps(coll,indent=2)+'\n')
if __name__=='__main__':main(Path(sys.argv[sys.argv.index('--')+1]))
