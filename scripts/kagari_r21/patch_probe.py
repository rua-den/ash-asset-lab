"""Read-only exact R19. Search for a wider, simply charted local mouth boundary.

The authored repair, if any, must be done with Blender MCP. This analysis
does not add triangles, weight or deform a mesh.
"""
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_r7'))
from lock import read, values

R19='8c9cd725af1ac41b6edcef10c45b368713710253c8e9d05358fe93e7a924921e'


def loops(edges):
    adj=defaultdict(list)
    for a,b in edges:
        adj[a].append(b);adj[b].append(a)
    if not adj or not all(len(x)==2 for x in adj.values()):
        return []
    rem=set(adj);out=[]
    while rem:
        a=min(rem)
        route=[a,min(adj[a])]
        while route[-1]!=a:
            prev,cur=route[-2:]
            nxt,=set(adj[cur])-{prev}
            if nxt in route and nxt!=a:
                return []
            route.append(nxt)
        route.pop()
        rem-=set(route)
        out.append(route)
    return out


def segment_cross(p,q,r,s):
    a=q-p;b=s-r;c=r-p
    den=a[0]*b[1]-a[1]*b[0]
    if abs(den)<1.e-10:
        return False
    u=(c[0]*b[1]-c[1]*b[0])/den
    t=(c[0]*a[1]-c[1]*a[0])/den
    return 0.<u<1. and 0.<t<1.


def run(asset):
    D,B,h=read(Path(asset));assert h==R19
    n,=[node for node in D['nodes'] if node['name']=='Superhero_Female']
    prim,=D['meshes'][n['mesh']]['primitives']
    a=prim['attributes']
    pos=np.asarray(values(D,B,a['POSITION']))*1000.
    uv=np.asarray(values(D,B,a['TEXCOORD_0']))*2048.
    fi=np.asarray(values(D,B,prim['indices']),dtype=int).reshape(-1,3)
    assert len(pos)==5893 and len(fi)==10470
    patch=(uv[:,0]>=248.)&(uv[:,0]<=348.)&(uv[:,1]>=1245.)&(uv[:,1]<=1383.)
    cavity=patch[fi].all(axis=1)
    assert cavity.sum()==432
    # Match the same rest XYZ weld threshold used on the known cavity.
    K=np.rint(pos*10000.).astype(np.int64)
    u,v,link=np.unique(K,axis=0,return_index=True,return_inverse=True)
    P=pos[v]
    F=link[fi]
    paired=defaultdict(list)
    def side(t):
        a,b,c=map(int,t)
        return (tuple(sorted((a,b))),tuple(sorted((b,c))),tuple(sorted((c,a))))
    e=[side(t)for t in F]
    for i,row in enumerate(e):
        for edge in row:paired[edge].append(i)
    median=pos[fi].mean(1)
    x,y,z=median.T
    results=[]
    masks=set()
    for width,height,mid,mode in product((23.,26.,29.,32.,35.),(14.5,16.,17.5,19.,20.),(1588.,1590.,1592.),('ellipse','superellipse')):
        if mode=='ellipse':
            near=(np.abs(x/width)**2+np.abs((y-mid)/height)**2)<=1.
        else:
            near=(np.abs(x/width)**4+np.abs((y-mid)/height)**4)<=1.
        choose=(near&(z>54.))|cavity
        ids=np.flatnonzero(choose)
        sig=tuple(ids)
        if sig in masks:
            continue
        masks.add(sig)
        chosen=[ed for i in ids for ed in e[i]]
        by=Counter(chosen)
        outer={k for k,count in by.items()if count==1 and len(paired[k])==2}
        if len(outer)<20 or len(outer)>130:
            continue
        # Boundary must be a genuine manifold shared edge loop. Old
        # cracks entirely inside the replacement patch do not become a wall.
        paths=loops(outer)
        if len(paths)!=1:
            continue
        order=paths[0]
        xy=P[order][:,:2]
        positions=P[order]
        if (np.min(positions[:,1])<1566. or np.max(positions[:,1])>1610. or
            np.max(abs(positions[:,0]))>37.3 or np.min(positions[:,2])<54.):
            continue
        edges=list(zip(xy,np.roll(xy,-1,axis=0)))
        if any(segment_cross(a,b,c,d)for i,(a,b) in enumerate(edges)
               for j,(c,d) in enumerate(edges[i+1:],i+1)
               if j!=i+1 and (i,j)!=(0,len(edges)-1)):
            continue
        if np.linalg.norm(xy-np.roll(xy,-1,axis=0),axis=1).min()<.05:
            continue
        # Don't cut into the headwear or body. Entire replacement area is
        # in the front mouth region and physical exterior remains pinned.
        bounds=P[np.unique(F[ids])]
        if (bounds[:,1].max()>1610. or bounds[:,1].min()<1566. or
            abs(bounds[:,0]).max()>37.3 or bounds[:,2].min()<52.):
            continue
        # Check every selected face belongs to the same connected
        # component in physical welded topology.
        first=int(ids[0]);reach=[first];seen={first}
        for j in reach:
            for key in e[j]:
                for h in paired[key]:
                    if choose[h] and h not in seen:seen.add(h);reach.append(h)
        if len(seen)!=len(ids):
            continue
        results.append({'shape':mode,'width':width,'height':height,'mid':mid,
            'removed_faces':len(ids),'removed_inner_faces':432,'boundary_edges':len(order),
            'original_unshared_internal_edges':len([i for i,n in by.items()if n==1])-len(outer),
            'bounds_welded_gltf_xyz_mm':[bounds.min(0).tolist(),bounds.max(0).tolist()],
            'boundary_source_vertex_ids':v[order].tolist(),
            'boundary_xyz_mm':positions.round(6).tolist(),'patch_source_faces':ids.tolist()})
    results.sort(key=lambda q:(q['removed_faces'],q['boundary_edges']))
    return {'source':R19,'geometry':'Read-only front face projection, glTF Y height and Z forward',
            'found':len(results),'candidate_boundaries':results[:5]}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    r=run(sys.argv[1])
    Path(sys.argv[2]).write_text(json.dumps(r,indent=2)+'\n')
    print('R21 BOUNDARY PROBE',r['found'])
    for q in r['candidate_boundaries']:
        print({k:v for k,v in q.items()if not k in ('boundary_xyz_mm','boundary_source_vertex_ids','patch_source_faces')})
