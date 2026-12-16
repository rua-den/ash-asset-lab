"""R10 portrait sculpt, Blender MCP live and exact R9g only."""
import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def _r10_form():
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
        x,y,z=p.T;r=abs(x);k=np.tanh(x/4.)
        gate=s(1542.,1553.,z)
        panel=gate*s(-59.,-86.,y)
        bridge=g(r,11.6)*g(z-1634.5,15.)*s(-84.,-94.,y)
        apex=g(r,9.1)*g(z-1622.2,9.3)*s(-93.,-102.,y)
        packets=g(r-13.7,7.0)*g(z-1617.4,7.9)*s(-81.,-96.,y)
        tissue=g(r-8.,5.4)*g(z-1612.4,6.9)*s(-84.,-96.,y)
        phil=g(r-4.95,4.5)*g(z-1605.8,8.4)*s(-81.,-92.,y)
        midline=g(r,2.7)*g(z-1602.8,5.8)*s(-79.,-91.,y)
        corner=g(r-17.6,17.2)*g(z-1590.2,13.5)*s(-63.,-88.,y)
        cupid=g(r,18.0)*g(z-1596.6,7.3)*s(-76.,-91.,y)
        low=g(r,22.)*g(z-1581.1,8.1)*s(-75.,-91.,y)
        nosewing=g(r-14.2,7.3)*g(z-1615.3,12.2)*s(-70.,-93.,y)
        cheek=g(r-41.,20.)*g(z-1626.2,22.)*s(-45.,-78.,y)
        jaw=g(r-32.,22.)*g(z-1565.3,18.9)*s(-41.,-71.,y)
        chin=g(r,21.)*g(z-1552.7,12.3)*s(-53.,-78.,y)
        lowerRim=g(z-1649.7,5.72)*g(r-31.,11.1)*s(-57.,-75.,y)
        topRim=g(z-1660.3,4.2)*g(r-34.2,13.9)*s(-54.,-72.,y)
        # Subtle tension of the lower lid and curved edge over the lateral orbit.
        dynd=g(r-47.8,17.8)*g(z-1628.,19.2)*s(-44.,-72.,y)
        dx=gate*k*(-1.18*packets-.61*nosewing+.71*bridge-.41*jaw+.19*cheek+1.18*dynd)
        dy=gate*(.66*apex-.87*bridge-.58*tissue-1.26*phil+.473*midline
                 -1.006*cupid+.96*low-.862*corner-1.44*cheek-.67*chin-.76*lowerRim-.33*topRim)
        dz=gate*(1.28*apex+.70*packets+.68*tissue+.56*phil+.83*cupid+.82*corner
                 +.77*low+.81*cheek-1.16*chin+1.06*lowerRim-.38*topRim)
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
            Q[q,0]=x+.34*inner*side-.22*ext*side
            Q[q,1]=y+.51*inner+1.364*ext+.27*top
            # Relax the inherited projecting outer triangular plate; roll
            # its lower edge toward the actual lid rather than the globe.
            wing=.42*s(38.4,42.2,r)*s(51.3,47.,r)*s(1658.1,1654.,z)*s(.870,.924,w)
            Q[q,2]=z+.37*inner+.56*ext-.34*top+3.18*wing
            Q[q,1]+=.78*wing
            Q[q,0]+=side*.71*wing
        else:
            slope=g(r-15.5,8.3); t=s(9.,16.,r)
            # Decrease sharp medial tips and ease the horizontal glabella bar.
            Q[q,0]=x+side*(.64*s(23.,11.,r)-.19*g(r-47.1,10.))
            Q[q,2]=z+.60*slope-.28*g(r-34,12)+.17*side*slope
            for i in q:
                X,Y,Z=Q[i]
                h=surface.ray_cast(Vector((X,-130,Z)),Vector((0,1,0)),96.)[0]
                if h is not None:Q[i,1]=h.y-(.48+.43*s(16.2,20.,r[np.searchsorted(q,i)]))
    lid=BVHTree.FromPolygons([Vector(z) for z in Q],[t for t in ftris(brow) if t[0] in idx])
    dmax=0.; count=0
    for q in groups:
        if len(q)!=6:continue
        roots=q[np.argsort(U[q,1])[:2]];a=P[roots].mean(0);b=a.copy()
        v=U[roots,1].mean()
        host=surface if v>.3 or a[2]<=1653.9 else lid
        if v>.3: b[2]+=.60*g(abs(b[0])-15.5,8.3)-.28*g(abs(b[0])-34.,12)
        if host is lid:
            b[1]+=.17*g(abs(b[0])-36.7,12.)
            b[2]-=.18*g(abs(b[0])-35.1,14.)
        if host is surface and v<.3: b[2]+=.65*g(abs(b[0])-32.,12.1)
        h,_,_,d=host.find_nearest(Vector(b))
        Q[q]=P[q]+np.array(h)-a
        dmax=max(dmax,float(host.find_nearest(Vector(Q[roots].mean(0)))[3]));count+=1
    assert count==118 and dmax<.0003
    print('118 eyelash/brow roots host distance mm',dmax)
    tri=np.array(ftris(brow));a=P[tri];b=Q[tri]
    aa=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);bb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
    ok=np.linalg.norm(aa,axis=1)>1e-9
    assert np.all((aa*bb).sum(1)[ok]>0.),'brow or eyeliner section reversed'
    save(brow,Q)
    H=coords(hair);D=H.copy();UV=uv(hair)
    F=ftris(hair);shell=ob['K_Hood']
    outer=shell.data.materials.find('KGR_R7_CrownHerringbone')
    assert outer>=0
    barrier=[bvh(shell,outer),bvh(face),bvh(eye)]
    def contacts(point,tri):
        tree=BVHTree.FromPolygons([Vector(q) for q in point],tri)
        return [set(k for k,j in tree.overlap(t)) for t in barrier]
    chosen={1179:(2.8,1.2),1224:(2.8,-.9),1269:(-.79,-1.6),1314:(-.83,2.1),
            1359:(2.2,-.2),1404:(1.63,1.07),1449:(1.10,1.77),1494:(-1.34,1.88),
            1629:(1.15,-.76),1674:(.80,1.4),1719:(-1.55,-.5),1764:(.51,1.82),
            1809:(-3.17,.61),1854:(-2.84,1.11),1899:(-1.12,1.05),1944:(-1.75,-.65),
            5004:(.36,1.25),5022:(-2.9,1.6),5058:(1.6,2.0),5076:(2.3,.2),5112:(1.2,1.9),5148:(-3.1,.8)}
    num=0
    for q in ccs(hair):
        key=int(min(q))
        if key not in chosen:continue
        t=np.clip(1.-UV[q,1],0.,1.)
        w=UV[q,0]-.5
        dx,dz=chosen[key]
        dd=s(.38,1.,t); rise=np.sin(t*math.pi)**2
        D[q,0]+=dx*dd-.51*np.sign(dx)*rise+.47*w*rise
        D[q,1]+=.7*dd-.28*rise
        D[q,2]+=dz*dd+(.17+.35*dx)*w*rise
        num+=1
    assert num==len(chosen) and np.all(abs(H[H[:,2]<1651]-D[H[:,2]<1651])<1e-6)
    prior=contacts(H,F);attempt=contacts(D,F)
    assert all(a<=b for a,b in zip(attempt,prior)),(list(map(len,prior)),list(map(len,attempt)))
    save(hair,D)
    print('Fringe only directed six-way curls',num,'hood/face/globe before vs after',list(map(len,prior)),list(map(len,attempt)))
    bpy.context.view_layer.update()
