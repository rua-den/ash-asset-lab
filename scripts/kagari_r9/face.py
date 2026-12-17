"""R9 portrait polish. Safe delta for R8 face meshes only, Blender MCP live GUI."""
import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def _r9_face():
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
    def deform_face(p):
        x,y,z=p.T;r=abs(x);side=np.sign(x)
        cut=s(1542.,1554.,z)*s(-60.,-88.,y)
        bridge=g(r,8.7)*g(z-1632.3,11.5)*s(-87,-95,y)
        nose=g(r,9.2)*g(z-1621.,8.8)*s(-94.,-102.,y)
        ala=g(r-13.5,7.8)*g(z-1616.,8.6)*s(-83.,-94.,y)
        phil=g(r-4.4,6.2)*g(z-1606.5,6.9)*s(-84.,-93.,y)
        upper=g(r,15.8)*g(z-1597.,8.5)
        lip=g(r,20.2)*g(z-1583.1,8.7)
        edge=g(r-18.,28)*g(z-1590.3,12.9)*s(-60.,-92.,y)
        chin=g(r,14.2)*g(z-1562.,12.9)*s(-60.,-82.,y)
        cheek=g(r-36,20)*g(z-1621.,21)*s(-42.,-78.,y)
        dx=-.63*np.tanh(x/7.2)*g(r-32.,21.)*g(z-1569.,17.)*s(-46,-71,y)*s(1542,1555,z)
        dx+=cut*(.43*side*nose*s(0,9,r)-.58*ala*side*s(0,7,r))
        dy=cut*(.72*nose-.57*bridge-.25*ala-.62*phil-.72*upper+.52*lip-.65*edge) - .67*cheek -.57*chin*s(1542.,1555.,z)
        dz=cut*(.33*nose+.43*ala+.43*phil+.49*upper+.68*edge)-.33*chin*s(1542.,1555.,z)
        return p+np.column_stack((dx,dy,dz))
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
    def gaze(p):
        # Move axes 0.4 mm toward a coherent distant fixation. Keep hue,
        # highlights and gloss from R8; do not reshape the iris sphere.
        x,y,z=p.T
        return p+np.column_stack((-.37*np.sign(x),np.full(len(p),.13),np.full(len(p),.22)))
    wrap(eye,gaze)
    surface=bvh(face);P=coords(brow);Q=P.copy();U=uv(brow);groups=list(ccs(brow))
    idx=set()
    for q in groups:
        if len(q)<7:continue
        x,y,z=P[q].T;r=abs(x);side=np.sign(x)
        if max(z)<1664:
            idx.update(q)
            # Inset detached tear-duct hook and external triangular wedge.
            # Approximate conormal profile from legacy UV's upper/lower rows.
            w=1.-U[q,1]; inner=g(r-19.7,4.9)*s(.82,.90,w)
            ext=g(r-45.,4.6)*s(.854,.931,w)*s(1658.3,1652.2,z)
            top=s(.885,.820,w)*g(r-35.,15.1)*s(1656.5,1660.8,z)
            Q[q,0]=x+.96*inner*side-.56*ext*side
            Q[q,1]=y+1.13*inner+2.34*ext+.61*top
            Q[q,2]=z+.79*inner+1.23*ext-.53*top
        else:
            slope=g(r-15.5,8.3); t=s(9.,16.,r)
            # Decrease sharp medial tips and ease the horizontal glabella bar.
            Q[q,0]=x+side*(1.16*s(23.,11.,r)-.39*g(r-47.1,10.))
            Q[q,2]=z+.92*slope-.44*g(r-34,12)+.20*side*slope
            for i in q:
                X,Y,Z=Q[i]
                h=surface.ray_cast(Vector((X,-130,Z)),Vector((0,1,0)),96.)[0]
                if h is not None:Q[i,1]=h.y-(.58+.53*s(16.2,20.,r[np.searchsorted(q,i)]))
    lid=BVHTree.FromPolygons([Vector(z) for z in Q],[t for t in ftris(brow) if t[0] in idx])
    dmax=0.; count=0
    for q in groups:
        if len(q)!=6:continue
        roots=q[np.argsort(U[q,1])[:2]];a=P[roots].mean(0);b=a.copy()
        v=U[roots,1].mean()
        host=surface if v>.3 or a[2]<=1653.9 else lid
        if v>.3: b[2]+=.90*g(abs(b[0])-15.5,8.3)-.44*g(abs(b[0])-34.,12)
        if host is lid:
            b[1]+=.28*g(abs(b[0])-36.7,12.)
            b[2]-=.21*g(abs(b[0])-35.1,14.)
        h,_,_,d=host.find_nearest(Vector(b))
        Q[q]=P[q]+np.array(h)-a
        dmax=max(dmax,float(host.find_nearest(Vector(Q[roots].mean(0)))[3]));count+=1
    assert count==118 and dmax<.0003
    print('118 eyelash/brow roots host distance mm',dmax)
    save(brow,Q)
    # Sculpt the existing broad ends rather than adding more overlapping cards.
    # Recurve the visible panels without moving the hidden scalp or adding verts.
    P=coords(hair);Q=P.copy();V=uv(hair);H=list(ccs(hair));F=ftris(hair)
    hood=ob['K_Hood'];guard=hood.data.materials.find('KGR_R7_CrownHerringbone')
    if guard<0:
        guard=next((i for i,m in enumerate(hood.data.materials) if 'Herringbone' in m.name or 'Crown' in m.name),-1)
    assert guard>=0
    tests=[bvh(hood,guard),bvh(eye),bvh(ob['K_Collar'])]
    def overlaps(a):
        bt=BVHTree.FromPolygons([Vector(x) for x in a],F)
        return sets(bt)
    def sets(bt):return [set(i for i,j in bt.overlap(t)) for t in tests]
    before=overlaps(P);which={};changed=0; all_orig=[]
    for gi,G in enumerate(H):
        for k in G:which[k]=gi
        if len(G)!=45 or G.min()==3384:continue # preserve R8g collar clearance at Sprint and Jump_Start
        W=np.column_stack((V[G,0],1.-V[G,1]))
        sl=np.array(sorted(range(len(G)),key=lambda i:(round(W[i,1],3),W[i,0]))).reshape(9,5); row=G[sl]
        t=W[sl,1,None];u=W[sl,0,None]-.5
        R=P[row]; C=R.mean(1)[:,None,:]
        q=C[-1,0];mid=C[4,0];xi=q[0];side=np.sign(mid[0])
        joint=C[0,0];f=s(.5,1.,t);a=s(.36,.90,t);b=np.sin(np.pi*t)**2
        seed=(G.min()*0.071834)%1.0
        v=R-C
        if q[2]>1653 and q[1]<-78.:
            # Front goals mostly preserve R8; only pinch the terminal edge.
            fct=1.-(.48+.25*seed)*s(.8,1.,t)
            C=C+np.array([.24*(seed-.5),.21*(seed-.5),.69*(seed-.5)])[None,None,:]*f
        elif q[2]<1651.2 and abs(mid[0])>49.:
            # The R8 three-quarter ends are as much as 4.2 mm wide. Use the
            # rounded headroom at the cheek and pull tucked ends up slightly.
            wide=np.linalg.norm(R[4,4]-R[4,0])>10
            taper=(.79 if wide else .69)+.11*seed
            fct=1.-taper*s(.66,1.,t)-(.10 if wide else .03)*a*(1.-f)
            drift=((seed-.46)*5.8 + (1.18 if mid[1]>-29 else .48))
            C=C+np.concatenate([side*(drift*f+.59*b), (2.66*seed-.85)*f, (-1.25+4.85*seed)*f],axis=2)
            C=C+np.concatenate([side*.71*a*u*(1-.88*f), -1.56*a*u*(1-.90*f), (-2.8+1.6*seed)*f*u*(1-.91*f)],axis=-1)
        else:continue
        Q[row]=C+fct*v
        changed+=1
        all_orig.append((G.min(),round(float(np.linalg.norm(R[-1,4]-R[-1,0])),3),round(float(np.linalg.norm(Q[row[-1,4]]-Q[row[-1,0]])),3)))
    damp=set()
    for strength in (.61,.26,0.,0.):
        after=overlaps(Q)
        spikes=set().union(*(p-q for p,q in zip(after,before)))
        if not spikes: break
        for gi in {which[F[i][0]] for i in spikes}:
            ids=H[gi];damp.add(gi)
            Q[ids]=P[ids]+strength*(Q[ids]-P[ids])
    after=overlaps(Q); assert all(x<=y for x,y in zip(after,before))
    save(hair,Q)
    assert len(hair.data.vertices)==7076 and len(hair.data.polygons)==9466
    gi=hair.vertex_groups['Head'].index
    assert all(len(v.groups)==1 and v.groups[0].group==gi and v.groups[0].weight==1. for v in hair.data.vertices)
    print('tapered hair',changed,'clamped',len(damp),'rest hair contact tris',list(map(len,before)),list(map(len,after)))
    widths=np.array([r[1:] for r in all_orig]);print('tip width before/after mm percentile',np.percentile(widths,[10,50,90],axis=0).round(2).tolist())
    bpy.context.view_layer.update()
_r9_face()
