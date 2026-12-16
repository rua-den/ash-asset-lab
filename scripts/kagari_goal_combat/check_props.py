"""Character-model ray witnesses for new ephemeral preview props.

Thin centerline only; no claim of full swept-volume/capsule collision. Arm or
cape triangle hits are reported instead of inferring contacts from image angle.
"""
import json,sys
from pathlib import Path
import bpy
from mathutils import Vector as V
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
import audit as Q
import author as A
from choreography import MOVES
NODES=('K_Outfit','K_Wraps','K_Collar','K_Hood','K_Hair','K_Cape','Superhero_Female','K_Mantle','K_MantleLap')

def co(a):return V((a[0],-a[2],a[1]))
def main(out):
    arm=bpy.data.objects['Armature']
    cap=bpy.data.objects['K_Cape']
    source=json.loads((out.parent/'motion.json').read_text())
    dg=bpy.context.evaluated_depsgraph_get()
    rec={}
    for name,s in MOVES.items():
        kind=s['kind']
        if kind not in ('sword','bow'):continue
        rows=source['sample_data'][name]
        hits=[];count=0
        for f,r in enumerate(rows):
            if kind=='bow' and not (7<=f<s['release']+11):continue
            A.stage(arm,cap,name,1+f*.8)
            if kind=='sword':
                line=co(r['blade_dir']).normalized()
                start=co(r['grip'])+.065*line;length=.670
            else:
                last=rows[min(f,s['release']-1)]
                ng=co(last['draw']);goal=co(last['grip'])+V((0,0,.045))
                line=(goal-ng).normalized()
                start=ng+.083*line;length=.664
                if f>=s['release']:start+=line*((f-s['release'])*.255)
            report={}
            for n in NODES:
                b=Q.surface(bpy.data.objects[n],dg)
                pt,no,face,dist=b.tree.ray_cast(start,line,length)

                if pt is not None:
                    head=arm.pose.bones['Head'].head
                    distances={a:round((pt-arm.pose.bones[a].head).length,5) for a in ('hand_l','hand_r','Head')}
                    region='other'
                    if kind=='bow' and n=='Superhero_Female' and min(distances['hand_l'],distances['hand_r'])<.186 and distances['Head']>.155:
                        region='expected_hand_at_nock_or_riser'
                    elif distances['Head']<.172:region='head_vicinity'
                    report[n]={'m_along_centerline':float(dist),'wrist_head_distance_m':distances,'region':region}
            if report:hits.append({'frame':f,'v':report})
            count+=1
        rec[name]={'sample_count':count,'centerline_hits':hits}
        print('KGR_PROP_RAY',name,count,len(hits),flush=True)
    out.write_text(json.dumps(rec,indent=2)+'\n')
if __name__=='__main__':main(Path(sys.argv[sys.argv.index('--')+1]))
