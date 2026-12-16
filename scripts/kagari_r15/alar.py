"""R15 visible Blender MCP sculpture. Soften angular nasal sill & lower orbit.
Pin topology, all rig data, limbs, eye aperture and facial identity.
"""
import bpy,numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background
def r15_sill():
    O=bpy.context.scene.objects
    face=O['Superhero_Female'];brow=O['Eyebrows']
    m=face.data;b=brow.data
    assert m.materials[0].name=='KGR_R14_HandsAndFace'
    assert [(len(z.data.vertices),len(z.data.polygons)) for z in (face,brow)]==[(5893,10470),(1138,1064)]
    def s(l,h,v):
        u=np.clip((v-l)/(h-l),0.,1.);return u*u*(3.-2.*u)
    def g(x,w):return np.exp(-(x/w)**2)
    def P(o):return np.asarray([tuple(v.co*1000.) for v in o.data.vertices])
    def F(o):return [p.vertices[:] for p in o.data.polygons]
    def T(P,F):
        return BVHTree.FromPolygons([Vector(q) for q in P],F,all_triangles=True)
    def cc(m):
        ad=defaultdict(set);seen=set()
        for e in m.edges:
            i,j=e.vertices;ad[i].add(j);ad[j].add(i)
        for i in range(len(m.vertices)):
            if i in seen:continue
            q=[i];seen.add(i)
            for n in q:
                for j in sorted(ad[n]-seen):seen.add(j);q.append(j)
            yield np.array(sorted(q))
    def diff(p,q,f):
        a=p[np.array(f)];b=q[np.array(f)]
        j=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);k=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
        ok=np.linalg.norm(j,axis=1)>1e-9
        return (j*k).sum(1)[ok]
    def put(o,p,n=None):
        o.data.vertices.foreach_set('co',(p/1000.).astype('f').ravel());o.data.update()
        if n is not None:
            o.data.normals_split_custom_set(n.tolist());o.data.update()
    def bind(p):
        a,d,z=p.T;r=np.abs(a);sg=np.tanh(a/4.5)
        posband=s(-82.,-99.,d)*s(1604.,1612.,z)*s(1634.,1623.,z)
        nose=g(r-8.6,4.7)*g(z-1616.3,5.9)*posband
        pocket=g(r-5.8,3.2)*g(z-1614.9,4.6)*s(-88.,-100.,d)
        outer=g(r-12.25,4.4)*g(z-1618.1,5.9)*s(-80.,-95.,d)
        tip=g(r,8.1)*g(z-1623.8,6.5)*s(-93.,-103.,d)
        wing=g(r-12.9,4.8)*g(z-1623.7,6.5)*s(-76.,-95.,d)
        lower=g(r-29.5,14.0)*g(z-1646.7,4.6)*s(-57.,-76.,d)*s(1653.3,1650.5,z)
        inner=g(r-14.3,6.2)*g(z-1647.7,3.9)*s(-58.,-77.,d)*s(1653.,1649.,z)
        out=g(r-45.5,8.2)*g(z-1651.3,3.1)*s(-53.,-66.,d)*s(1655.,1652.5,z)
        dx=sg*(.76*nose+.40*outer-.24*pocket-.22*wing)
        dy=-.67*outer-.29*nose+.37*tip+.33*pocket-.39*lower-.24*inner+.12*out
        dz=.37*nose+.18*outer-.23*pocket-.38*tip+.14*lower+.10*inner+.12*out
        return s(1598.,1608.,z)[:,None]*np.column_stack((dx,dy,dz))
    pt=P(face);f=F(face);bf=F(brow);p0=P(brow)
    hair=O['K_Hair'];hood=O['K_Hood'];col=O['K_Collar']
    targets=[T(P(o),F(o)) for o in (hair,hood,col)]
    base=T(pt,f);pairs=[set(base.overlap(t)) for t in targets]
    # Soften purely anatomical geometry beneath the nose, not UV-backed
    # silhouette shortcuts. Collapse groups of duplicate split vertices
    # to identical positions before evaluating the neighbour field.
    key=lambda x:tuple(np.rint(10000*x).astype(int))
    groups=defaultdict(list)
    for i,p in enumerate(pt):groups[key(p)].append(i)
    adj=defaultdict(set)
    for e in m.edges:
        i,j=e.vertices;ki,kj=key(pt[i]),key(pt[j])
        if ki!=kj:adj[ki].add(kj);adj[kj].add(ki)
    local=np.zeros_like(pt);weld=[]
    for key0,ids in groups.items():
        q=pt[ids[0]];a,d,z=q;r=abs(a)
        weight=.46*g(r-8.2,4.6)*g(z-1616.4,5.3)*s(-85.,-96.,d)*s(1605.,1610.,z)*s(1625.,1621.,z)
        if weight<=.004 or not adj[key0]:continue
        fr=np.asarray([pt[groups[k][0]] for k in sorted(adj[key0])])
        av=fr.mean(0);delta=(av-q)*weight
        # Keep the actual cavity volume and never move any vertex by an
        # extreme fraction of its nearest edge length.
        local[ids]=np.clip(delta,-.46,.46)
        weld.extend(ids)
    def shape(q,k, add=True):return q+k*(bind(q)+(local if add else 0.))
    for k in (1.,.78,.59,.40,.24):
        out=shape(pt,k);tree=T(out,f);check=[set(tree.overlap(t)) for t in targets]
        if all(a<=b for a,b in zip(check,pairs)) and np.all(diff(pt,out,f)>0):break
    else:raise RuntimeError('R15 conservative sculpt would compromise a contact')
    assert np.array_equal(out[pt[:,2]<1598.],pt[pt[:,2]<1598.])
    jac=np.stack([(shape(pt+d,k)-shape(pt-d,k))/.04 for d in np.eye(3)*.02],axis=2)
    assert np.linalg.det(jac).min()>.52
    old=np.array([tuple(n.vector) for n in m.corner_normals]);ids=np.array([l.vertex_index for l in m.loops])
    Fmove=np.linalg.norm(out-pt,axis=1)
    pick=Fmove[ids]>1e-7
    normals=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(jac[ids[pick]]),1,2),old[pick])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    old[pick]=normals
    # The nostril apex has sharply opposed adjacent normals even where
    # topology is very dense. Blend modestly toward the geometric one-ring
    # average only where the sill was truly sculpted.
    vs=out[np.array(f)];n=np.cross(vs[:,1]-vs[:,0],vs[:,2]-vs[:,0])
    smooth=np.zeros_like(pt)
    for q,d in zip(f,n):
        for j in q:smooth[j]+=d
    for ids_in in groups.values():
        a=smooth[ids_in].sum(0);smooth[ids_in]=a/max(1e-10,np.linalg.norm(a))
    set_w=set(weld)
    select=np.array([j in set_w for j in ids])
    xyz=out[ids[select]]
    a=smooth[ids[select]]
    factor=.31*g(abs(xyz[:,0])-8.1,4.6)*g(xyz[:,2]-1616.0,5.8)*s(-85.,-96.,xyz[:,1])
    b0=old[select];aa=b0+factor[:,None]*(a-b0)
    old[select]=aa/np.maximum(1e-10,np.linalg.norm(aa,axis=1))[:,None]
    # Manicure lower root seating after the small tissue change, but leave
    # upper lash stripe and brows alone so the expression stays neutral.
    pp=p0.copy();uv=np.empty((len(p0),2))
    for l in b.loops:uv[l.vertex_index]=b.uv_layers.active.data[l.index].uv
    roots=0.;count=0;spectrum=[]
    for a in cc(b):
        if len(a)!=6:continue
        slot=a[np.argsort(uv[a,1])[:2]]
        center=p0[slot].mean(0);u=uv[slot,1].mean()
        if u>.3 or center[2]>1654.3:continue
        # Preserve the anatomical triangle actually holding the root.
        # Distances after the sculpt are expected to increase before
        # rebinding; inspect prior geometry, not the transient new gap.
        anchor,normal,index,before_dist=base.find_nearest(Vector(center))
        if before_dist>.095:continue
        tri=f[index]
        mapped=barycentric_transform(anchor,*[Vector(pt[j]) for j in tri],*[Vector(out[j]) for j in tri])
        shift=np.array(mapped-anchor)
        if np.linalg.norm(shift)>.53:raise AssertionError('R15 lower lash reseat is excessive')
        pp[a]=p0[a]+shift
        distance=tree.find_nearest(Vector(pp[slot].mean(0)))[3]
        assert distance<=before_dist+.0031, (before_dist,distance)
        roots=max(roots,distance);count+=1;spectrum.append(float(np.linalg.norm(shift)))
    assert count>=12 and roots<.097
    assert np.all(diff(p0,pp,bf)>0)
    put(face,out,old)
    put(brow,pp)
    bpy.context.view_layer.update()
    print('R15_ALAR_B',k,'face max mm',Fmove.max(),'normal regularized',len(set_w),'move count > .1mm',sum(Fmove>.1),
      'rest contacts',list(map(len,pairs)),list(map(len,check)),'root seats',count,'max shift',max(spectrum),'host error',roots,'det min',np.linalg.det(jac).min())
r15_sill()
