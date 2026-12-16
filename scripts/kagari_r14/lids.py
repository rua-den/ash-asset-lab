"""R14: open the almond silhouette and soften nasal flare in Blender, exact R13f.
No new texture slots or topology. Exporting and rendering happen outside this callback.
"""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def R14_anatomy():
    O=bpy.context.scene.objects
    face,eye,brow=[O[x] for x in ('Superhero_Female','Eyes','Eyebrows')]
    assert [(len(o.data.vertices),len(o.data.polygons)) for o in (face,eye,brow)]==[(5893,10470),(556,768),(1138,1064)]
    assert [o.data.materials[0].name for o in (face,eye,brow)]==['KGR_R12_PortraitC','KGR_R12_Globe','KGR_R13_BrowFiber']
    def s(a,b,q):
        t=np.clip((q-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    def g(t,w):return np.exp(-(t/w)**2)
    def P(o):
        return np.array([tuple(v.co*1000.) for v in o.data.vertices])
    def F(o):
        return [f.vertices[:] for f in o.data.polygons]
    def tree(p,f):
        return BVHTree.FromPolygons([Vector(x) for x in p],f,all_triangles=True)
    def gg(o):
        return tree(P(o),F(o))
    def uv(o):
        a=np.empty((len(o.data.vertices),2));m=o.data
        for l in m.loops:a[l.vertex_index]=m.uv_layers.active.data[l.index].uv
        return a
    def cc(o):
        d=defaultdict(set);seen=set()
        for e in o.data.edges:x,y=e.vertices;d[x].add(y);d[y].add(x)
        for vi in range(len(o.data.vertices)):
            if vi in seen:continue
            q=[vi];seen.add(vi)
            for j in q:
                for n in sorted(d[j]-seen):seen.add(n);q.append(n)
            yield np.array(sorted(q))
    def save(o,q,X=None):
        o.data.vertices.foreach_set('co',(q/1000.).astype('f').ravel())
        o.data.update()
        if X is not None:o.data.normals_split_custom_set(X.tolist());o.data.update()
    def winding(P,Q,f):
        A=P[f];B=Q[f];u=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);v=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0])
        assert np.all((u*v).sum(1)[np.linalg.norm(u,axis=1)>1e-9]>0.)
    hair=gg(O['K_Hair']);hood=gg(O['K_Hood']);collar=gg(O['K_Collar'])
    allF=F(face);f0=P(face)
    prior=tree(f0,allF)
    contacts=[set(prior.overlap(t)) for t in (hair,hood,collar)]
    lowerface_faces=set()
    for tri,tj in contacts[2]:
        lowerface_faces.update(allF[tri])
    lowerfix=np.ones(len(f0));lowerfix[list(lowerface_faces)]=0.
    def lid(P):
        x,y,z=P.T;r=abs(x);side=np.tanh(x/6.)
        f=s(-54.,-74.,y)*s(12.,22.,r)*s(55.5,47.,r)
        upper=g(z-1661.35,5.9)*g(r-30.1,14.3)*f
        lower=g(z-1649.8,5.8)*g(r-31.8,16.0)*f
        outer=g(z-1656.6,4.1)*g(r-48.5,7.2)*s(-57.,-67.,y)
        rise=1.47*upper-.69*lower-.27*outer
        dx=side*(.185*upper+.26*lower-.22*outer)
        dy=.21*upper-.33*lower+.24*outer
        return np.column_stack((dx,dy,rise))
    def nas(P):
        x,y,z=P.T;r=abs(x);side=np.tanh(x/5.6)
        F=s(-55.,-84.,y)*s(1584.,1605.,z)*s(1650.,1641.,z)
        tip=g(r-1.,7.5)*g(z-1623.2,8.7)*s(-88.,-102.,y)
        wings=g(r-12.0,6.3)*g(z-1617.0,7.9)*s(-73.,-93.,y)
        sill=g(r-7.9,4.9)*g(z-1612.7,6.2)*s(-86.,-96.,y)
        bridge=g(r-7.5,6.5)*g(z-1638.8,10.6)*s(-77.,-92.,y)
        root=g(r-5.8,6.1)*g(z-1647.1,8.2)*s(-78.,-89.,y)
        nose0=side*(1.68*wings+.61*sill+.47*bridge+.29*root)
        nose1=.64*tip-.49*wings-.72*sill-.83*bridge-.68*root
        nose2=-.48*tip-.54*wings+.31*sill+.16*bridge
        return F[:,None]*np.column_stack((nose0,nose1,nose2))
    def whole(P,k):
        return P+k*(lid(P)+nas(P)*lowerfix[:,None])
    for factor in (1.,.72,.51,.36,.20):
        f1=whole(f0,factor)
        T=tree(f1,allF)
        now=[set(T.overlap(a)) for a in (hair,hood,collar)]
        if all(a<=b for a,b in zip(now,contacts)):break
    else:raise RuntimeError('portrait would add hair, hood, or collar intersections')
    assert np.array_equal(f0[f0[:,2]<=1548.],f1[f0[:,2]<=1548.])
    winding(f0,f1,np.array(allF))
    J=np.stack([(whole(f0+d,factor)-whole(f0-d,factor))/.04 for d in np.eye(3)*.02],axis=2)
    assert np.linalg.det(J).min()>.38
    ids=np.array([l.vertex_index for l in face.data.loops])
    C=np.array([tuple(n.vector) for n in face.data.corner_normals])
    moved=np.linalg.norm(f1-f0,axis=1)>1e-7;sel=moved[ids]
    n=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(J[ids[sel]]),1,2),C[sel])
    C[sel]=n/np.linalg.norm(n,axis=1)[:,None]
    save(face,f1,C)
    B=P(brow);W=B.copy();Uv=uv(brow);BF=F(brow);components=list(cc(brow))
    lid_ids=set()
    def browoffset(V):
        x,y,z=V.T;r=abs(x)
        rise=(.43*g(r-16.7,10.4)+.185*g(r-31.,12.2)-.16*g(r-52.,9.3))*factor
        xdelta=np.tanh(x/4.)*(.44*g(r-14.,8.2)-.23*g(r-51.9,10.1))*factor
        return np.column_stack((xdelta,0.*x,rise))
    for r in components:
        if len(r)<7:continue
        if B[r,2].max()<1664:
            lid_ids.update(r)
            D=lid(B[r])*factor*.87
            # Take the pronounced black distal point back into the lash
            # line rather than pointing out beyond the visible almond.
            xf=abs(B[r,0])
            gate=g(xf-48.5,7.2)*s(.86,.929,1.-Uv[r,1])
            D[:,0]-=np.sign(B[r,0])*.42*gate*factor
            D[:,1]+=.33*gate*factor
            W[r]=B[r]+D
        else:
            W[r]=B[r]+browoffset(B[r])
            for j in r:
                X,Y,Z=W[j];hit=T.ray_cast(Vector((X,-132.,Z)),Vector((0,1,0)),94.)[0]
                if hit is not None:W[j,1]=hit.y-(.49+.40*s(14.4,20.5,abs(X)))
    lids=tree(W,[f for f in BF if f[0] in lid_ids]);anchors=0.;total=0
    for r in components:
        if len(r)!=6:continue
        roots=r[np.argsort(Uv[r,1])[:2]]
        center=B[roots].mean(0);v=Uv[roots,1].mean()
        if v>.3:
            tgt=T
            guess=center+browoffset(center[None,:])[0]
        else:
            tgt=lids if center[2]>1654.3 else T
            guess=center+lid(center[None,:])[0]*factor*(.87 if tgt is lids else 1.0)
        h,*_=tgt.find_nearest(Vector(guess))
        W[r]=B[r]+np.array(h)-center
        distance=tgt.find_nearest(Vector(W[roots].mean(0)))[3]
        anchors=max(anchors,distance)
        total+=1
    assert total==118 and anchors<.0003
    winding(B,W,np.array(BF))
    save(brow,W)
    bpy.context.view_layer.update()
    print('R14_LIDS_B',factor,'face_mm',np.linalg.norm(f1-f0,axis=1).max(),'brow_mm',np.linalg.norm(W-B,axis=1).max(),'jac_min',np.linalg.det(J).min(),'root_error_mm',anchors,
          'contacts',list(map(len,contacts)),list(map(len,now)))
R14_anatomy()
