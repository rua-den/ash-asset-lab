"""Kagari R19 D4: youthful adult cheeks and natural mouth read, Blender MCP only."""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running

def s(a,b,p):
    v=np.clip((p-a)/(b-a),0.,1.)
    return v*v*(3.-2.*v)
def g(p,w):return np.exp(-(p/w)**2)

def shape_A(p,fac=1.,lip=0.):
    x,d,z=p.T
    r=np.abs(x); sg=np.tanh(x/8.)
    keep=s(21.4,42.6,r)*s(57.7,41.2,r)*s(-73.8,-92.7,d)*s(1535.,1578.,z)*s(1643.,1624.,z)
    # Slow the leading cheek slope farther around the mouth line itself,
    # preserving natural lower-face continuity instead of a local bulge.
    keep*=1.-.21*g(z-1593.8,13.4)*g(r-30.,10.6)
    cheek=g(r-38.1,21.5)*g(z-1617.8,40.7)
    buccal=g(r-36.6,21.4)*g(z-1599.4,35.2)
    lower=g(r-33.8,20.8)*g(z-1579.4,30.1)
    fold=g(r-48.8,20.1)*g(z-1587.,25.)
    dx=sg*(1.16*cheek+.90*buccal+.54*lower+.08*fold)
    dy=-2.30*cheek-1.23*buccal-.46*lower+.16*fold
    dz=.21*cheek+.32*lower-.11*buccal
    cheek_move=np.column_stack((dx,dy,dz))*keep[:,None]
    # Round the short nasal base and reduce the under-tip tangent kick.
    nose_keep=s(1609.4,1614.8,z)*s(1641.,1631.,z)*s(-76.,-97.,d)*s(25.,18.,r)
    crest=g(r-1.9,7.3)*g(z-1623.6,5.7)*s(-90.,-104.,d)
    rim=g(r-10.9,5.4)*g(z-1619.,5.8)
    center=g(r,4.9)*g(z-1615.4,4.2)
    rail=g(r-6.2,4.2)*g(z-1614.,3.7)
    nn=np.column_stack((sg*(-.29*rim+.15*center),-.36*crest+.33*rim+.31*rail-.14*center,
                        .58*center-.26*crest+.14*rim+.13*rail))
    nose_move=nn*nose_keep[:,None]
    # Mouth contact region stays exact in A. The optional lip variant is
    # zero by default and must satisfy matched posed intersection checks.
    # The STL-like dent and projection are on the external vermilion
    # envelope and chin trough, not on the compressed contact shelf.
    # Keep the entire z1583.5–1594.4 oral slab exact through mixed weights.
    peak=s(1594.4,1596.2,z)*s(1607.,1602.1,z)*g(z-1597.3,6.3)*g(r-3.4,17.2)*s(-76.,-94.,d)
    trough=s(1583.5,1581.1,z)*s(1568.,1574.2,z)*g(z-1578.3,6.1)*g(r-7.9,16.)*s(-68.,-85.,d)
    phil=s(1596.,1600.,z)*s(1609.6,1606.5,z)*g(r-7.1,7.9)*s(-82.,-93.,d)
    far=s(23.3,27.,r)*s(37.,31.,r)*g(z-1591.5,8.5)*s(-75.,-89.,d)
    mouth=np.column_stack((sg*.49*far, 1.79*peak-1.62*trough+.43*phil, -.45*peak+.57*far+.12*trough))
    return fac*cheek_move+nose_move+lip*mouth

