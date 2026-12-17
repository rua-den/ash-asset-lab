"""Read-only recognition of the exact imported folded mouth topology."""
import bpy,numpy as np,heapq
from collections import defaultdict
from mathutils import Vector
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running

def smooth(a,b,d):
    t=np.clip((d-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def cavity_source(mesh):
    p=np.asarray([tuple(v.co*1000.) for v in mesh.vertices],np.float64)
    loops=np.asarray([l.vertex_index for l in mesh.loops])
    uv=np.asarray([tuple(l.uv) for l in mesh.uv_layers.active.data],np.float64)*2048.
    uv[:,1]=2048.-uv[:,1]
    box=(uv[:,0]>=248.)&(uv[:,0]<=348.)&(uv[:,1]>=1245.)&(uv[:,1]<=1383.)
    near=(p[:,2]>1578.)&(p[:,2]<1602.)&(abs(p[:,0])<28.)&(p[:,1]<-60.)
    cavity=np.full(len(p),True);np.logical_and.at(cavity,loops,box);cavity&=near
    H=np.zeros((len(p),2));N=np.zeros(len(p))
    np.add.at(H,loops,uv);np.add.at(N,loops,1.)
    H/=np.maximum(N,1.)[:,None]
    W=defaultdict(list)
    K=np.rint(p*10000.).astype(np.int32)
    for i,row in enumerate(K):W[tuple(row)].append(i)
    A=defaultdict(dict)
    vid=[tuple(k)for k in K]
    for e in mesh.edges:
        a,b=e.vertices[:]
        if vid[a]==vid[b]:continue
        d=float(np.linalg.norm(p[a]-p[b]))
        A[vid[a]][vid[b]]=d;A[vid[b]][vid[a]]=d
    pure={k for k,idx in W.items()if np.all(cavity[idx])}
    boundary={k for k in pure if any(v not in pure for v in A[k])}
    d={k:0. for k in boundary}
    heap=[(0.,k)for k in boundary]
    heapq.heapify(heap)
    while heap:
        z,k=heapq.heappop(heap)
        if z>d[k]:continue
        for n,u in A[k].items():
            if n not in pure:continue
            q=z+u
            if q<d.get(n,1e7):d[n]=q;heapq.heappush(heap,(q,n))
    P=np.zeros_like(p); U=np.zeros(len(p)); D=np.zeros(len(p)); safe=np.zeros(len(p),bool)
    for k in pure:
        i=W[k]
        U[i]=float(H[i,0].mean())
        D[i]=float(d.get(k,9.))
        safe[i]=True
    alt_faces={pol.index for pol in mesh.polygons if all(box[k]for k in pol.loop_indices)}
    return p,H,W,vid,U,D,safe,alt_faces,box
