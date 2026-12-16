"""R16 restrained neutral portrait, exact inherited R15c, Blender GUI MCP only."""
import bpy,numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background
def portrait_r16_sculpt():
    O=bpy.context.scene.objects;face=O['Superhero_Female'];brow=O['Eyebrows']
    assert face.data.materials[0].name=='KGR_R15_HandsAndFace'
    assert [(len(o.data.vertices),len(o.data.polygons)) for o in (face,brow)]==[(5893,10470),(1138,1064)]
    def s(a,b,q):
        z=np.clip((q-a)/(b-a),0.,1.);return z*z*(3.-2.*z)
    def g(x,w):return np.exp(-(x/w)**2)
    def pts(o):return np.asarray([tuple(v.co*1000.) for v in o.data.vertices])
    def faces(o):return [p.vertices[:] for p in o.data.polygons]
    def tree(p,f):return BVHTree.FromPolygons([Vector(q) for q in p],f,all_triangles=True)
    def checked(p,q,f):
        A=p[np.array(f)];B=q[np.array(f)]
        c=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])
        d=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0])
        k=np.linalg.norm(c,axis=1)>1e-9
        return np.all((c*d).sum(1)[k]>0.)
    def put(o,P,C=None):
        o.data.vertices.foreach_set('co',(P/1000.).astype('f').ravel());o.data.update()
        if C is not None:o.data.normals_split_custom_set(C.tolist());o.data.update()
    P=pts(face);F=faces(face);before=tree(P,F)
    other=[tree(pts(O[n]),faces(O[n])) for n in ('K_Collar','K_Hair','K_Hood')]
    old=[set(before.overlap(x)) for x in other]
    # Compare pair identity on the same inherited triangle index set
    # (not merely number of pairs in a geometry-dependent ROI).
    S=[a for a in F if any(1580.<P[i,2]<1605. and P[i,1]<-78. and abs(P[i,0])<26. for i in a)]
    V=[frozenset(tuple(np.rint(P[i]*10000).astype(int)) for i in a) for a in S]
    def mouth(PP):
        T=tree(PP,S)
        return set((i,j) for i,j in T.overlap(T) if i<j and not V[i]&V[j])
    intact=mouth(P)
    seal=1.
    def pose(A,k):
        x,y,z=A.T;r=np.abs(x);a=np.tanh(x/5.)
        fore=s(-76.,-94.5,y)*s(1570.,1580.,z)
        visible=g(r-3.3,17.0)*fore
        upper=g(z-1592.6,2.23)*visible
        lower=g(z-1590.35,2.25)*visible
        corner=g(r-17.9,6.8)*g(z-1591.8,4.3)*s(-79.,-92.7,y)
        cushion=g(r-8.0,17.7)*g(z-1586.9,4.9)*fore
        bridge=g(r-3.6,8.7)*g(z-1642.9,12.2)*s(-81.,-94.,y)*s(1661.,1651.,z)
        glabella=g(r,8.9)*g(z-1662.8,11.9)*s(-75.,-92.,y)*s(1678.,1670.,z)
        # Narrow the separation without compressing through either lip.
        # Drop the corners gently rather than adding a smile or sneer.
        dx=a*(-.18*corner*seal+.19*bridge)
        dy=seal*(.23*upper-.57*lower+.28*cushion+.42*corner)+.52*bridge+.34*glabella
        dz=seal*(-1.07*upper+1.09*lower-.61*corner-.37*cushion)+.11*bridge
        return A+k*s(1620.,1631.,z)[:,None]*np.column_stack((dx,dy,dz))
    selected=False
    for k in (1.,.78,.57,.37,.19):
        for seal in (0.,):
            Q=pose(P,k)
            if not checked(P,Q,F):continue
            closed=mouth(Q)
            if not closed<=intact:continue
            T=tree(Q,F);touched=[set(T.overlap(v)) for v in other]
            if not all(a<=b for a,b in zip(touched,old)):continue
            selected=True
            break
        if selected:break
    assert selected, 'R16 no bounded physical seal could be retained'
    print('R16_FIXED_ORAL',len(S),len(intact),len(closed),'new',len(closed-intact),'seal',seal)
    assert np.array_equal(P[P[:,2]<1548.],Q[P[:,2]<1548.])
    J=np.stack([(pose(P+d,k)-pose(P-d,k))/.04 for d in np.eye(3)*.02],axis=2)
    assert np.linalg.det(J).min()>.38
    C=np.array([tuple(n.vector) for n in face.data.corner_normals]);ids=np.array([l.vertex_index for l in face.data.loops])
    delta=np.linalg.norm(Q-P,axis=1);change=delta[ids]>1e-7
    N=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(J[ids[change]]),1,2),C[change])
    C[change]=N/np.linalg.norm(N,axis=1)[:,None]
    # Change only the medially attached eyebrow, never lash geometry.
    m=brow.data;B=pts(brow);G=faces(brow);Z=B.copy();A=defaultdict(set);seen=set();lists=[]
    U=np.empty((len(B),2))
    for l in m.loops:U[l.vertex_index]=m.uv_layers.active.data[l.index].uv
    for e in m.edges:
        a,b=e.vertices;A[a].add(b);A[b].add(a)
    for i in range(len(B)):
        if i in seen:continue
        q=[i];seen.add(i)
        for j in q:
            for n in sorted(A[j]-seen):seen.add(n);q.append(n)
        lists.append(np.asarray(sorted(q)))
    def arc(V,d):
        x,y,z=V.T;r=abs(x);side=np.sign(x)
        q=g(r-16.2,10.8);t=g(r-31.2,12.8)
        return V+d*np.column_stack((side*(-.33*q+.08*t),.0*x,-.78*q+.21*t))
    def hit(x,z,mesh):
        return mesh.ray_cast(Vector((x,-135.,z)), Vector((0,1,0)),100.)[0]
    bvh0=tree(B,G);earlier=set(bvh0.overlap(other[1]))
    moved_fibers=0
    for strength in (1.,.72,.47,.25,0.):
        Z=B.copy();moved_fibers=0
        for q in lists:
            if len(q)>6 and B[q,2].min()>1665.9:
                Z[q]=arc(B[q],k*strength)
                for j in q:
                    x0,y0,z0=B[j];x1,y1,z1=Z[j]
                    a=hit(x0,z0,before);b=hit(x1,z1,T)
                    if a is not None and b is not None:
                        Z[j,1]+=b.y-a.y
            elif len(q)==6:
                roots=q[np.argsort(U[q,1])[:2]]
                rt=B[roots].mean(0)
                if U[roots,1].mean()<=.3 or rt[2]<1665.9:continue
                adjacent=before.find_nearest(Vector(rt))
                if adjacent[3]>.10:continue
                nxt=arc(rt[None,:],k*strength)[0]
                a=hit(rt[0],rt[2],before);b=hit(nxt[0],nxt[2],T)
                if a is not None and b is not None:nxt[1]+=b.y-a.y
                fpoint=T.find_nearest(Vector(nxt))
                if fpoint[3]>.27:continue
                Z[q]=B[q]+np.array(fpoint[0])-rt;moved_fibers+=1
        trial=tree(Z,G)
        if checked(B,Z,G) and set(trial.overlap(other[1]))<=earlier:
            break
    else:raise RuntimeError('R16 eyebrow rests cannot be protected')
    # Confirm the original lid plates and lash fiber sets are untouched.
    assert np.array_equal(Z[B[:,2]<1665.7],B[B[:,2]<1665.7])
    put(face,Q,C);put(brow,Z)
    bpy.context.view_layer.update()
    print('R16_SCULPT_C',k,'brow bend',strength,'face mm',delta.max(),
        'brow mm',np.linalg.norm(Z-B,axis=1).max(),'moved eyebrow fibers',moved_fibers,
        'det',np.linalg.det(J).min(),'rest face contacts',list(map(len,old)),list(map(len,touched)))
portrait_r16_sculpt()