def sculpt(scn,factor=1.,lip=0.):
    obj=scn.objects['Superhero_Female'];m=obj.data
    assert m.materials[0].name=='KGR_R18_HandsAndFace'
    assert len(m.vertices)==5893 and len(m.polygons)==10470
    def xyz(o):return np.asarray([tuple(o.matrix_world@v.co) for v in o.data.vertices])*1000.
    p=xyz(obj)
    F=np.asarray([k.vertices[:]for k in m.polygons])
    def tree(raw,fs):return BVHTree.FromPolygons([Vector(z)for z in raw],fs,all_triangles=True)
    guard={k:tree(xyz(scn.objects[k]),[f.vertices[:]for f in scn.objects[k].data.polygons]) for k in ('K_Hair','K_Hood','K_Collar','Eyebrows','Eyes')}
    bt=tree(p,F.tolist());before={k:set(bt.overlap(t)) for k,t in guard.items()}
    # Keep head accessories' local clearance where their exact baseline
    # intersects the proposed face. Taper the model field in centimetre
    # space before differentiating it, rather than wiping rows post hoc.
    stops=set()
    def delta(x,a):
        result=shape_A(x,a,lip)
        if not stops:return result
        radius=np.full(len(x),81.)
        for c in sorted(stops):
            d=x-np.asarray(c)*.8
            radius=np.minimum(radius,np.einsum('ij,ij->i',d,d))
        return result*s(1.6,11.4,np.sqrt(radius))[:,None]
    final=None
    a=factor
    for attempt in range(12):
        d=delta(p,a);q=p+d
        ft=tree(q,F.tolist())
        changed={k:set(ft.overlap(t))-before[k] for k,t in guard.items()}
        print('R19 REST DUAL',a,{k:len(v)for k,v in changed.items()},'rest guard sites',len(stops),flush=True)
        if not any(changed.values()):
            final=a
            break
        oldcount=len(stops)
        rowset={j for v in changed.values() for i,k in v for j in F[i] if np.linalg.norm(d[j])>1e-6}
        for j in sorted(rowset):
            c=tuple(np.rint(p[j]/.8).astype(int))
            stops.add(c);stops.add((-c[0],c[1],c[2]))
        if len(stops)==oldcount or attempt in (6,9):
            a*=.84
    if final is None:
        raise RuntimeError('R19 face clearance before any edits; lower bulge or isolate touching area.')
    d=delta(p,final);q=p+d
    target=(p[:,2]>=1583.5)&(p[:,2]<=1594.4)&(p[:,1]<-75.)&(np.abs(p[:,0])<21.0)
    assert np.array_equal(p[target],q[target])
    assert np.array_equal(p[p[:,2]<=1528.],q[p[:,2]<=1528.])
    def area_vectors(v):
        t=v[F];return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    old,new=area_vectors(p),area_vectors(q)
    mask=np.linalg.norm(old,axis=1)>1e-7
    assert np.all(np.einsum('ij,ij->i',old[mask],new[mask])>0)
    loop=np.asarray([l.vertex_index for l in m.loops])
    N=np.asarray([tuple(v.vector)for v in m.corner_normals])
    P=np.linalg.norm(d,axis=1);sel=P[loop]>1e-7
    basis=np.stack([(delta(p+v,final)-delta(p-v,final))/.05 for v in np.eye(3)*.025],axis=2)+np.eye(3)[None,:,:]
    assert np.linalg.det(basis).min()>.55
    NN=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(basis[loop[sel]]),1,2),N[sel])
    NN/=np.linalg.norm(NN,axis=1)[:,None];N[sel]=NN
    LL=np.array([tuple(v.co) for v in m.vertices])
    assert np.max(abs(p-LL*1000.))<.002
    m.vertices.foreach_set('co',(LL+d/1000.).astype(np.float32).ravel());m.update()
    m.normals_split_custom_set(N.tolist());m.update()
    print('R19 GEOMETRY actual cheek factor',final,'max Δ mm',P.max(),'rows >1μm',int((P>.001).sum()),
         'bounds mm',p[P>.001].min(0).tolist(),p[P>.001].max(0).tolist(),'guard exact before', {k:len(v)for k,v in before.items()})

