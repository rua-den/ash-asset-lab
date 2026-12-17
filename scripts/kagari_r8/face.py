"""Sole R8 face delta on an exact integrated R7 import. Run through live Blender MCP."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running, 'Use MCP in the live Blender viewport'
def _face():
    ob=bpy.context.scene.objects
    f,eye,brow,hair=[ob[s] for s in ('Superhero_Female','Eyes','Eyebrows','K_Hair')]
    assert tuple(len(o.data.vertices) for o in (f,eye,brow,hair)) == (5893,556,1138,6156)
    assert tuple(len(o.data.polygons) for o in (f,eye,brow,hair)) == (10470,768,1064,8224)
    arm,=[o for o in ob if o.type=='ARMATURE']
    assert len(arm.data.bones)==65 and len(arm.animation_data.nla_tracks)==53
    def ss(a,b,val):
        x=np.clip((val-a)/(b-a),0.,1.)
        return x*x*(3-2*x)
    def g(x,w):return np.exp(-np.power(x/w,2.))
    def body(p):
        x,y,z=p.T
        r=abs(x);rx=np.sign(x)
        slab=ss(1542,1558,z)*ss(-53,-83,y)
        # Replace the bulb and triangulated alar rims with a shorter,
        # shallower, coherent surface; keep a narrower bridge between brows.
        bulb=g(r,16.0)*g(z-1621,16.6)*ss(-83,-96,y)
        ala=g(r-10.7,8.7)*g(z-1618.5,8.9)*ss(-84,-98,y)
        gap=g(r-6.9,4.6)*g(z-1614,6.09)*ss(-79,-96,y)
        jaw=g(r-35,20)*g(z-1567,18.)*ss(-34,-72,y)
        high=g(r-36,19)*g(z-1624,21.)*ss(-40,-75,y)
        cupid=g(r,22)*g(z-1590,10.)*ss(-65,-86,y)
        chin=g(r,20)*g(z-1549,13.)*ss(-53,-77,y)*ss(1542,1549,z)
        mouthcorner=g(r-16.,31.)*g(z-1585.8,11.)*ss(-65,-86,y)
        dx=-rx*slab*(.71*ala*ss(0,5,r) + .49*bulb*ss(2.,11.,r) + 1.33*jaw +.52*mouthcorner)+ .58*rx*high
        dy=slab*(1.87*bulb - 1.28*gap -.65*ala +.70*cupid - .82*mouthcorner) - 1.05*high+ .48*chin
        dz=slab*(.70*bulb+.34*ala-1.1*gap+.74*cupid+.66*mouthcorner) - 2.35*chin
        assert np.all((dx[z<=1542]==0.)&(dy[z<=1542]==0.)&(dz[z<=1542]==0.))
        return p+np.stack((dx,dy,dz),axis=1)
    def normalsafe(o,func):
        m=o.data; P=np.array([tuple(v.co*1000) for v in m.vertices]);Q=func(P)
        from numpy.linalg import inv,det,norm
        sel=norm(Q-P,axis=1)>1e-7; L=np.array([x.vertex_index for x in m.loops]);N=np.array([tuple(t.vector) for t in m.corner_normals]);a=sel[L]
        H=np.stack([(func(P+d)-func(P-d))/.04 for d in np.eye(3)*.02],axis=2)
        assert det(H).min()>.32,'changed mesh jacobian'
        T=np.einsum('nij,nj->ni',np.swapaxes(inv(H[L[a]]),1,2),N[a])
        N[a]=T/norm(T,axis=1,keepdims=True)
        f=np.array([t.vertices[:] for t in m.polygons]);pre=P[f];post=Q[f]
        A=np.cross(pre[:,1]-pre[:,0],pre[:,2]-pre[:,0]);B=np.cross(post[:,1]-post[:,0],post[:,2]-post[:,0])
        positive=(norm(A,axis=1)>1.e-10)
        v=(A*B).sum(1);bad=positive&(v<=0)
        if any(bad): assert False,f'reversal {o.name} {np.where(bad)[0].tolist()}'
        m.vertices.foreach_set('co',(Q/1000.).astype('f').ravel());m.normals_split_custom_set(N.tolist());m.update()
        print(o.name,'changed',int(sel.sum()),'max mm',float(norm(Q-P,axis=1).max()),'Jac min',float(det(H).min()))
    normalsafe(f,body)
    # Seat the globe below a calmer upper lid; dimensions and textures retain the original UV.
    def gaze(p):
        x,y,z=p.T
        return p+np.stack((-.14*np.sign(x),-.45*g(z-1657,17),-.425*np.ones(len(x))),axis=1)
    normalsafe(eye,gaze)
    def mesh_tree(o,mat=None):
        return BVHTree.FromPolygons([v.co*1000 for v in o.data.vertices],[t.vertices[:] for t in o.data.polygons if mat is None or t.material_index==mat])
    surf=mesh_tree(f)
    def ccs(me):
        adj=defaultdict(set); S=set()
        for e in me.edges:
            a,b=e.vertices;adj[a].add(b);adj[b].add(a)
        for i,v in enumerate(me.vertices):
            if i in S:continue
            q=[i]; S.add(i)
            for k in q:
                for j in sorted(adj[k]-S):S.add(j);q.append(j)
            yield np.array(sorted(q))
    p=np.array([tuple(v.co*1000) for v in brow.data.vertices]);q=p.copy()
    uv=np.empty((len(p),2))
    for l in brow.data.loops: uv[l.vertex_index]=brow.data.uv_layers.active.data[l.index].uv
    grouped=list(ccs(brow.data))
    host=set()
    for ids in grouped:
        if len(ids)>6 and p[ids,2].max()<1664:
            host.update(ids)
            x,y,z=p[ids].T;r=abs(x);side=np.sign(x)
            inner=g(r-17.7,4.45)*ss(25,22,r)
            t=ss(1654,1659.7,z)
            zx=1652.0+1.04*ss(17.2,22.5,r)+2.39*ss(18.7,24.,r)
            # Compress the turn toward the tear duct, settle the bridge into
            # the upper lid, slim both ends without changing the gaze UV.
            q[ids,0]=x+side*(1.04*inner-.82*g(r-51.,7.)*ss(1656,1659,z))
            q[ids,1]=y+inner*(.86+1.26*ss(1657,1652,z))+.46*g(r-34,12)
            q[ids,2]=z+.42*inner*(zx-z)-0.66*ss(24,34,r)*g(r-34,15)*t
        elif len(ids)>6:
            x,y,z=p[ids].T;r=abs(x);side=np.sign(x)
            # Feathered brows lift slightly near center, easing the in-game frown.
            q[ids,2]=z+.73*g(r-15.8,7.0)-.56*g(r-32.7,10)
            for k in ids:
                xx,yy,zz=q[k];hit=surf.ray_cast(Vector((xx,-120,zz)),Vector((0,1,0)),90.)[0]
                if hit is not None:q[k,1]=hit.y - .39 - .60*g(abs(xx)-17.,4.7)
    upper=BVHTree.FromPolygons([Vector(c) for c in q],[t.vertices[:] for t in brow.data.polygons if t.vertices[0] in host])
    anchors=[]
    for ids in grouped:
        if len(ids)!=6:continue
        ii=ids[np.argsort(uv[ids,1])[:2]];pt=p[ii].mean(0); v=uv[ii,1].mean()
        T=surf if v>.3 or pt[2]<=1653.9 else upper
        if v<=.3 and T is upper:
            pt[2]-=.69*g(abs(pt[0])-34,14)
            pt[1]+=.32*g(abs(pt[0])-34,14)
        found,normal,index,d=T.find_nearest(Vector(pt))
        assert d<4.
        q[ids]=p[ids]+np.array(found)-p[ii].mean(0)
        anchors.append(float(T.find_nearest(Vector(q[ii].mean(0)))[3]))
    print('stroke count',len(anchors),'seat worst mm',max(anchors))
    assert len(anchors)==118 and max(anchors)<.0002
    for v,c in zip(brow.data.vertices,q):v.co=c*.001
    brow.data.update()
    H=ob['K_Hood'];L=ob['K_Collar'];outer=H.data.materials.find('KGR_R7_CrownHerringbone')
    assert outer>=0
    barriers=[mesh_tree(H,outer),mesh_tree(eye)]
    if L: barriers.append(mesh_tree(L))
    o=hair; me=o.data
    group=o.vertex_groups['Head'].index
    assert all(len(v.groups)==1 and v.groups[0].group==group and v.groups[0].weight==1.0 for v in me.vertices)
    P=np.array([tuple(v.co*1000) for v in me.vertices]);Q=P.copy()
    U=np.empty((len(P),2))
    for l in me.loops:
        u,v=me.uv_layers.active.data[l.index].uv
        U[l.vertex_index]=(u,1.-v)
    parent={}
    pol=[t.vertices[:] for t in me.polygons]
    cc=list(ccs(me))
    def collide(p):
        b=BVHTree.FromPolygons([Vector(x) for x in p],pol)
        return [i for t in barriers for i,j in b.overlap(t)]
    original=set(collide(P)); blocked=set()
    for ci,ids in enumerate(cc):
        for k in ids:parent[k]=ci
        if len(ids)!=45:continue
        row=np.array(sorted(ids,key=lambda i:(round(U[i,1],3),U[i,0]))).reshape(9,5)
        t=U[row,1,None];w=U[row,0,None]-.5
        points=P[row];centre=points.mean(1)[:,None,:];mid=centre[4,0];tip=centre[-1,0]
        v=points-centre
        side=np.sign(mid[0]); salt=math.sin(ci*3.7124+1.76)
        bend=np.sin(math.pi*np.clip(t,0,1))**1.4
        b=ss(.13,.94,t);tail=ss(.49,1.,t)
        C=np.zeros_like(points)
        # Plush fringe: half-and-half layering with an S shaped crossbend;
        # tips are staggered and no longer like equally spaced spikes.
        if tip[2]>1654 and tip[1]<-76.:
            lead=(.66+1.11*salt)
            C[:,:,0]+=((lead*b+1.2*side*bend)+1.0*w*bend).reshape(9,5)
            C[:,:,1]+=((-.77*bend+.39*salt*tail)+.22*w).reshape(9,5)
            C[:,:,2]+=((2.8+3.8*salt)*tail + 1.8*w*tail).reshape(9,5)
            if len(ids)==45 and ids.min() in (1449,1494):C[:,:,2]-=2.1*b.reshape(9,5)
            v=v*(1.+.091*bend+.061*b*ss(.93,.71,t))
        elif abs(mid[0])>48 and tip[2]<1651. and mid[1]<21.:
            # Build softly overlapping underlayers at temple, jaw and nape,
            # pulling tips toward the ears while keeping the cheek scar open.
            C[:,:,0]+=(side*((3.54+1.93*salt)*bend+(.91+2.16*salt)*tail+1.8*w*tail)).reshape(9,5)
            C[:,:,1]+=((-2.7*bend+(3.4+4.4*salt)*tail)+3.7*w*b).reshape(9,5)
            C[:,:,2]+=((3.9+7.9*salt)*tail + 3.4*w*bend).reshape(9,5)
            v=v*(1.+.18*bend+.17*b*ss(.97,.79,t))
            # These inherited, exterior locks form the cheek contour: more
            # lateral sweep, a curved trailing tips instead of flat rims.
            if mid[1]<-39. and abs(mid[0])>58. and tip[2]<1628.:
                C[:,:,0]+=side*(2.75*tail+2.2*bend).reshape(9,5)
                C[:,:,2]-=(1.9*salt*tail*np.cos(w*3.3)).reshape(9,5)
        else: continue
        Q[row]=centre+v+C
    for fac in (.6,.26,0.,0.):
        ids={parent[pol[j][0]] for j in collide(Q) if j not in original}
        if not ids:break
        for k in sorted(ids):
            blocked.add(k);ii=cc[k];Q[ii]=P[ii]+fac*(Q[ii]-P[ii])
    assert set(collide(Q))<=original
    for v,k in zip(me.vertices,Q):v.co=k*.001
    me.update()
    print('curved locks adjusted',sum(any(np.linalg.norm(Q[r]-P[r],axis=1)>.01) for r in cc),'limited by contacts',len(blocked),'pre-existing contact',len(original))
    # Add chosen double-arc card guides over hidden side roots and tapered
    # nape wisps. Front profiles have wider mid-span than the R7 fine strands.
    extra=[]
    hairRoot=mesh_tree(hair)
    front=[
      ([(15,-99,1732),(18,-110,1711),(22,-108,1684),(-3,-102,1661)],9.0),
      ([(22,-95,1729),(39,-103,1716),(39,-100,1692),(17,-101,1671)],9.3),
      ([(35,-94,1730),(49,-96,1706),(51,-89,1692),(41,-92,1673)],8.5),
      ([(2,-97,1733),(-6,-109,1707),(-27,-105,1677),(-35,-94,1669)],8.7),
      ([(-17,-96,1728),(-16,-107,1710),(-17,-106,1676),(-29,-96,1666)],7.7),
      ([(-34,-89,1720),(-46,-103,1702),(-38,-99,1678),(-44,-92,1672)],8.9),
      ([(-48,-84,1717),(-55,-89,1700),(-52,-99,1680),(-60,-83,1657)],7.3),
      ([(40,-88,1722),(56,-95,1701),(46,-87,1664),(52,-78,1649)],8.1)
    ]
    under=[
      ([(51,-82,1701),(72,-78,1681),(57,-75,1644),(50,-62,1628)],8.4),
      ([(58,-75,1687),(67,-76,1659),(62,-69,1629),(51,-56,1614)],7.4),
      ([(62,-70,1680),(88,-68,1657),(70,-58,1634),(62,-52,1618)],12.1),
      ([(64,-63,1686),(92,-64,1655),(74,-53,1612),(55,-33,1589)],13.7),
      ([(70,-62,1666),(87,-60,1632),(69,-54,1595),(57,-36,1572)],11.6),
      ([(72,-52,1660),(96,-58,1625),(82,-59,1602),(65,-43,1585)],8.1),
      ([(75,-49,1669),(94,-54,1640),(84,-35,1603),(74,-25,1575)],11.8),
      ([(78,-40,1658),(93,-38,1628),(85,-34,1592),(70,-23,1570)],7.7),
      ([(80,-31,1666),(89,-30,1620),(89,-39,1587),(82,-17,1554)],9.7),
      ([(78,-24,1652),(96,-28,1618),(83,-18,1580),(63,-8,1544)],10.2),
      ([(74,-8,1654),(91,-14,1617),(89,-5,1573),(70,9,1542)],13.8),
      ([(72,6,1648),(93,-8,1601),(83,18,1562),(65,26,1538)],10.2),
      ([(66,12,1658),(86,20,1624),(83,33,1577),(57,43,1538)],11.5),
      ([(60,28,1652),(78,34,1590),(79,49,1562),(46,54,1542)],8.3),
      ([(56,37,1648),(70,52,1610),(60,65,1589),(46,65,1549)],7.8)
    ]
    def guides(ctrl,width,seed,side=False):
        ts=np.linspace(0,1.,10); t=ts[:,None]
        p=np.array(ctrl,float);p[1,1]+=1.44*math.sin(seed*37.)
        root=hairRoot.find_nearest(Vector(p[0]))[0]
        p[0]=np.array(root)+[0,.6,-.95]
        # Tangency at the buried root avoids visible card cross-sections.
        p[1,1]+=3.5 if side else 4.5
        p[2,1]+=2.1 if side else 1.5
        m=p[0]*(1-t)**3+3*p[1]*t*(1-t)**2+3*p[2]*t*t*(1-t)+p[3]*t**3
        d=np.gradient(m,axis=0)
        p0=np.column_stack((np.ones_like(ts),.4*np.sign(m[:,0])*np.sin(2.9*ts+.4)+(.44*np.sign(m[:,0]) if side else 0),.27*np.sin(ts*6.3)))
        v=p0-d*(np.sum(d*p0,axis=1)/np.sum(d*d,axis=1))[:,None]
        v/=np.linalg.norm(v,axis=1)[:,None]
        n=np.cross(d,v);n/=np.linalg.norm(n,axis=1)[:,None]
        W=width*(.042+.95*np.sin(np.pi*ts**.63)**.96)*(1-ts**2.25)+.045
        c=np.linspace(-.5,.5,4)
        r=m[:,None,:]+v[:,None,:]*W[:,None,None]*c[None,:,None] + n[:,None,:]*W[:,None,None]*.098*(.85-(c*c*3.4))[None,:,None]
        if side:
            r[:,:,0]+=np.sign(m[:,0,None])*np.sin(ts[:,None]*3.14)*.3
        f=[q for k in range(9) for j in range(3) for q in ((k*4+j,k*4+j+1,k*4+j+5),(k*4+j,k*4+j+5,k*4+j+4))]
        bt=BVHTree.FromPolygons([Vector(x) for x in r.reshape(-1,3)],f)
        if any(bt.overlap(z) for z in barriers): return
        if len(bt.overlap(surf))>0: return
        extra.append((r,seed))
    for j,(p,w) in enumerate(front):
        if j not in (0,2,4,6): continue
        # Retain airy underlayers, not a second sheet across the brows.
        pp=np.array(p,float); pp[2:,2]+=np.array([2.4,3.8]); pp[3,1]+=2.7
        guides(pp,w*.49,j*.103)
    for j,(p,w) in enumerate(under):
        for side in (-1.,1.):
            pp=np.array(p,float)
            pp[:,0]*=side
            pp[2:]+=np.array([0.,3.4*math.sin(side*.7+1.9*j),4.6*math.cos(side*.93+1.62*j)])
            if j==9 and side<0.:
                # Lift only the rear left taper out of the collar in bow release.
                pp[2,2]+=1.7; pp[3,2]+=4.6
            guides(pp,w*(.46 if j<4 else .67),.1+(j*.158+side*.083)%1.0,True)
    B=bmesh.new();B.from_mesh(me)
    UV=B.loops.layers.uv.active;deform=B.verts.layers.deform.verify()
    for r,seed in extra:
        row=[]
        for j,quad in enumerate(r):
            nxt=[]
            for k,pt in enumerate(quad):
                v=B.verts.new(Vector(pt)*.001);v[deform][group]=1.
                nxt.append((v,(.05+.64*seed+.14*k/3,1-j/9.)))
            if row:
                for k in range(3):
                    for tp in ((row[k],row[k+1],nxt[k+1]),(row[k],nxt[k+1],nxt[k])):
                        f=B.faces.new([x[0] for x in tp]);f.smooth=True
                        for l,(_,uv) in zip(f.loops,tp):l[UV].uv=uv
            row=nxt
    B.normal_update();B.to_mesh(me);B.free();me.update()
    assert all(len(v.groups)==1 and v.groups[0].group==group and v.groups[0].weight==1. for v in me.vertices)
    print('Added plush cards',len(extra),'triangle delta',len(me.polygons)-8224)
    assert len(me.polygons)-8224<1900
    bpy.context.view_layer.update()

def _albedo():
    O=bpy.context.scene.objects
    def node(obj):
        m=O[obj].data.materials[0]; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');t=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
        w,h=t.image.size;p=np.empty(4*w*h,dtype=np.float32);t.image.pixels.foreach_get(p)
        return b,t,p.reshape(h,w,4)[::-1].copy()
    def put(n,p,name):
        h,w=p.shape[:2];im=bpy.data.images.new('Kagari_R8_'+name,width=w,height=h,alpha=True)
        im.colorspace_settings.name='sRGB';im.pixels.foreach_set(np.clip(p[::-1],0.,1.).astype('f').ravel());im.update();im.file_format='PNG';im.pack();n.image=im
    def g(x,w):return np.exp(-(x/w)**2)
    def s(a,b,q):
        t=np.clip((q-a)/(b-a),0.,1.)
        return t*t*(3-2*t)
    m,n,p=node('Eyes')
    y,x=np.mgrid[:256,:256]
    d=np.hypot(x-126.6,y-127.6);dx=x-126.6;dy=y-127.6;a=np.arctan2(dy,dx)
    rgb=p[:,:,:3];A=rgb.copy()
    iris=(.228+.055*g(d-15.6,3.4)-.08*g(d-20.7,1.92)+.031*np.sin(63*a+.2*d)+.051*np.sin(37*a-.2*d)+.032*np.cos(98*a+.41*d))*(.93+.24*g(dy-10.4,7.8))
    rgb[:]=rgb*(1.-s(24.,22.8,d)[...,None])+s(24.,22.8,d)[...,None]*iris[...,None]*np.array([1.13,.694,.423])
    k=s(12.37,10.24,d)[...,None]
    rgb[:]=rgb*(1.-k)+k*np.array([.031,.018,.015])
    # Amber reflections beneath a dark limbal rim. Only a soft catchlight,
    # not a second painted mirror spot competing with the material response.
    gl=.75*g(dx+4.75,2.0)*g(dy+6.9,1.7)+ .31*g(d-18.4,1.46)*g(a-.93,.22)
    rgb[:]+=(np.array([.91,.83,.66])-rgb)*gl[...,None]
    m.inputs['Roughness'].default_value=.265;m.inputs['Specular IOR Level'].default_value=.20
    put(n,p,'DeepAmber')
    m,n,p=node('Eyebrows')
    y,x=np.mgrid[:256,:256]; color=g(y-103,35)[...,None]*np.array([.014,.010,.008]);p[:,:,:3]+=color
    m.inputs['Roughness'].default_value=.94
    put(n,p,'TracedBrows')
    m,n,p=node('Superhero_Female')
    assert p.shape[:2]==(2048,2048)
    y,x=np.mgrid[190:680,:755];r=abs(x-376);a=p[190:680,:755,:3]
    def j(q,t,ss,st):return g(r-q,ss)*g(y-t,st)
    # Take away purple shelf below lash, deepen inner-corner sepia; add
    # a copper reflected glow, not more saturation across the whole face.
    a+=j(86.,377.,61.,38.)[...,None]*np.array([.015,.003,-.006])
    a-=j(111.,398.4,38.,2.4)[...,None]*np.array([.045,.035,.021])
    a+=j(111.,400.1,39.,10.)[...,None]*np.array([.025,.015,.012])
    d=j(24,466.,10,7.4)
    a[:]+=d[...,None]*np.array([.033,.025,.018])
    a[:]-=j(17.6,466.0,5.0,3.1)[...,None]*np.array([.021,.013,.010])
    a[:]+=j(0,447.6,10.7,6.1)[...,None]*np.array([.033,.021,.013])
    a[:]+=j(1,523.1,19.1,5.2)[...,None]*np.array([.039,.020,.016])
    a[:]-=j(2,545.4,14.3,5.3)[...,None]*np.array([.026,.024,.026])
    a[:]+=j(32,563,36,19)[...,None]*np.array([.015,.013,.012])
    # Restrict to the identical face rectangle with exact mask-zero edges.
    sy=s(190,219,y)*s(680,654,y)*s(40,60,x)*s(723,690,x)
    _,_,prior=node('Superhero_Female');P=prior[190:680,:755,:3]
    a[:]=P+sy[...,None]*(a-P)
    put(n,p,'SiennaFace')
    m,n,p=node('K_Hair')
    y,x=np.mgrid[:p.shape[0],:p.shape[1]];u=x/p.shape[1];v=y/p.shape[0]
    V=(u+.013*np.cos(v*1.2+u*3.8)+.006*np.sin(10.3*v+13.18*u))
    raised=.012*g(v-.48-.17*np.cos(u*10.6),.27)*(.38+.62*np.sin(np.pi*u)**2)
    p[:,:,:3]=p[:,:,:3]*np.array([1.015,.988,.933])+raised[...,None]*np.array([1.1,.91,.88])+.003*np.sin(V*2*np.pi*92)[...,None]
    m.inputs['Roughness'].default_value=.53
    put(n,p,'LayeredChestnut')
    bpy.context.view_layer.update()
_face()
_albedo()
