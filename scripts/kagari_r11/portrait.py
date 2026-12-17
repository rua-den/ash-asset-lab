"""R11 aperture, ear-side volume and facial form via live Blender MCP only."""
import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def _r11_form():
    ob=bpy.context.scene.objects
    face, eye, brow, hair=[ob[k] for k in ('Superhero_Female','Eyes','Eyebrows','K_Hair')]
    assert [(len(o.data.vertices),len(o.data.polygons)) for o in (face,eye,brow,hair)]==[(5893,10470),(556,768),(1138,1064),(7076,9466)]
    arm,=[o for o in ob if o.type=='ARMATURE']
    assert len(arm.data.bones)==65 and len(arm.animation_data.nla_tracks)==53
    def s(a,b,d):
        t=np.clip((d-a)/(b-a),0.,1.)
        return t*t*(3-2*t)
    def g(x,w):return np.exp(-(x/w)**2)
    def coords(o):return np.array([tuple(v.co*1000.) for v in o.data.vertices])
    def ftris(o):return [p.vertices[:] for p in o.data.polygons]
    def bvh(o,mt=None):
        return BVHTree.FromPolygons([v.co*1000. for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons if mt is None or p.material_index==mt])
    def save(o,Q):
        o.data.vertices.foreach_set('co',(Q/1000.).astype('f').ravel());o.data.update()
    def ccs(o):
        adj=defaultdict(set);done=set()
        for e in o.data.edges:
            a,b=e.vertices;adj[a].add(b);adj[b].add(a)
        for i in range(len(o.data.vertices)):
            if i in done:continue
            q=[i];done.add(i)
            for k in q:
                for j in sorted(adj[k]-done):q.append(j);done.add(j)
            yield np.array(sorted(q))
    def uv(o):
        a=np.empty((len(o.data.vertices),2))
        for l in o.data.loops:a[l.vertex_index]=o.data.uv_layers.active.data[l.index].uv
        return a
    def apertures(P):
        x,y,z=P.T;r=abs(x)
        front=s(-52,-70.,y)*s(13.,20.,r)*s(56.,46.,r)
        upper=g(z-1660.3,5.5)*g(r-32.8,14.4)*front
        lower=g(z-1649.7,5.7)*g(r-31.6,13.4)*front
        # Open from the middle of the visible almond, not by moving the whole
        # eyeball or pulling the lid ends away from their tear ducts.
        return np.array((.11*np.tanh(x*.17)*(upper+lower),-.23*lower-.19*upper,1.66*upper-1.11*lower)).T
    def deform_face(p):
        x,y,z=p.T;r=abs(x);k=np.tanh(x/5.7)
        cut=s(1542.,1554.,z)
        apex=g(r,9.1)*g(z-1622.,10.5)*s(-91.,-101.,y)
        bridge=g(r,8.4)*g(z-1638.5,13.)*s(-83.,-96.,y)
        buttress=g(r-13.1,9.0)*g(z-1618.8,8.8)*s(-81.,-96.,y)
        sill=g(r-8.,5.7)*g(z-1614.4,6.5)*s(-84.,-96.,y)
        phil=g(r-4.5,3.8)*g(z-1604.0,7.1)*s(-82.,-92.,y)
        cupid=g(r-7.3,12.0)*g(z-1597.,7.3)*s(-71.,-90.,y)
        cheek=g(r-37.,18.9)*g(z-1629.7,18.)*s(-43.,-77.,y)
        ear=s(70.,83.,r)*s(5.,25.,y)*s(1680.,1647.,z)*s(1608.,1634.,z)
        lobule=g(z-1623.4,9.9)*g(r-76.6,9.)*s(8.,27.,y)
        dx=cut*k*(-.53*buttress-.64*sill+.33*bridge+.74*cheek)
        dy=cut*(.88*apex-.81*bridge-.56*sill-.33*phil+.360*cupid-1.32*cheek)
        dz=cut*(.82*apex+.55*buttress+.23*sill+.38*phil+.094*cupid+.79*cheek)
        Q=p+np.column_stack((dx,dy,dz))+apertures(p)
        assert np.array_equal(Q[z<1542.],p[z<1542.])
        return Q
    def wrap(o, fun):
        m=o.data; P=coords(o);Q=fun(P);move=np.linalg.norm(Q-P,axis=1)
        J=np.stack([(fun(P+t)-fun(P-t))/.04 for t in np.eye(3)*.02],axis=2)
        jmin=float(np.linalg.det(J).min());assert jmin>.4
        tri=np.array(ftris(o));A=P[tri];B=Q[tri]
        G=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);H=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);K=np.linalg.norm(G,axis=1)>1.e-9
        assert np.all((G*H).sum(1)[K]>0.),f"{o.name} triangle winding"
        cn=np.array([tuple(n.vector) for n in m.corner_normals]);vi=np.array([l.vertex_index for l in m.loops]);change=(move[vi]>1e-7)
        trans=np.swapaxes(np.linalg.inv(J[vi[change]]),1,2);N=np.einsum('nij,nj->ni',trans,cn[change])
        cn[change]=N/np.linalg.norm(N,axis=1)[:,None]
        save(o,Q);m.normals_split_custom_set(cn.tolist());m.update()
        print(o.name,'positions moved',int(np.sum(move>1e-7)),'max mm',round(float(move.max()),4),'Jac min',round(jmin,4))
        return P,Q
    P,Q=wrap(face,deform_face)
    assert np.array_equal(P[P[:,2]<=1542],Q[P[:,2]<=1542])
    surface=bvh(face)
    P=coords(brow);Q=P.copy();U=uv(brow);groups=list(ccs(brow));lidIdx=set()
    for q in groups:
        if len(q)<7:continue
        x,y,z=P[q].T;r=abs(x);side=np.sign(x)
        if max(z)<1664:
            lidIdx.update(q)
            delta=apertures(P[q])
            # Keep the swept taper at the sides; lift the lid gel around the
            # pupil from the anatomical curve with some lost motion in lashes.
            Q[q]=P[q]+delta*.88
        else:
            medial=g(r-15.7,9.5);arch=g(r-31.9,14.0)
            Q[q,2]=z+.36*medial+.46*arch
            for i in q:
                X,Y,Z=Q[i]
                h=surface.ray_cast(Vector((X,-131.,Z)),Vector((0,1,0)),95.)[0]
                if h is not None:Q[i,1]=h.y-(.48+.41*s(15.,21.,abs(X)))
    lid=BVHTree.FromPolygons([Vector(v) for v in Q],[f for f in ftris(brow) if f[0] in lidIdx])
    dmax=0.;count=0
    for q in groups:
        if len(q)!=6:continue
        ii=q[np.argsort(U[q,1])[:2]];pt=P[ii].mean(0)
        v=U[ii,1].mean()
        if v>.3:
            host=surface; guess=pt.copy()
            guess[2]+=.34*g(abs(pt[0])-15.7,9.5)+.45*g(abs(pt[0])-31.9,14.0)
        else:
            host=lid if pt[2]>1653.9 else surface
            guess=pt+apertures(pt[None,:])[0]*(.88 if host is lid else 1.0)
        h,*_=host.find_nearest(Vector(guess))
        Q[q]=P[q]+np.array(h)-pt
        dmax=max(dmax,float(host.find_nearest(Vector(Q[ii].mean(0)))[3]));count+=1
    assert count==118 and dmax<.00025
    # Check deforming feature triangles before writing any eyelid geometry.
    f=np.array(ftris(brow));A=P[f];B=Q[f]
    x=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);y=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0])
    assert not np.any((np.linalg.norm(x,axis=1)>1e-9)&((x*y).sum(1)<=0))
    save(brow,Q);print('Lash roots at host max mm',dmax)
    # Sweep the broad front-temple card away from the visible skin patch;
    # separate nearby locks so the cheek/hood gap is interrupted by wisps.
    P=coords(hair);D=P.copy();U=uv(hair);F=ftris(hair)
    H=ob['K_Hood'];E=ob['Eyes'];L=ob['K_Collar']
    obs=[bvh(H),bvh(E),bvh(L),bvh(face)]
    def collide(X):
        t=BVHTree.FromPolygons([Vector(q) for q in X],F)
        return [set(i for i,j in t.overlap(z)) for z in obs]
    # direction=(rearward mm, lateral mm, terminal lift mm, width softening)
    shape={414:(13.8,4.55,5.1,.48),2259:(5.1,2.51,2.2,.15),
           4419:(6.3,2.82,1.88,.23),4464:(8.4,4.75,3.72,.33),4509:(6.9,2.80,2.6,.21),
           5184:(5.1,2.3,-1.42,.14),5220:(10.2,5.2,.9,.17),6516:(3.,.48,2.6,.00),
           3519:(7.3,3.3,-1.6,.38),3564:(4.2,2.49,.25,.15),3609:(4.7,1.4,1.16,.23),
           5238:(6.7,3.44,.8,.20),5274:(5.6,2.98,-1.7,.18),5742:(4.2,2.32,-1.60,.16)}
    group={};parts=list(ccs(hair))
    count=0
    for i,r in enumerate(parts):
        for k in r:group[k]=i
        k=int(min(r))
        if k not in shape:continue
        V=U[r]
        ords=sorted(range(len(r)),key=lambda j:(round(1.-V[j,1],3),V[j,0]))
        row=r[np.array(ords)].reshape(-1,{18:2,40:4,45:5}[len(r)])
        t=np.clip(1-U[row,1,None],0.,1.);u=U[row,0,None]-.5
        A=P[row];C=A.mean(1)[:,None,:];W=A-C;side=np.sign(C[-1,0,0])
        tail=s(.27,.96,t);sw=s(.19,.82,t);fade=s(.0,.24,t)
        tw=np.sin(math.pi*t)**2.3
        dy,dx,dz,width=shape[k]
        # Smaller near-face lead, broad at the root, tails curl with the
        # surrounding panels instead of flattening into straight strips.
        slide=np.concatenate([side*(dx*tail+.9*tw-.53*u*tw),
                              dy*(.47*tw+tail)-.94*u*tw,
                              dz*tail-1.21*u*sw],axis=2)
        D[row]=C+W*(1.-width*sw*.86)+slide
        count+=1
    assert count==len(shape)
    prior=collide(P)
    tr=np.array(F);A=P[tr]
    ref=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);strength=np.linalg.norm(ref,axis=1)
    def risk(q):
        X=q[tr];n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])
        lim=.21*strength*np.linalg.norm(n,axis=1)
        return set(np.where((strength>1.e-9)&((ref*n).sum(1)<=lim))[0])
    bound=set();backed=set()
    for frac in (.82,.57,.41,.22,.00,.00):
        a=collide(D)
        delta=set.union(*(x-y for x,y in zip(a,prior)))
        rot=risk(D)
        if not(delta or rot):break
        for k in sorted({group[F[i][0]] for i in delta|rot}):
            r=parts[k];D[r]=P[r]+frac*(D[r]-P[r])
            if any(k==group[F[j][0]] for j in delta):bound.add(int(min(r)))
            if any(k==group[F[j][0]] for j in rot):backed.add(int(min(r)))
    now=collide(D)
    assert all(a<=b for a,b in zip(now,prior)),(list(map(len,prior)),list(map(len,now)))
    assert not risk(D), 'hair indexed face inversion'
    print('Curvature safety reduced only cards',sorted(backed))
    save(hair,D)
    print('Temple swept cards',count,'contact-limited',sorted(bound),'pairs',list(map(len,prior)),list(map(len,now)), 'max mm',np.linalg.norm(D-P,axis=1).max())
    bpy.context.view_layer.update()
_r11_form()