def pigment(scn,amount=1.):
    m=scn.objects['Superhero_Female'].data.materials[0]
    assert m.name=='KGR_R18_HandsAndFace'
    color=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='KGR_R18_PortraitWithHandsColor')
    normal=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='KGR_R18_PortraitRelief')
    orm=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='KGR_R17_PortraitMatteRM')
    def read(n):
        w,h=n.image.size;p=np.empty((h,w,4),np.float32);n.image.pixels.foreach_get(p.ravel());return p[::-1].copy()
    def put(n,p,name):
        h,w=p.shape[:2]
        img=bpy.data.images.new(name,width=w,height=h,alpha=True);img.colorspace_settings.name=n.image.colorspace_settings.name
        img.pixels.foreach_set(np.clip(p[::-1],0.,1.).astype(np.float32).ravel())
        img.update();img.file_format='PNG';img.pack();n.image=img
        print('R19 atlas',img.name,img.packed_file.size)
    A,B=read(color),read(normal)
    assert A.shape==B.shape==(2048,2048,4)
    Y=slice(346,650);X=slice(168,584)
    y,x=np.mgrid[Y,X]
    r=abs(x-376.3);U=A[Y,X,:3];Q=U.copy()
    inside=s(168.,193.,x)*s(584.,552.,x)*s(346.,391.,y)*s(650.,625.,y)
    l=U@np.array([.2126,.7152,.0722])
    t=np.clip((y-399)/72.,0.,1.)
    scar_x=274.9-48.8*t-8.67*np.sin(t*np.pi*.95)+.91*np.sin(t*15.5)+.29*np.sin(t*32.)-12.5*s(.39,.96,t)
    scar=g(x-scar_x,9.2)*g(y-434.,25.)
    cheek_fill=g(r-119.,59.)*g(y-469.,76.)*(1.-.86*scar)
    lower=g(r-95.3,63.)*g(y-540.4,46.)
    gain=(.66*cheek_fill+.82*lower)*np.clip(.51-l,0.,.29)
    Q+=gain[...,None]*np.array([.24,.25,.23])
    warmmid=g(r-68.,62.)*g(y-447.,52.)*(1.-.90*scar)
    Q-=warmmid[...,None]*np.array([.010,.006,.003])
    # Replace broad painted darkness outside the lips with a local skin
    # estimate; keep real contact line and fine inherent lip grain.
    rim=535.35+.00112*r*r-.49*g(r,12.)
    ix=(x-X.start).astype('int')
    ytop=np.maximum(Y.start,np.rint(rim-21.)).astype('int')-Y.start
    ybot=np.minimum(Y.stop-1,np.rint(rim+28.)).astype('int')-Y.start
    kt=np.clip((y-rim+21.)/49.,0.,1.)
    surround=U[ytop,ix]*(1.-kt[...,None])+U[ybot,ix]*kt[...,None]
    corner=g(r-63.,19.3)*g(y-rim-1.4,12.1)
    wing=g(r-50.,26.5)*g(y-548.8,15.5)
    browline=511.3-3.8*g(r-16.,8.4)+.0030*r*r
    dry_edge=g(y-browline+1.,4.7)*g(r-27.,27.)
    upper=g(r-16.,53.)*g(y-525.1,13.)
    lowerlip=g(r-14.,48.)*g(y-551.6,11.7)
    lipline=g(y-rim,1.70)*g(r,45.)
    P=np.clip(.67*corner+.37*wing+.33*dry_edge,0.,.76)*(1.-.83*lipline)
    Q+=(surround-Q)*P[...,None]
    # Keep a restrained chestnut rose lip, while avoiding the overdrawn
    # rounded lower border at 3/4 in the previous atlas.
    Q-=upper[...,None]*np.array([.031,.011,.009])
    Q-=lowerlip[...,None]*np.array([.022,.006,.004])
    fold=g(r-8.7,15.0)*g(y-493.8,20.6)
    central=g(r-2.0,12.9)*g(y-496.,16.5)
    Q+=(np.clip(.51-l,-.060,.075)*(.35*fold+.51*central))[...,None]*np.array([.69,.65,.56])
    wingn=g(r-27.,14.6)*g(y-469.7,11.6)
    tipn=g(r-3.3,19.3)*g(y-447.1,24.5)
    Q+=(wingn*np.clip(.475-l,0.,.29))[...,None]*np.array([.105,.121,.102])
    Q-=(tipn*s(.43,.61,l))[...,None]*np.array([.008,.010,.008])
    U[:]=U+amount*inside[...,None]*(Q-U)
    v=B[Y,X,:3];raw=(2*v-1.);q=raw.copy()
    w=np.clip(.37*corner+.13*wing+.24*central+.16*fold+.21*wingn+.046*lower,0.,.52)*inside*amount
    q[:,:,:2]*=(1.-w)[...,None]
    q/=np.maximum(np.linalg.norm(q,axis=2),1e-7)[:,:,None]
    v[:]=v+np.clip(4.*w,0.,1.)[...,None]*(.5+.5*q-v)
    put(color,A,'KGR_R19_PortraitWithHandsColor')
    put(normal,B,'KGR_R19_PortraitRelief')
    m.name='KGR_R19_HandsAndFace'
    bpy.context.view_layer.update()

scene=bpy.context.scene
sculpt(scene,float(globals().get('R19_CHEEK',1.)),float(globals().get('R19_LIP',1.)))
if not globals().get('R19_GEOM_ONLY',True):
    pigment(scene,float(globals().get('R19_PAINT',1.)))
