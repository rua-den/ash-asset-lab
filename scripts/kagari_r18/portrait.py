"""R18 artist-guided direction B: soft oval alar rim, warm complexion, chestnut gaze.
Requires the shipped R17-B portrait surfaces in a live Blender MCP GUI.
"""
import bpy,numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background

def g(x,a):return np.exp(-(x/a)**2)
def s(a,b,v):
    f=np.clip((v-a)/(b-a),0.,1.)
    return f*f*(3.-2.*f)

def sculpt_r18(m,strength):
    if strength==0:return
    p=np.asarray([tuple(v.co*1000.) for v in m.vertices])
    F=np.asarray([pol.vertices[:] for pol in m.polygons])
    assert p.shape==(5893,3) and F.shape==(10470,3)
    def field(q):
        x,d,z=q.T;r=np.abs(x);sg=np.tanh(x/4.9)
        w=s(1608.2,1614.7,z)*s(1640.0,1631.0,z)*s(-76.,-94.,d)*s(25.,17.5,r)
        wing=g(r-10.8,6.1)*g(z-1620.1,7.3)
        inner=g(r-7.4,4.5)*g(z-1616.9,4.65)
        outer=g(r-15.1,5.7)*g(z-1623.3,5.8)
        tip=g(r-1.9,7.7)*g(z-1624.9,5.9)*s(-91.,-104.,d)
        phil=g(r-8.6,7.2)*g(z-1613.5,5.35)*s(-83.,-98.,d)
        core=g(r,5.)*g(z-1616.,4.1)
        dx=sg*(1.61*wing+.79*inner+.39*outer-.14*tip)
        # Extend the outer tangent, round off the slightly pinched lower
        # apex, and shave the philtrum columns instead of adding a shadow.
        dy=-.77*wing-.52*outer-.66*core+.62*tip+.98*phil
        dz=.13*wing-.36*tip+.21*inner+.11*outer-.31*core
        return np.asarray((dx,dy,dz)).T*w[:,None]
    groups=defaultdict(list)
    idx=lambda q:tuple(np.rint(q*10000).astype(int))
    for i,xyz in enumerate(p):groups[idx(xyz)].append(i)
    adj=defaultdict(set)
    for edge in m.edges:
        a,b=edge.vertices
        i,j=idx(p[a]),idx(p[b])
        if i!=j:adj[i].add(j);adj[j].add(i)
    d=field(p)
    soften=np.zeros(p.shape)
    for k,v in groups.items():
        a,y,z=p[v[0]];r=abs(a)
        f=.29*g(r-8.6,7.5)*g(z-1618.3,4.8)*s(1608.2,1615.,z)*s(1631.,1626.,z)*s(-80.,-97.,y)*s(22.,16.,r)
        if f<.001 or not adj[k]:continue
        got=np.asarray([p[groups[z][0]] for z in sorted(adj[k])])
        smooth=(got.mean(0)-p[v[0]])*f
        soften[v]=np.clip(smooth,-.27,.27)
    X=(d+soften)*strength
    q=p+X
    assert np.array_equal(p[p[:,2]<=1608.2],q[p[:,2]<=1608.2])
    assert np.array_equal(p[np.abs(p[:,0])>=25],q[np.abs(p[:,0])>=25])
    def cross(a):
        t=a[F]
        return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    n0,n1=cross(p),cross(q)
    good=np.linalg.norm(n0,axis=1)>1e-9
    assert np.all(np.einsum('ij,ij->i',n0[good],n1[good])>0)
    box=(p[:,2]>1603.)&(p[:,2]<1642.)&(p[:,1]<-73.)&(np.abs(p[:,0])<28.)
    mask=np.flatnonzero(np.any(box[F],axis=1));I=F[mask]
    keys=[{idx(p[j]) for j in row} for row in I]
    def cut(a):
        tree=BVHTree.FromPolygons([Vector(r) for r in a],I.tolist(),all_triangles=True)
        return {(int(mask[i]),int(mask[j])) for i,j in tree.overlap(tree) if i<j and not keys[i]&keys[j]}
    before,after=cut(p),cut(q)
    assert after<=before,(len(after),len(before),sorted(after-before)[:20])
    N=np.asarray([tuple(n.vector) for n in m.corner_normals])
    ids=np.asarray([l.vertex_index for l in m.loops])
    picked=np.linalg.norm(X[ids],axis=1)>1e-5
    # Shape transforms the basis analytically. An area weighted one-ring
    # average further rounds the local alar seam but never other vertices.
    J=np.eye(3)[None,:,:]+strength*np.stack([(field(p+u)-field(p-u))/.046 for u in np.eye(3)*.023],axis=2)
    assert np.linalg.det(J).min()>.58
    t=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(J[ids[picked]]),1,2),N[picked])
    t/=np.linalg.norm(t,axis=1)[:,None]
    vnorm=np.zeros(p.shape);np.add.at(vnorm,F[:,0],n1);np.add.at(vnorm,F[:,1],n1);np.add.at(vnorm,F[:,2],n1)
    for grp in groups.values():
        ave=vnorm[grp].sum(0);vnorm[grp]=ave/max(1e-12,np.linalg.norm(ave))
    r,y,z=np.abs(p[ids[picked],0]),p[ids[picked],1],p[ids[picked],2]
    w=.39*strength*g(r-10.2,7.7)*g(z-1619.7,6.4)*s(-79.,-95.,y)*s(1608.2,1616.,z)
    t+=(vnorm[ids[picked]]-t)*w[:,None];t/=np.linalg.norm(t,axis=1)[:,None]
    N[picked]=t
    m.vertices.foreach_set('co',(q/1000.).astype('f').ravel());m.update()
    m.normals_split_custom_set(N.tolist());m.update()
    moved=p[np.linalg.norm(X,axis=1)>.001]
    print('R18 SCULPT mm',np.linalg.norm(X,axis=1).max(),len(moved),'bounds',moved.min(0).tolist(),moved.max(0).tolist(),'direct nasal pairs',len(before),len(after))

