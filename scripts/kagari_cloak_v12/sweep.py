"""Scratch evaluated-BVH fit of local cloak corrective offsets (no asset writes)."""
from itertools import product
from pathlib import Path
import json,sys
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
from audit import surface,CONTACT_PARTS
from turntable import pose

def smooth(lo,hi,z):
    x=np.clip((z-lo)/(hi-lo),0,1)
    return x*x*(3-2*x)

def weights(side,ramp_lo=.23,ramp_hi=.84,fade=.26):
    i=np.arange(1333)
    u=(i%43)/21.-1.
    t=(i//43)/30.
    if side=='positive':
        return smooth(ramp_lo,ramp_hi,u)*(1.-smooth(.104,fade,t))
    return smooth(.39,.72,-u)*np.exp(-((t-.25)/.15)**2)

def samples(c,a,events):
    use=[k for k in CONTACT_PARTS if k not in ('K_Mantle','K_MantleLap','K_Collar')]
    names={g.index:g.name for g in c.vertex_groups}
    rig_names=sorted({names[g.group]for v in c.data.vertices for g in v.groups if g.weight>0})
    wg=np.zeros((len(c.data.vertices),len(rig_names)))
    for v in c.data.vertices:
        for g in v.groups:
            if g.weight>0:wg[v.index,rig_names.index(names[g.group])]=g.weight
    out=[]
    for clip,t in events:
        pose(clip,t);dg=bpy.context.evaluated_depsgraph_get()
        cloak=surface(c,dg)
        mats=np.asarray([(a.matrix_world @ a.pose.bones[n].matrix
                 @ a.data.bones[n].matrix_local.inverted()
                 @ a.matrix_world.inverted() @ c.matrix_world).to_3x3()
                 for n in rig_names])
        transforms=np.einsum('ab,bxy->axy',wg,mats)
        targets={k:surface(bpy.data.objects[k],dg)for k in use}
        hits=sum(len(cloak.tree.overlap(o.tree))for o in targets.values())
        out.append([np.asarray(cloak.coords),cloak.tri,transforms,targets,hits,clip,float(t)])
    return out

def rank(ex,case):
    si=case=='PickUp_Table'
    seen=[]
    def push(param):
        dx,dy,dz,rad=param
        w=weights('negative' if si else 'positive',fade=rad)
        shift=w[:,None]*np.asarray([dx,dy,dz])
        row=[]
        for xyz,tri,X,test,base,clip,f in ex:
            coords=xyz+np.einsum('axy,ay->ax',X,shift)
            tree=BVHTree.FromPolygons(coords.tolist(),tri,all_triangles=True)
            score=sum(len(tree.overlap(v.tree))for v in test.values())
            row.append((clip,f,base,score))
        seen.append((sum(new>0 for _,_,_,new in row),
                     sum(max(0,c-b) for _,_,b,c in row),sum(c for _,_,_,c in row),
                     float(np.linalg.norm(shift,axis=1).max()),param,row))
    if si:
        for dx,dy,dz in product([-.025,0.,.025,.055],[.015,.035,.06,.09],[-.025,0.,.025]):
            push((dx,dy,dz,.35))
    else:
        for dx,dy,dz,r in product([-.075,-.04,0.],[.018,.035,.057,.078,.103],[-.025,0.,.025],[.23,.32]):
            push((dx,dy,dz,r))
    seen.sort()
    print('V12_LOCAL_SWEEP',case,'first',seen[0],flush=True)
    return seen[:8]

def main():
    c=bpy.data.objects['K_Cape'];a=c.parent
    probes={'Death01':(26,27,29,32,46,57,58.6),'Pistol_Reload':(8,9,10,11,12,13,14),
        'PickUp_Table':(5,6,6.5,7,7.5,8,9)}
    sets={}
    for clip,frames in probes.items():sets[clip]=samples(c,a,[(clip,t)for t in frames])
    result={k:rank(data,k)for k,data in sets.items()}
    result['shared_positive']=rank(sets['Death01']+sets['Pistol_Reload'],'Combined')
    Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
