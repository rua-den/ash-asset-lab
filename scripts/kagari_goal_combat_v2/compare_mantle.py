"""Matched-rim and interior overlap receipts use immutable F vertex regions."""
from pathlib import Path
from collections import defaultdict
import json,sys,hashlib
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_goal_combat'),str(HERE.parent/'kagari_cloak_v11')]
from choreography import MOVES
import author as A
import audit as Q

BASE='f793c3642d7256aa4ec8d68ad15c787c0685778c3fba3f5c029ed629d6e3882c'

def freeze_reference(blend):
    assert hashlib.sha256(blend.read_bytes()).hexdigest()==BASE
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()))
    m=bpy.data.objects['K_Mantle'].data
    # Use saved basis, not a deformed viewport or narrower candidate threshold.
    ref=[v.co.copy() for v in m.shape_keys.key_blocks['Basis'].data]
    binding={i for f in m.polygons if 'Binding' in m.materials[f.material_index].name for i in f.vertices}
    assert len(binding)==232
    idx=KDTree(len(binding))
    for i,j in enumerate(sorted(binding)):idx.insert(ref[j],i)
    idx.balance()
    return ref,[idx.find(v)[2] for v in ref],binding

def samples(blend,coords,nearest,binding):
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()))
    a=bpy.data.objects['Armature']
    cape=bpy.data.objects['K_Cape']
    mantle=bpy.data.objects['K_Mantle']
    outfit=bpy.data.objects['K_Outfit']
    assert len(mantle.data.vertices)==len(coords)
    dg=bpy.context.evaluated_depsgraph_get()
    rows={}
    for n,s in MOVES.items():
        hits=[]
        for f in range(s['end']+1):
            A.stage(a,cape,n,1.+f*.8)
            h=Q.surface(mantle,dg);sleeve=Q.surface(outfit,dg)
            r=defaultdict(int)
            wedges=h.tree.overlap(sleeve.tree)
            for j,i in wedges:
                tri=h.tri[j]
                x=sum(coords[k].x for k in tri)/3.
                region='center'
                if abs(x)>.124:
                    side='L' if x>0 else 'R'
                    rim=not set(tri).isdisjoint(binding) or max(nearest[k]for k in tri)<.023
                    region=side+'_rim' if rim else side+'_interior'
                r[region]+=1
            hits.append({'frame':f,'pairs':dict(r)})
        rows[n]=hits
    flat=[v for frames in rows.values()for v in frames]
    counts={k:sum(v['pairs'].get(k,0)for v in flat)for k in ('L_rim','L_interior','R_rim','R_interior','center')}
    at=lambda v:sum(n for k,n in v['pairs'].items()if k.endswith('_interior'))
    cases={name:max(rows_,key=at)for name,rows_ in rows.items()}
    return {'sha256':hashlib.sha256(blend.read_bytes()).hexdigest(),'sample_count':len(flat),'counts':counts,
            'shoulder_with_any':sum(any(k!='center' for k in i['pairs'])for i in flat),
            'shoulder_with_interior':sum(at(i)>0 for i in flat),'worst_per_clip':cases,'raw':rows}
if __name__=='__main__':
    q=list(map(Path,sys.argv[sys.argv.index('--')+1:]))
    base,out,*files=q
    ref=freeze_reference(base)
    results={p.parent.name:samples(p,*ref)for p in files}
    out.write_text(json.dumps(results,indent=2)+'\n')
    for k,v in results.items():
        print('KGR_V2_MATCHED_OCCLUSION',k,v['shoulder_with_any'],v['shoulder_with_interior'],v['counts'])