def r18_direction(strength=1.,tone=1.):
    S=bpy.context.scene
    face=S.objects['Superhero_Female']
    M=face.data.materials[0]
    assert M.name=='KGR_R17_HandsAndFace'
    sculpt_r18(face.data,strength)
    C=next(n for n in M.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='KGR_R17_PortraitWithHandsColor')
    N=next(n for n in M.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='KGR_R17_PortraitRelief')
    R=next(n for n in M.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='KGR_R17_PortraitMatteRM')
    assert C.image.size[:]==N.image.size[:]==(2048,2048) and R.image.size[:]==(512,512)
    def pixels(n):
        w,h=n.image.size
        a=np.empty((h,w,4),np.float32);n.image.pixels.foreach_get(a.ravel())
        return a[::-1].copy()
    def put(n,a,name):
        h,w=a.shape[:2]
        i=bpy.data.images.new(name,width=w,height=h,alpha=True)
        i.colorspace_settings.name=n.image.colorspace_settings.name
        i.pixels.foreach_set(np.clip(a[::-1],0.,1.).astype(np.float32).ravel())
        i.update();i.file_format='PNG';i.pack();n.image=i
        print('R18 IMAGE',i.name,i.packed_file.size)
    A,B=pixels(C),pixels(N)
    Y=slice(316,521);X=slice(164,590)
    y,x=np.mgrid[Y,X];r=np.abs(x-376.3);U=A[Y,X,:3];L=U@np.array([.2126,.7152,.0722]);P=U.copy()
    band=s(164.,202.,x)*s(590.,553.,x)*s(316.,346.,y)*s(520.,508.,y)
    t=np.clip((y-399.)/72.,0.,1.)
    scar_x=274.9-48.8*t-8.67*np.sin(t*np.pi*.95)+.91*np.sin(t*15.5)+.29*np.sin(t*32.)-12.5*s(.39,.96,t)
    scar=g(x-scar_x,7.5)*g(y-434.,27.)
    skin=g(r-85.,61.3)*g(y-437.7,49.8)*(1.-.71*scar)*s(.33,.65,L)
    # Duller skin undertone on the cheek and glabella, not a dark rim or
    # a painted replica of the (differently lit) source image.
    P-=skin[...,None]*np.array([.032,.026,.020])
    d=r-25.1
    area=g(d,13.6)*g(y-469.1,9.7)
    aperture=g(y-(470.0+.0071*(d+1.3)**2),2.50)*g(d,11.65)
    wing=g(r-37.5,13.8)*g(y-470.9,14.2)
    hinge=g(r-16.3,13.4)*g(y-478.3,9.8)
    # Spread the existing warm pigment below the nose. Lift colored
    # notch pigment only on the places which are already darkest.
    ar=area*(1.-.65*aperture)
    P+=ar[...,None]*np.clip(.536-L,0.,.34)[...,None]*np.array([.245,.228,.189])
    P-=aperture[...,None]*np.array([.010,.009,.007])
    P+=wing[...,None]*np.clip(.508-L,0.,.28)[...,None]*np.array([.091,.071,.053])
    P+=hinge[...,None]*np.clip(.538-L,0.,.25)[...,None]*np.array([.078,.093,.076])
    # Model still shades the septum. Remove only the pronounced vertical
    # pigment rails, and blend into the existing philtrum complexion.
    yline=494.2+.078*(r-9.0)
    groove=g(r-4.0,10.2)*g(y-yline,15.6)
    rails=g(r-9.8,9.2)*g(y-yline+1.,18.2)
    delta=np.clip((.509-L)*.17,-.029,.029)
    P+=((.81*groove+.69*rails)*delta)[...,None]*np.array([1.00,.93,.83])
    fold_y=391.0-.0089*(r-98.4)**2
    under=g(y-fold_y-.64,1.38)*g(r-95.3,33.1)
    lash=g(y-fold_y+1.45,.93)*g(r-96.7,28.4)
    skin_lash=s(.28,.61,L)
    striation=.60+.40*(.5+.5*np.sin(1.96*x+.61*y+.31*np.sin(x*.27)))**3
    P-=lash[...,None]*(skin_lash*striation)[...,None]*np.array([.026,.023,.020])
    P+=under[...,None]*np.maximum(0,.485-L)[...,None]*np.array([.063,.050,.048])
    U[:]=U+tone*band[...,None]*(P-U)
    V=B[Y,X,:3];Q=2.*V-1.;C2=Q.copy()
    soft=np.clip(.43*ar+.27*wing+.48*groove+.20*rails+.11*under,0.,.60)*tone*band
    C2[:,:,:2]*=(1.-soft)[...,None]
    C2/=np.maximum(1e-9,np.linalg.norm(C2,axis=2))[:,:,None]
    V[:]=V+np.clip(4.1*soft,0.,1.)[...,None]*(.50+.50*C2-V)
    put(C,A,'KGR_R18_PortraitWithHandsColor')
    put(N,B,'KGR_R18_PortraitRelief')
    M.name='KGR_R18_HandsAndFace'
    M=S.objects['Eyes'].data.materials[0]
    assert M.name=='KGR_R14_Globe'
    iris=next(n for n in M.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name=='KGR_R14_DarkHazelIris')
    U=pixels(iris);P=U[:,:,:3].copy()
    y,x=np.mgrid[:256,:256];dx=x-126.8;dy=y-127.7;rr=np.hypot(dx,dy)
    r0=s(24.8,22.95,rr)*s(7.6,11.3,rr)
    ann=g(rr-16.9,6.1)
    flank=g(rr-20.7,4.2)*s(-19.0,15.2,dy)
    Rg=P[...,0]-P[...,1]
    amber=s(.028,.153,Rg)*ann
    Q=P*(1.-(.164*ann+.068*flank)[...,None])
    Q-=amber[...,None]*np.array([.031,.014,.002])
    Q+=amber[...,None]*np.array([.005,.010,.012])
    Q+=g(rr-21.7,1.55)[...,None]*np.array([.003,.002,.001])
    U[:,:,:3]=P+tone*r0[...,None]*(Q-P)
    put(iris,U,'KGR_R18_ChestnutIris')
    M.name='KGR_R18_Globe'
    bpy.context.view_layer.update()

r18_direction(float(globals().get("R18_SCULPT",1.)),float(globals().get("R18_TONE",1.)))