_r10_form()
"""Kagari portrait R10 independent hand-designed UV and anatomical pass.
Replay only in authenticated live Blender MCP GUI on exact R9g.
No sampled reference pixels, new primitives, rig or animation changes.
"""
import bpy,numpy as np,math
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def _r10_paint():
    O=bpy.context.scene.objects
    def nodes(o):
        material=O[o].data.materials[0]
        surf=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        tex=next(n for n in material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
        return surf,tex
    def fetch(node):
        w,h=node.image.size; a=np.empty(w*h*4,dtype=np.float32)
        node.image.pixels.foreach_get(a);return a.reshape(h,w,4)[::-1].copy()
    def png_rgb_lossless(P):
        # Native normal maps have opaque alpha. Row filtering trims the
        # packed file, with identical RGB texels and unchanged sampler format.
        import struct,zlib
        raw=np.rint(np.clip(P,0.,1.)*255.).astype(np.uint8)
        assert np.all(raw[:,:,3]==255)
        h,w=P.shape[:2]
        px=raw[:,:,:3].reshape(h,w*3).astype(np.int32)
        left=np.zeros_like(px);left[:,3:]=px[:,:-3]
        top=np.zeros_like(px);top[1:]=px[:-1]
        tl=np.zeros_like(px);tl[1:,3:]=px[:-1,:-3]
        pa=abs(top-tl);pb=abs(left-tl);pc=abs(left+top-2*tl)
        mp=np.where((pa<=pb)&(pa<=pc),left,np.where(pb<=pc,top,tl))
        data=[(px-a).astype(np.uint8) for a in (0,left,top,(left+top)//2,mp)]
        score=np.array([np.minimum(r, 256-r.astype(np.int32)).sum(1) for r in data])
        k=score.argmin(0)
        out=b''.join(bytes((int(j),))+data[j][i].tobytes() for i,j in enumerate(k))
        def c(tag,d):return struct.pack('>I',len(d))+tag+d+struct.pack('>I',zlib.crc32(tag+d)&0xffffffff)
        return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(out,9))+c(b'IEND',b'')
    def put(node,p,name):
        h,w=p.shape[:2]; old=node.image
        im=bpy.data.images.new('KGR_R10_'+name,width=w,height=h,alpha=True)
        im.colorspace_settings.name=old.colorspace_settings.name
        im.pixels.foreach_set(np.clip(p[::-1],0.,1.).astype('f').ravel())
        im.update();im.file_format='PNG'
        if name=='PortraitRelief':
            data=png_rgb_lossless(p)
            im.pack(data=data,data_len=len(data))
        else:
            im.pack()
        node.image=im
        print(im.name,im.size[:],int(im.packed_file.size),im.colorspace_settings.name)
    def g(x,w):return np.exp(-(x/w)**2)
    def s(a,b,q):
        t=np.clip((q-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    _,tex=nodes('Superhero_Female')
    img=fetch(tex)
    assert img.shape==(2048,2048,4)
    ys=slice(270,648);xs=slice(80,675)
    A=img[ys,xs,:3].copy();P=A.copy()
    y,x=np.mgrid[ys,xs];rr=abs(x-376.3); sign=np.sign(x-376.3)
    def ga(r,z,w,h):return g(rr-r,w)*g(y-z,h)
    def tint(a,v):P[:]+=a[...,None]*np.array(v)
    # Erase the old tattoo-like line with same-scanline neighborhood skin,
    # retaining existing pores and tone. Rebuild a shorter oblique healed mark.
    oldPts=np.array([[400,271],[405,265],[410,259],[415,254],[420,250],
                     [425,244],[430,243],[435,238],[440,233],[445,232],
                     [450,229],[455,226],[460,226],[465,222],[470,221],
                     [475,221],[480,219],[485,218],[490,218]],float)
    ox=np.interp(y,oldPts[:,0],oldPts[:,1]); oy=s(398,406,y)*s(494,484,y)
    flat=np.clip(np.rint(ox).astype(int)-xs.start,12,A.shape[1]-13)
    axis=np.arange(len(A))[:,None]
    near=.44*A[axis,flat-8]+.56*A[axis,flat+9]
    highf=A-.5*(np.roll(A,1,axis=1)+np.roll(A,-1,axis=1))
    brush=oy*g(x-ox,6.6)
    P+=brush[...,None]*(near+.58*highf-P)
    Affected=P.copy()
    t=np.clip((y-402)/69,0.,1.)
    nx=271.3-44.4*t-6.2*np.sin(t*np.pi*1.093)+.70*np.sin(t*16.1)+.31*np.sin(t*31.7)
    taper=s(0,.12,t)*s(1,.83,t)
    d=x-nx
    width=(.74+1.02*np.sin(t*np.pi)**.74+.16*np.sin(31*t))
    cool=g(d-.17,width)*taper
    tissue=g(d,5.0)*taper
    raised=g(d+1.48,1.21)*taper
    grain=.88+.13*np.sin(x*.98+.792*y)+.076*np.cos(y*2.22+.17*x)
    tint(tissue,[.028,-.014,-.013])
    tint(cool*grain,[-.137,-.171,-.147])
    tint(raised,[.042,.029,.023])
    ghost=g(x-(500.+(y-440)*.50),1.12)*g(y-444,10.5)+.58*g(x-(514.+(y-454)*.42),.78)*g(y-457,7.0)
    tint(ghost,[-.016,-.027,-.026])
    # Eyelid depth instead of boosting eye gloss alone. UV-aligned tear duct,
    # lash waterline, warmer lower bag and tonal separation.
    upper=339.8+.0118*(rr-96.)**2
    lower=392.05-.0099*(rr-106.)**2
    a0=g(rr-98.,61.)
    sep=g(y-upper-2.5,3.7)*a0
    tint(sep,[-.047,-.036,-.027])
    tint(g(y-upper+4.2,1.75)*g(rr-95.,47.),[.039,.030,.024])
    tint(g(y-lower+2.7,1.73)*g(rr-96.,48.),[-.060,-.047,-.038])
    tint(g(y-lower-1.15,1.28)*g(rr-94.,43.),[.035,.029,.022])
    tint(ga(126,385,54,24),[.017,-.007,-.013])
    tint(ga(79,392,11,13),[.012,-.025,-.024])
    tint(ga(116,410,37,13),[.030,.014,.005])
    tint(ga(149,430,53,32),[.030,.015,.008])
    tint(ga(106,451+sign*3.5,61,34),[.013,-.002,-.008])
    tint(ga(157,492,48,36),[-.041,-.015,-.007])
    tint(ga(135,451,111,21)*(.95+.05*sign),[.026,.004,-.007])
    # Nostrils now read as soft occlusion and a cartilaginous rim, not
    # black holes painted on a hard round shape. Slight bridge color flow.
    tint(ga(25.2,468.7,11.2,6.2),[.056,.045,.035])
    tint(ga(25.2,468.0,3.72,2.55),[-.021,-.020,-.017])
    tint(ga(17.9,463.65,8.0,2.8),[.048,.025,.018])
    tint(ga(8.5,452.,13.1,7.2),[.047,.032,.028])
    tint(ga(0,419.,8.1,21.1),[.026,.015,.008])
    tint(ga(31.8,456,8.3,23.5),[.012,-.001,-.009])
    # Philtral ridge plus negative channel; show how it leads into the lip.
    sep=13.5+3.9*s(479.,503.,y)
    ridge=g(rr-sep,3.4)*g(y-495.5,13.1)
    gutter=g(rr,3.9)*g(y-494.7,10.9)
    tint(ridge,[.051,.040,.031]);tint(gutter,[-.038,-.027,-.019])
    lv=511.5-3.05*g(rr-13.8,7.8)+.0072*rr*rr
    bar=g(rr,39.)*g(y-531.,3.1)
    tint(g(y-lv+.77,1.26)*g(rr,30.),[.040,.026,.019])
    tint(g(y-lv-1.25,2.19)*g(rr,30.),[.034,-.007,-.013])
    tint(bar,[.018,.007,-.005])
    tint(ga(16,548.0,25.3,4.5),[.018,.013,.009])
    tint(ga(4,550.2,26.1,11.9),[-.018,-.015,-.011])
    tint(ga(62,535.,12.9,4.9),[.018,.008,.007])
    tint(ga(43,541.5,18.8,2.1),[.009,.003,.001])
    tint(ga(0.,576.5,39.,15.),[.028,.020,.013])
    tint(ga(0.,566.2,34.,6.2),[-.017,-.013,-.008])
    # Stable high/low frequency skin detail and small asymmetrical freckles.
    rng=np.random.default_rng(122804371)
    noise=rng.standard_normal(y.shape)
    noise=(1.76*noise-.28*(np.roll(noise,1,axis=0)+np.roll(noise,-1,axis=0)+np.roll(noise,1,axis=1)+np.roll(noise,-1,axis=1)))
    warm=ga(54,432.,112.,100.)*s(271,308,y)*s(609,570,y)
    tint(noise*warm,[.0034,.0029,.0024])
    mottled=np.sin(.079*x+.77*np.cos(.054*y))*np.cos(.065*y-.44*np.sin(.28*x))
    tint(mottled*warm,[.0095,.0042,.0013])
    freckles=np.zeros(y.shape,np.float64)
    pore=np.zeros(y.shape,np.float64)
    for i in range(377):
        xx=rng.normal(375,75); yy=rng.normal(428,21)
        if not(204<xx<551 and 397<yy<480):continue
        kx=int(xx)-xs.start; ky=int(yy)-ys.start
        S=np.s_[ky-4:ky+5,kx-4:kx+5]
        C=g(x[S]-xx,rng.uniform(.56,1.44))*g(y[S]-yy,rng.uniform(.57,1.59))
        strength=(.24+.76*rng.random())**1.7
        freckles[S]+=strength*C
        pore[S]-=.68*strength*C
    tint(np.clip(freckles,0,1),[-.027,-.024,-.019])
    detail=(.009*np.sin((x+.18*y)*1.89)+.011*np.sin(x*2.35-y*.16)+.007*np.sin(x*1.01+.45*y))*ga(19,548,31,10.1)
    tint(detail,[1.,.80,.67])
    mask=s(80,166,x)*s(675,592,x)*s(270,315,y)*s(648,606,y)
    img[ys,xs,:3]=A+mask[...,None]*(P-A)
    put(tex,img,'SiennaPortrait')
    norm=next(n for n in O['Superhero_Female'].data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='Non-Color')
    normal=fetch(norm);assert normal.shape==img.shape
    # Relief goes in the existing tangent-normal texture, not into lighting.
    bump=(-.78*cool+.91*raised+.42*tissue)+.55*ridge-.41*gutter
    bump+=.46*g(y-lower-1.2,1.9)*g(rr-100.,40.)-.38*g(y-upper,1.87)*g(rr-101.,40.)
    bump+=.47*g(y-lv,1.55)*g(rr,37.)+.13*detail*ga(1,544.,44.,13.)
    bump+=.085*noise*warm+.22*pore
    dy,dx=np.gradient(bump*mask)
    base=normal[ys,xs,:3].copy()
    v=2.*base-1.;v[:,:,0]-=.238*dx;v[:,:,1]+=.238*dy
    v/=np.maximum(1.e-8,np.linalg.norm(v,axis=2))[:,:,None]
    strength=np.clip(2.5*(np.abs(dx)+np.abs(dy)),0.,1.)*mask
    normal[ys,xs,:3]=base+strength[...,None]*(.5+.5*v-base)
    put(norm,normal,'PortraitRelief')
    O['Superhero_Female'].data.materials[0].name='KGR_R10_Portrait'
    m,n=nodes('Eyes'); img=fetch(n);p=img[:,:,:3]
    y,x=np.mgrid[:256,:256];tX=x-126.8;tY=y-127.7
    R=np.hypot(tX,tY);theta=np.arctan2(tY,tX)
    sectors=.39*np.sin(39*theta+.027*R*R)+.30*np.sin(53*theta+.20*R)+.18*np.cos(83*theta+.41*R)+.14*np.sin(113*theta+.3*R)
    grain=.021*np.sin(13*theta+.23*R)*np.sin(theta*7.11+.82*R)
    amber=(.282+.082*g(R-16.9,3.9)+.048*g(R-11.8,2.7)+ .097*sectors + grain)*(.77+.42*s(-8.,20.,tY))
    iris=amber[...,None]*np.array([1.13,.725,.464])
    rim=s(20.75,24.4,R)
    rimCol=np.array([.062,.040,.026])
    iris+=rim[...,None]*(rimCol-iris)
    pupil=s(11.09,9.02,R)
    iris+=(np.array([.032,.023,.020])-iris)*pupil[...,None]
    ring=s(25.42,24.24,R)[...,None]
    white=p*(1.+(.20*g(R-31.5,6.7)*g(tY-1.,20.)-.04*g(tY+14,6.5))[...,None])
    white+=(.035*g(R-28.5,8.5)*g(tX+25.,13.)*g(tY+4.,11.))[...,None]*np.array([.68,-.14,-.15])
    p[:]=iris*ring+white*(1.-ring)
    highlight=.98*g(tX+5.45,2.24)*g(tY+7.2,1.90)+.79*g(tX+1.4,1.41)*g(tY+8.2,1.43)
    p+=(np.array([.972,.927,.83])-p)*np.clip(highlight,0,1)[...,None]
    glint=.36*g(R-18.1,1.42)*g(theta-.82,.20)+.15*g(R-16.55,1.00)*g(theta-1.12,.34)
    p+=(np.array([.85,.56,.34])-p)*glint[...,None]
    m.inputs['Roughness'].default_value=.291
    m.inputs['Specular IOR Level'].default_value=.208
    put(n,img,'AmberStudy')
    O['Eyes'].data.materials[0].name='KGR_R10_Globe'
    _,n=nodes('Eyebrows');img=fetch(n)
    y,x=np.mgrid[:256,:256];t=(x+.38*y+2*np.sin(y*.022+x*.041))
    strands=.020*np.cos(t*1.31)+.011*np.sin(t*1.98+.7)+.011*np.sin(t*.39)
    shade=.92+.31*s(113,18,y)+.085*g(x-34,31)-.10*s(205,256,y)
    img[:,:,:3]=img[:,:,:3]*shade[...,None]+strands[...,None]*np.array([1.07,.94,.79])
    # Keep the original brown filaments, but tint the lower UV rows
    # toward near-black espresso so the tighter wing reads as lash,
    # not a detached wide black cutout.
    neutral=s(193,240,y)
    img[:,:,:3]+=neutral[...,None]*np.array([.016,.009,.005])
    put(n,img,'BrowFilaments')
    O['Eyebrows'].data.materials[0].name='KGR_R10_Brows'
    bpy.context.view_layer.update()
_r10_paint()
