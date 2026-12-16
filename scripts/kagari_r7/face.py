"""Kagari R7: anatomical paint and surface pass. Single-run via live Blender MCP
on the exact R6 import, object coordinates in metres. No rig or material slots changed."""
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
assert not bpy.app.background, "Use the Blender MCP GUI work session."
def _r7_core():
    face, brow, eye = [bpy.context.scene.objects[k] for k in ('Superhero_Female','Eyebrows','Eyes')]
    assert (len(face.data.vertices),len(brow.data.vertices),len(eye.data.vertices))==(5892,430,556)
    def s(l,h,x):
        t=np.clip((x-l)/(h-l),0.,1.);return t*t*(3-2*t)
    def g(x,w):return np.exp(-(x/w)**2)
    def lift(r,z):
        # Fit the medial hook to the nasal bridge and draw the outer canthus upward:
        # replace the parallel horizontal upper/lower edges with an almond aperture.
        upper=s(1649.2,1659.6,z)
        medial=g(r-17,7.3)
        lateral=s(34,52,r)
        lid=(.42*g(r-31,11)+.16*g(r-39,10))*upper
        ledge=(1.35+2.28*lateral-.55*g(r-32,10))*(1.-upper)
        return lid+ledge-2.10*medial+1.09*lateral-1.05*g(r-49,5)*upper + .52*g(r-32,9.8)*(1.-upper) - .48*g(r-31,12)*upper
    def skinfield(p):
        x,y,z=p.T;r=abs(x);sde=np.sign(x)
        # Compact the high zygomatic shelf, relax hollow lower cheeks, fill jaw transition.
        f=s(1538,1551,z)*s(1730,1690,z)*s(-18,-54,y)
        jaw=g(z-1567,31)*g(r-36,21)
        chin=g(z-1550,20)*s(-38,-75,y)
        mid=g(z-1596,25)*g(r-35,18)
        cheek=g(z-1623,17)*g(r-41,21)
        mouth=g(z-1588,14.3)*s(-60,-82,y)
        nose=g(z-1616,17.5)*g(r,17.7)*s(-75,-91,y)
        wing=g(z-1614,8.4)*g(r-12.6,6.3)*s(-80,-95,y)
        tip=g(z-1617,10.5)*g(r,8.3)*s(-92,-103,y)
        dx=f*sde*(2.86*jaw+1.78*mid-.5*cheek+1.18*wing+.55*tip*g(r-5,3)
                   -1.3*mouth*g(r-18,10.6)*s(1,12,r))
        dy=f*(-2.8*jaw-2.1*mid-1.4*cheek+.32*chin + 1.56*mouth*g(r,9)
              -1.84*mouth*g(r-17,9) +1.21*tip-1.4*wing + 1.3*g(z-1635,18)*g(r,8))
        dz=f*(2.8*nose+1.17*wing+1.50*g(z-1605,5.8)*g(r,5.8)
              +1.16*mouth*g(r-19,6.2)-.85*mouth*g(r-5,5)*s(1589,1594,z)
              +.89*mouth*g(r,12)*s(1587,1583,z))
        dz+=.97*mouth*g(r,14.8)*np.tanh((1587.5-z)/1.47)
        # Soften the point under the chin; no change to neck weights or collar.
        dz+=3.20*chin*g(r,17)*s(1523,1540,z)
        dx+=sde*chin*s(0,15,r)*g(r-12,12)*2.1
        sock=s(1634,1646,z)*s(1674,1660,z)*s(-42,-66,y)*s(5,18,r)*s(62,50,r)
        dx+=sock*sde*(-1.49*s(38,48,r)+.32*g(r-18,4))
        dz+=sock*lift(r,z)
        dy+=sock*(-.73*g(z-1649,4.3)*g(r-39,12)-.60*g(z-1658,4.7)*g(r-36,19))
        # Shorter nose, calmer corners and a rounded rather than pointed cupid's bow.
        dz+=f*(.83*tip+.71*wing+.68*g(z-1601,8.6)*g(r,11))
        dx-=mouth*sde*.87*g(r-22,12)*s(3,19,r)
        dz+=mouth*(1.52*g(z-1594,4.1)*g(r,12.6)+1.36*g(r-18.8,29.)*g(z-1583,9.3)-.49*g(z-1580,4.2)*g(r,11.2))
        dy+=mouth*(.68*g(z-1591,6.2)*g(r,8.2)-1.07*g(z-1584,8.8)*g(r-14,29.))
        dy-=.46*f*g(z-1575,8.5)*g(r-20,7.)
        return np.column_stack((x+dx,y+dy,z+dz))
    def deform(me,func):
        n=len(me.vertices); p=np.empty(n*3,dtype=np.float32);me.vertices.foreach_get('co',p)
        p=p.astype(np.float64).reshape(-1,3)*1000.
        li=np.array([x.vertex_index for x in me.loops],int)
        norms=np.array([tuple(x.vector) for x in me.corner_normals])
        output=func(p); dist=np.linalg.norm(output-p,axis=1)
        sel=(dist>1e-6)
        # Inverse transpose transports the original custom face normals; leave
        # the actual body and its shading untouched.
        jac=np.stack([(func(p+v)-func(p-v))/.04 for v in np.eye(3)*.02],axis=2)
        mask=sel[li]
        N=norms[mask]
        norm=np.einsum('ji...,...j->...i',np.moveaxis(np.linalg.inv(jac[li[mask]]),0,-1),N)
        norms[mask]=norm/np.maximum(1e-9,np.linalg.norm(norm,axis=1,keepdims=True))
        assert np.linalg.det(jac).min()>.20, "non-invertible deformation"
        me.vertices.foreach_set('co',(output/1000.).astype('f').ravel())
        me.update(); me.normals_split_custom_set(norms.tolist());me.update()
        print(me.name,'changed', int(sel.sum()),'max_mm', round(dist.max(),3),'min_z_mm', round(p[sel,2].min(),3),'Jacobian min',round(float(np.linalg.det(jac).min()),3))
    before=np.array([tuple(v.co) for v in face.data.vertices],dtype=float)
    F=np.array([tuple(f.vertices) for f in face.data.polygons])
    def area_normals(P):
        a=P[F]; return np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    deform(face.data,skinfield)
    after=np.array([tuple(v.co) for v in face.data.vertices],dtype=float)
    assert np.max(abs(before[before[:,2]<1.542]-after[before[:,2]<1.542]))<1e-7
    assert np.all(np.sum(area_normals(before)*area_normals(after),axis=1)>0), "face triangle reversal"
    print("face triangle winding preserved")
    # Keep the globe round. A more forward setting avoids the dark triangular
    # socket gap visible on the original, while bringing the irises just below the lid.
    def eyefield(p):
        x,y,z=p.T
        return np.column_stack((x-np.sign(x)*.34,y-1.50,z-1.21))
    deform(eye.data,eyefield)
    bodyBVH=BVHTree.FromPolygons([v.co*1000 for v in face.data.vertices],[p.vertices[:] for p in face.data.polygons])
    def fit_skin(x,z,defy):
        hit=bodyBVH.ray_cast(Vector((x,-125,z)),Vector((0,1,0)),95.)[0]
        return hit.y if hit is not None else defy
    def browline(x):
        return 1668.5+6.83*g(x-40.8,19.8)-.71*g(x-12.5,9.8)-1.1*s(49,61,x)
    def browheight(x):
        return (1.77+1.13*g(x-23.1,15.8)-1.16*s(40,61,x))*(.47+.53*s(11,18,x))
    def browfield(p):
        x,y,z=p.T;r=abs(x);sign=np.sign(x)
        eyelash=(z<1664.)
        xx=x+sign*(-1.49*s(38,48,r)+.32*g(r-18,4))
        zz=z+lift(r,z)
        yy=y-1.35+.25*s(39,49,r)
        # Taper the medial end to meet the tear duct; R6's thick black
        # hook was projecting clear of the face from a profile camera.
        inner=g(r-17.3,5.0)*eyelash
        center=np.interp(r,[16,17.5,20,22,25,30],[1651.3,1651.85,1655.2,1656.9,1658.8,1660.4])
        zz+=.49*inner*(center-zz)
        yy+=inner*(1.61+.21*(zz-1653.))
        # Open the trailing wing without adding thickness at the inner eye.
        wing=s(43,54,r)*s(1654,1658,zz)*eyelash
        xx+=sign*3.15*wing
        zz+=.72*wing
        yy+=1.7*wing + .94*g(r-45,3.3)*s(1656,1652,zz)*eyelash
        a=np.where(~eyelash)[0]
        for i in a:
            k=r[i]
            w=g(r[a]-k,3.6)
            z0=np.sum(w*z[a])/np.sum(w)
            y0=np.sum(w*y[a])/np.sum(w)
            xx[i]=x[i]-sign[i]*(.8+.55*s(43,61,k))
            v=(z[i]-z0)/2.14
            zz[i]=browline(k)+browheight(k)*v+.19*np.sin(k*.27)*sign[i]
            yy[i]=fit_skin(xx[i],zz[i],y[i])-.48-.59*g(k-18.5,4.5)+.115*(y[i]-y0)
        return np.column_stack((xx,yy,zz))
    ob=brow
    P=np.array([tuple(v.co*1000) for v in ob.data.vertices]); Q=browfield(P)
    for v,pt in zip(ob.data.vertices,Q):v.co=pt*.001
    ob.data.update()
    def stroke_add(obj,arcs):
        me=obj.data
        assert all(len(v.groups)==1 and v.groups[0].group==obj.vertex_groups['Head'].index and v.groups[0].weight==1.0 for v in me.vertices)
        bm=bmesh.new();bm.from_mesh(me)
        uv=bm.loops.layers.uv.active
        deform=bm.verts.layers.deform.verify(); kg=obj.vertex_groups['Head'].index
        for samples in arcs:
            prev=None
            for j,(center,halfw,tex_u,tex_v) in enumerate(samples):
                row=[]
                for side in (-1,1):
                    a=bm.verts.new((Vector(center)+Vector(halfw)*side)*.001)
                    a[deform][kg]=1.;row.append((a,(tex_u+.002*side,tex_v)))
                if prev:
                    for tri in ((prev[0],prev[1],row[1]),(prev[0],row[1],row[0])):
                        pp=bm.faces.new([t[0] for t in tri]);pp.smooth=True
                        for lp,t in zip(pp.loops,tri):lp[uv].uv=t[1]
                prev=row
        bm.normal_update();bm.to_mesh(me);me.update();bm.free()
    # Set lashes in the natural lash line, not in a plane taped across the eye.
    # A narrow connected tail follows the outer upper lid on both sides.
    lidBVH=BVHTree.FromPolygons([v.co*1000 for v in brow.data.vertices],[p.vertices[:] for p in brow.data.polygons if max(brow.data.vertices[i].co.z for i in p.vertices) < 1.664])
    arcs=[]
    contact=[]
    rng=np.random.default_rng(7117)
    for side in (-1,1):
        def edge(r,layer):
            if layer=='top':
                z=np.interp(r,[17.,19.,22.,25.,29.,34.,38.,41.,45.,48.,50.,53.],[1652.,1655.6,1657.6,1659.15,1659.9,1660.7,1660.5,1660.35,1659.6,1658.5,1657.7,1658.])
                y=np.interp(r,[17,20,24,28,31,36,40,43,46,49,52,55],[-69,-73,-76,-77.9,-78.6,-78.6,-77.8,-76.2,-75.3,-72.6,-68.5,-63.])
            else:
                z=np.interp(r,[17,20,24,29,34,38,42,45,47,49],[1649.7,1648.5,1647.6,1647.7,1647.9,1648.2,1648.5,1648.8,1649.7,1652.])
                y=np.interp(r,[17,20,24,29,34,38,42,45,47,49],[-69,-71,-74,-75.45,-76.,-76.,-74.7,-73.8,-71,-68.5])
            return np.array([side*(r-1.49*s(38,48,r)+.32*g(r-18,4)),y-(1.2 if layer=='top' else 1.45), z+lift(r,z)])
        for part,n in (('top',23),('bottom',14)):
            for j in range(n):
                u=(j+rng.uniform(-.21,.21))/(n-1)
                r=(23.8+26.0*u) if part=='top' else (23.5+22.6*u)
                start=edge(r,part)
                if part=='bottom':
                    # Trace the native lower rim, not a flat row under the iris.
                    rx=abs(start[0])
                    start[2]=np.interp(rx,[20,24.4,27.1,29.7,33.1,36.4,38.2,40.,42.,44.1,46.6],[1648.,1647.9,1648.3,1648.5,1648.7,1649.,1649.7,1650.4,1651.3,1652.2,1652.9])-.42+.52*g(r-32,9.8)
                host=lidBVH if part=='top' else bodyBVH
                # Nearest point on the host triangle makes contact even in
                # profile, mirrored corners and the lateral descent of the rim.
                surface,normal,idx,distance=host.find_nearest(Vector(start))
                start=np.array(surface)
                contact.append(distance)
                end=rng.uniform(.69,1.1)*(.64+.39*np.sin(u*2.7))
                if part=='top':
                    vec=np.array([side*(u*4.3-.62),-2.6,2.8+.46*np.sin(u*3.)])*end
                    w=.23+u*.17
                else:
                    vec=np.array([side*(u*1.9-.76),-1.45,-1.47-.73*np.sin(u*2.7)])*end
                    w=.175+.074*u
                hh=[]
                for t in (0.,.47,1.):
                    c=start+t*vec+[0,-.43*np.sin(t*math.pi),-.34*np.sin(t*math.pi)]
                    h=[side*w*(1-t*.96),.0, -w*vec[0]*(1.-t*.96)*side/4]
                    hh.append((c,h,.36+t*.2,.14+.03*t))
                arcs.append(hh)
        # Brow hairs are rooted directly on the skin even over the glabella.
        for j in range(22):
            u=(j+.3)/22
            x=11.0+u*33.5+rng.uniform(-.34,.34)
            z=browline(x)-browheight(x)*rng.uniform(.41,.83)
            h=.17*rng.uniform(.67,1.17)
            hh=[]
            for t in (0.,.45,1.):
                x2=x+(2.27+u*3.9)*t
                z2=z+(5.08-u*3.3)*t + 1.04*np.sin(t*math.pi)
                y2=fit_skin(side*x2,z2,-83.)-.025-(.85+.62*g(x2-17.2,4.6))*np.sin(t*math.pi)
                hh.append(((side*x2,y2,z2),(h*(1.-.96*t),0,-.1*side*(1.-.96*t)),.14+u*.63,.55+t*.21))
            arcs.append(hh)
    print('root seat correction max mm',round(float(max(contact)),3))
    stroke_add(ob,arcs)
    print('lashes and brow fibers',len(arcs),len(ob.data.polygons)-592,'extra triangles')
    bpy.context.view_layer.update()
_r7_core()
"""A compact R7 portrait paint layer. Blender MCP only, immediately after the sculpt."""
import bpy,numpy as np,math
assert not bpy.app.background
def _r7_paint():
    def get(ob):
        m=bpy.context.scene.objects[ob].data.materials[0]
        n=next(q for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image.colorspace_settings.name=='sRGB')
        w,h=n.image.size; pixels=np.empty(4*w*h,np.float32)
        n.image.pixels.foreach_get(pixels)
        return m,n,pixels.reshape(h,w,4)[::-1].copy()
    def write(n,a,name):
        h,w=a.shape[:2]
        img=bpy.data.images.new('Kagari_R7_'+name,width=w,height=h,alpha=True,float_buffer=False)
        img.colorspace_settings.name='sRGB'
        img.pixels.foreach_set(np.clip(a,0,1).astype(np.float32)[::-1].ravel()); img.update()
        img.file_format='PNG'; img.pack();n.image=img
        assert img.packed_file
        print(name, img.size[:],img.packed_file.size)
    def g(x,w):return np.exp(-(x/w)**2)
    def s(l,h,x):
        t=np.clip((x-l)/(h-l),0.,1.);return t*t*(3-2*t)
    def p(m):
        return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    m,n,img=get('Eyes')
    p(m).inputs['Roughness'].default_value=.30
    p(m).inputs['Specular IOR Level'].default_value=.145
    y,x=np.mgrid[:256,:256]
    dx=x-126.6; dy=y-127.6
    d=np.hypot(dx,dy); a=np.arctan2(dy,dx)
    sclera=img[:,:,:3].copy()
    # Restore a warm scleral rim before rebuilding a smaller, directional iris.
    albedo=sclera[127,166].copy()
    white=(1.095+.066*dy/48-.06*g(dy+18,14))[...,None]*albedo*np.array([1.02,.965,.95])
    layer=np.clip((40-d)/9,0.,1.)[...,None]
    sclera=sclera*np.array([.85,.78,.74])*(1.-layer)+layer*white
    fibers=.039*np.sin(61*a+.1*d)+.045*np.sin(37*a-.12*d)+.026*np.sin(83*a+.24*d)+.037*np.cos(21*a)
    light=.95+.18*(dy/20)+.10*np.cos(a+.3)
    iris=(.276+.04*g(d-14.4,3.)-.12*g(d-20.3,1.7)-.071*g(d-11,2.)+fibers)*light
    rgb=iris[...,None]*np.array([1.03,.648,.476])
    rgb+=(np.array([.05,.027,.021])-rgb)*s(11.66,9.74,d)[...,None]
    rgb+=(np.array([.071,.037,.031])-rgb)*s(20.1,22.9,d)[...,None]
    irisLayer=s(23.55,22.55,d)[...,None]
    rgb=sclera*(1.-irisLayer)+rgb*irisLayer
    rgb+=(np.array([1.,.93,.79])-rgb)*(.99*g(dx+3.4,2.0)*g(dy+5.8,1.90)+.78*g(dx-.7,1.56)*g(dy+6.4,1.5)+.35*g(d-17.,1.1)*g(a-.60,.15))[...,None]
    img[:,:,:3]=rgb
    print('iris reference',albedo)
    write(n,img,'UmberIris')
    m,n,img=get('Superhero_Female')
    assert img.shape[:2]==(2048,2048)
    y,x=np.mgrid[190:680,:755]
    original=img[190:680,:755,:3].copy()
    mask=s(40,147,x)*s(710,598,x)*s(190,233,y)*s(680,580,y)
    r=abs(x-376)
    def a(xx,yy,sx,sy):return g(r-xx,sx)*g(y-yy,sy)
    # Lead the mark along the cheekbone, following the same healed scar.
    d=s(387,489,y)*g(x-233,35)
    xx=np.clip(x+7.1*d,0,753.95)
    x0=np.floor(xx).astype(int); y0=y-190
    c0=original[y0,x0]; c1=original[y0,x0+1]
    patch=c0+(c1-c0)*(xx-x0)[...,None]
    # Subtle warm undertone and modeling across cheek planes.
    patch*=np.array([1.024,.989,.947])
    patch+=a(127,430,48,39)[...,None]*np.array([.037,-.006,-.003])
    patch+=a(115,408,62,22)[...,None]*np.array([.040,.031,.025])
    patch-=a(169,478,61,73)[...,None]*np.array([.047,.039,.042])
    rim=391.0-.008*(r-102)**2
    # A warm waterline instead of the pale straight shelf.
    shade=.27*g(y-rim,2.2)*g(r-102,41)+.09*g(y-rim-4,6)*g(r-102,47)
    shade+=.24*g(y-rim+2.8,1.05)*g(r-107,28)+.12*g(y-rim-5.4,1.5)*g(r-113,29)
    patch+=(.52*g(y-rim-1.8,1.4)*g(r-100,24))[...,None]*np.array([.131,.101,.079])
    shade+=.17*a(124,351,45,22)+.16*a(77,362,14,19)+.11*a(58,367,18,31)
    crease=327.5+.006*(r-96)**2
    shade+=.22*g(y-crease,2.4)*g(r-92,38)
    shade+=.07*a(85,318,51,13)+.075*a(120,375,58,43)
    patch*=1.-shade[...,None]*np.array([.68,.93,.96])
    patch+=a(100,336,34,4.5)[...,None]*np.array([.041,.028,.021])
    patch+=a(2,442,14.5,9.5)[...,None]*np.array([.065,.057,.044])
    patch+=a(0,416,7.,37)[...,None]*np.array([.032,.025,.018])
    patch-=a(31,447,7.8,31)[...,None]*np.array([.023,.032,.035])
    patch*=1.-(.32*a(24.6,467.2,9.7,4.6)+.13*a(23.3,468.4,15.8,6.3)+.095*a(0,478.8,40.,10.))[...,None]
    patch+=a(0,466,8.,14.)[...,None]*np.array([.044,.021,.018])
    patch+=a(0,491,11.6,15)[...,None]*np.array([.031,.021,.019])
    # Rounded vermilion, broken fine ridges and a neutral, closed mouth.
    patch+=a(0,551,37,9)[...,None]*np.array([.054,.041,.035])
    patch+=a(0,518,39,11)[...,None]*np.array([.061,.045,.032])
    bow=513.-4.55*g(r-12,7.)+8.4*s(13,41,r)
    patch+=(g(y-bow,1.14)*g(r,26))[...,None]*np.array([.090,.075,.058])
    patch+=a(3,546.4,13.,1.56)[...,None]*np.array([.065,.044,.029])
    patch+=a(4.,548.7,22.,4.2)[...,None]*np.array([.028,.019,.016])
    patch-=a(0,539.,64.,4.4)[...,None]*np.array([.072,.072,.091])
    patch+=a(42,548.,11,7.7)[...,None]*np.array([.052,.034,.030])
    patch-=a(0,566,49,8.5)[...,None]*np.array([.051,.039,.038])
    patch-=a(59,535,12.,6.5)[...,None]*np.array([.095,.063,.048])
    patch-=a(0,535,71.,3.)[...,None]*np.array([.051,.036,.032])
    lines=x+.15*(y-544)*np.sign(x-376)+.58*np.sin(y*.38+.021*x)
    patch+=((.013*np.sin(lines*1.79)+.016*np.sin(lines*1.21)+.012*np.cos(lines*.83))*a(0,550,35,9))[...,None]
    patch-=a(58,541.,10,3.2)[...,None]*np.array([.082,.082,.090])
    # Low-contrast flecks are intrinsic albedo only; no highlights or fake normals on the face.
    rng=np.random.default_rng(5678)
    patch+=rng.normal(size=y.shape)[...,None]*a(44,420,157,71)[...,None]*np.array([.013,.010,.009])
    for i in range(125):
        cx=int(rng.normal(376,80));cy=int(rng.normal(420,15))
        if not 206<cx<543 or not 403<cy<449: continue
        window=np.s_[cy-193:cy-186,cx-3:cx+4]
        patch[window]-=(g(x[window]-cx, rng.uniform(.45,1.3))*g(y[window]-cy,rng.uniform(.6,1.15)))[...,None]*np.array([.068,.060,.047])
    img[190:680,:755,:3]=original+mask[...,None]*(patch-original)
    write(n,img,'Face')
    m,n,img=get('Eyebrows')
    p(m).inputs['Specular IOR Level'].default_value=.135
    y,x=np.mgrid[:256,:256]
    t=(x+.47*y+.67*np.sin(x*.17+y*.02))
    f=.112+.034*np.cos(.8*t)+.015*np.sin(1.49*t)+.017*np.cos(.13*t)
    f=f*(.66+.45*s(10,193,x))+s(165,197,y)*(.015+.017*s(204,244,y))
    img[:,:,:3]=f[...,None]*np.array([1.12,.87,.71])
    write(n,img,'BrowFiber')
    bpy.context.view_layer.update()
_r7_paint()
"""R7 hair: reshape individual R6 clumps, add tapered head-bound fine layers.
Execute once on the exact live Blender MCP R6 import, after face and iris."""
import bpy,bmesh,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
assert not bpy.app.background
def _r7_hair():
    sc=bpy.context.scene
    o=sc.objects['K_Hair']; me=o.data
    assert len(me.vertices)==5004 and len(me.polygons)==7200
    idx=o.vertex_groups['Head'].index
    assert all(len(v.groups)==1 and v.groups[0].group==idx and v.groups[0].weight==1. for v in me.vertices)
    P=np.array([tuple(v.co*1000) for v in me.vertices]); Q=P.copy()
    UV=np.empty((len(P),2))
    for l in me.loops:
        u,v=me.uv_layers.active.data[l.index].uv
        UV[l.vertex_index]=(u,1.-v)
    def smooth(a,b,x):
        x=np.clip((x-a)/(b-a),0.,1.)
        return x*x*(3.-2.*x)
    def tree(obj,mat=None):
        p=[v.co*1000 for v in obj.data.vertices]
        f=[p.vertices[:] for p in obj.data.polygons if mat==None or p.material_index==mat]
        return BVHTree.FromPolygons(p,f)
    hood=sc.objects['K_Hood']
    outer=hood.data.materials.find('KGR_R5_Oxblood')
    assert outer>=0
    barriers=[tree(hood,outer),tree(sc.objects['Eyes'])]
    adj=defaultdict(set); seen=set();locks={}
    for e in me.edges:
        a,b=e.vertices;adj[a].add(b);adj[b].add(a)
    for v in me.vertices:
        if v.index in seen: continue
        q=[v.index]; piece=q.copy(); seen.add(v.index)
        while q:
            for a in sorted(adj[q.pop()]-seen):q.append(a);piece.append(a);seen.add(a)
        if len(piece)!=45:continue
        c=np.array(sorted(piece,key=lambda i: (round(UV[i,1],3),UV[i,0]))).reshape(9,5)
        locks[min(piece)]=c
    assert len(locks)==105
    changed=0
    for k,row in locks.items():
        t=UV[row,1,None]; a=UV[row,0,None]-.5; R=P[row]
        cent=R.mean(1)[:,None,:]
        tip=cent[-1,0]; mid=cent[4,0]; sign=1. if mid[0]>0 else -1.
        wide=np.linalg.norm(R[4,4]-R[4,0])>10.
        n=(k*.014874615)%1.
        b=smooth(.18,.995,t); f=smooth(.39,1.,t)
        sine=np.sin(math.pi*t)**2; bend=np.sin(math.pi*smooth(.12,1.,t))
        offset=np.zeros_like(R)
        x,y,z=[offset[:,:,i:i+1] for i in range(3)]
        tap=np.ones_like(t)
        if tip[2]>1650 and tip[1]<-69:
            # Break up triangular, parallel tips. Maintain the long lock over
            # the glabella while exposing the brow heads on each side.
            taper=1. if wide else .28
            tap-=.19*b*taper
            if k in (1449,1494):
                x+=1.02*b+1.6*bend
                z+=(-.34 if wide else 1.95)*f
                y+=.4*b
            elif abs(tip[0])<19:
                x+=sign*(4.3*f-1.4*bend)
                z+=(7+3.*n)*f;y+=1.2*f
            else:
                x+=sign*((3.4+4.6*n)*f-1.7*bend)
                z+=(1.8+7.4*(n-.29))*b
                y+=.72*b
        elif abs(mid[0])>49 and tip[1]<-44 and tip[2]>1620:
            # Comb the near-temple locks around the external corner of the eye.
            tap-=.19*b
            x+=sign*(3.5*b+3.7*bend)
            y-=(.62+3*n)*f
            z-=f*(4.+n*7.7)+a*f*(1.-t)*6.4
            if mid[0]>0:
                x+=sign*(3.0*b)
                z+=7.*b
        elif abs(mid[0])>44 and tip[2]<1644 and tip[1]<58:
            # These are the former straight bob panels. Seat underlayers
            # farther toward the ear, curve the outer wisp tips forward.
            length=cent[0,0,2]-tip[2]
            taper=.47 if wide else .29
            tap-=taper*smooth(.44,.96,t)
            tap+=.06*bend
            if tip[2]>1588 and mid[1]<-43:
                x+=sign*((1.7+2.3*n)*bend+(.91+3.8*n)*f)
                y-=f*(2.3+3.9*n)
                z+=(1-n)*4.*b-a*f*(1.-t)*5.5
            elif mid[1]<-30.:
                x+=sign*(-3.2*bend+(3+10*n)*b)
                y+=(1.-n)*3.*bend-(4.+8*n)*f
                z+=(5.4+12*n)*f+4.*a*b*(1.-t)
            else:
                x+=sign*((1.1-3.8*n)*bend+(2.+10*n)*f)
                y+=(4.-10.*n)*bend-(2.8+12.*n)*f
                z+=(3.6+16.*n)*f+4.2*a*b*(1.-t)
            # Ease back the tresses that would otherwise spear the neckline
            # on either side of the jaw in front ortho.
            if abs(tip[0])<54:
                x+=sign*7.*f; z+=3.7*b
            if abs(tip[0])>74:
                x-=sign*(9+6*n)*f
                y+=7.*f
        else:
            continue
        # Slightly interleaved fringe groups, avoiding the equal-length comb.
        if k in (1449,1494):
            x+=3.3*f+1.6*bend
            z+=1.7*f
        if k in (1629,1674,1719,1764,1809,1854):
            x+=np.interp(k,[1629,1674,1719,1764,1809,1854],[1.4,2.,.9,-1.3,4.6,3.1])*f
            z-=np.interp(k,[1629,1674,1719,1764,1809,1854],[1.4,8.1,10.,11.,10.,13.])*f
            tap+=.37*bend
        if k in (1179,1224,1269,1314,1359,1404):
            x+=np.interp(k,[1179,1224,1269,1314,1359,1404],[-1.9,1.2,.7,3.,-2.,-2.])*f
            z-=np.interp(k,[1179,1224,1269,1314,1359,1404],[2.4,5.1,7.8,5.5,3.2,4.1])*f
            tap+=.23*bend
        if tip[2]<1604 and abs(mid[0])>50 and mid[1]>-52:
            x-=sign*2.65*b
            y-=f*3.73
            z+=f*(-1.83+3.2*np.sin(.1*k))
            tap+=.14*bend
        if k in (4554,4824):
            z-=9.5*f
            x-=sign*3.3*f
            y+=3.55*f
        if k in (4419,4734,4464):
            x-=sign*2.15*f
        Q[row]=cent+tap*(R-cent)+offset
        changed+=1
    # Keep altered locks out of the original hood shell. If a lock has no
    # headroom retain its original position rather than trimming the shell.
    def overlap(q,faces):
        t=BVHTree.FromPolygons([Vector(x) for x in q],faces)
        return [i for ref in barriers for i,j in t.overlap(ref)]
    owner={i:k for k,row in locks.items() for i in row.ravel()}
    polys=[tuple(f.vertices) for f in me.polygons]
    blocked=set()
    for fac in (.61,.27,0.):
        ids={owner[polys[h][0]] for h in overlap(Q,polys)}
        if not ids:break
        for k in sorted(ids):
            blocked.add(k);rr=locks[k]
            Q[rr]=P[rr]+fac*(Q[rr]-P[rr])
    assert not overlap(Q,polys)
    for v,co in zip(me.vertices,Q):v.co=co*.001
    me.update()
    print('hair clumps reshaped',changed,'bounded',sorted(blocked))
    # Curved strands and paired tapers. Roots start within existing clumps.
    guides=[]
    def lock(ctrl,width,off=.0,twist=.25,seed=0.):
        ctrl=np.array(ctrl,float)
        t=np.linspace(0,1,9)
        h=t[:,None]
        m=ctrl[0]*(1.-h)**3+3*ctrl[1]*h*(1.-h)**2+3*ctrl[2]*h*h*(1.-h)+ctrl[3]*h**3
        axial=np.gradient(m,axis=0)
        side=1 if m[0,0]>0 else -1.
        guide=np.column_stack((np.ones_like(t),side*(twist+.26*np.sin(t*math.pi)),np.zeros_like(t)))
        d=guide-axial*np.sum(guide*axial,axis=1,keepdims=True)/np.sum(axial*axial,axis=1,keepdims=True)
        d/=np.linalg.norm(d,axis=1,keepdims=True)
        ww=width*(.30+.70*np.sin(t**.79*math.pi)**.70)*(1.-t**1.7)+.026
        center=m+d*off*np.sin(h*math.pi)
        row=np.array([[p-dv*w*.5,p+dv*w*.5] for p,dv,w in zip(center,d,ww)])
        ff=[tri for j in range(8) for tri in ((j*2,j*2+1,j*2+3),(j*2,j*2+3,j*2+2))]
        if overlap(row.reshape(-1,3),ff):return
        guides.append((row,seed))
    front=[
      ([(4,-96,1731),(11,-110,1710),(21,-112,1681),(-4,-100,1656)],1.2),
      ([(1,-98,1721),(20,-109,1707),(8,-110,1674),(-8,-100,1661)],.58),
      ([(25,-95,1724),(18,-107,1706),(3,-109,1684),(-7,-98,1663)],.60),
      ([(-33,-92,1719),(-28,-109,1701),(-27,-102,1682),(-43,-91,1665)],.86),
      ([(-26,-91,1729),(-14,-103,1701),(-25,-105,1683),(-14,-94,1668)],1.0),
      ([(-23,-93,1712),(-21,-103,1691),(-16,-104,1679),(-11,-94,1662)],.56),
      ([(20,-93,1728),(21,-103,1708),(36,-97,1691),(21,-94,1669)],.74),
      ([(30,-90,1730),(51,-88,1707),(39,-100,1681),(37,-90,1673)],1.0)]
    front.extend([
      ([(4,-93,1734),(21,-112,1707),(16,-107,1679),(-3,-98,1658)],1.13),
      ([(22,-92,1729),(8,-101,1702),(15,-104,1691),(-6,-100,1658)],.79),
      ([(-44,-78,1716),(-28,-103,1698),(-34,-92,1677),(-41,-88,1670)],1.24),
      ([(32,-82,1723),(52,-95,1705),(50,-94,1681),(40,-89,1673)],1.1),
    ])
    for i,(c,w) in enumerate(front):
        if i not in (1,2):lock(c,w,seed=i*.103)
    # At the side, layered sweeps: short by the scar, outward kick near
    # the cheekbone, and a few soft wisps against the jaw and nape.
    fans=[
     ([(52,-78,1709),(67,-82,1686),(53,-73,1660),(59,-66,1643)],2.6),
     ([(54,-79,1703),(69,-75,1680),(62,-79,1653),(51,-65,1632)],1.5),
     ([(56,-73,1710),(80,-74,1668),(57,-67,1651),(57,-62,1617)],3.1),
     ([(61,-62,1690),(78,-70,1664),(62,-66,1642),(63,-56,1623)],1.1),
     ([(63,-58,1686),(86,-57,1650),(62,-64,1626),(53,-49,1600)],5.1),
     ([(74,-56,1674),(77,-71,1637),(63,-64,1615),(48,-46,1607)],1.24),
     ([(63,-63,1680),(78,-63,1646),(85,-46,1628),(90,-27,1616)],4.2),
     ([(68,-57,1672),(82,-54,1623),(83,-39,1623),(92,-25,1619)],1.2),
     ([(71,-49,1668),(89,-42,1640),(80,-58,1604),(56,-48,1587)],5.6),
     ([(66,-47,1665),(88,-64,1628),(70,-55,1607),(52,-43,1595)],1.18),
     ([(65,-44,1652),(76,-60,1615),(62,-53,1612),(55,-45,1588)],.69),
     ([(78,-41,1651),(74,-54,1622),(87,-31,1601),(88,-16,1587)],4.1),
     ([(74,-36,1644),(96,-45,1627),(76,-33,1607),(64,-22,1570)],4.4),
     ([(71,-30,1638),(91,-40,1588),(75,-28,1580),(59,-32,1559)],2.6),
     ([(77,-22,1632),(84,-27,1598),(75,-34,1577),(56,-21,1540)],1.66),
     ([(74,-12,1625),(94,-23,1598),(84,-8,1587),(76,-6,1557)],4.9),
     ([(76,-17,1632),(86,-25,1595),(78,-6,1570),(85,11,1552)],2.1),
     ([(68,0,1622),(90,-7,1594),(78,8,1573),(76,27,1550)],2.4),
     ([(67,-6,1617),(84,-8,1578),(60,-9,1570),(53,8,1534)],3.6)]
    fans.extend([
     ([(65,-56,1697),(72,-80,1668),(56,-73,1644),(54,-61,1631)],1.8),
     ([(63,-58,1677),(88,-54,1628),(71,-57,1610),(62,-41,1594)],6.4),
     ([(72,-45,1673),(84,-45,1638),(74,-55,1610),(56,-45,1604)],3.75),
     ([(67,-24,1678),(87,-34,1622),(80,-23,1595),(62,-11,1571)],8.1),
     ([(70,-13,1651),(82,-34,1600),(60,-32,1588),(53,-13,1557)],7.4),
     ([(66,-10,1652),(80,-21,1600),(68,-15,1587),(62,-4,1546)],6.2),
     ([(60,2,1661),(85,-11,1606),(78,-5,1583),(52,12,1548)],7.5),
     ([(59,5,1672),(78,24,1610),(64,33,1565),(51,32,1543)],6.8),
     ([(61,-27,1685),(82,-41,1654),(87,-39,1626),(92,-25,1611)],4.2)
    ])
    fans.extend([
     ([(65,-49,1681),(73,-66,1653),(79,-55,1622),(60,-46,1592)],5.3),
     ([(63,-49,1667),(77,-64,1646),(76,-54,1626),(56,-48,1580)],2.6),
     ([(69,-30,1678),(79,-43,1637),(73,-32,1599),(49,-23,1566)],9.6),
    ])
    for i,(c,w) in enumerate(fans):
        if i in (3,10,14,16): continue
        for side in (-1.,1.):
            ct=np.array(c,float)
            if side>0:
                ct[:,2]+=np.linspace(0,6.2*math.sin(3.7*i+1.2),4)
                ct[2:,0]+=3.2*math.cos(i*1.74)
            ct[:,0]*=side
            lock(ct,w,off=.84*math.sin(i*.97),twist=.55,seed=(i*.127+side*.093)%1.)
    bm=bmesh.new();bm.from_mesh(me)
    uv=bm.loops.layers.uv.active; weights=bm.verts.layers.deform.verify()
    for row,seed in guides:
        last=None
        for j,pts in enumerate(row):
            now=[]
            for ii,p in enumerate(pts):
                v=bm.verts.new(Vector(p)*.001); v[weights][idx]=1.
                now.append((v,(.07+.64*seed+.21*ii,1.-j/8.)))
            if last is not None:
                for triangle in ((last[0],last[1],now[1]),(last[0],now[1],now[0])):
                    pp=bm.faces.new([q[0] for q in triangle]);pp.smooth=True
                    for loop,q in zip(pp.loops,triangle):loop[uv].uv=q[1]
            last=now
    bm.normal_update();bm.to_mesh(me);bm.free();me.update()
    assert len(me.polygons)-7200+472 <= 1500
    print('strand guides',len(guides),'added triangles',len(me.polygons)-7200)
    assert all(len(v.groups)==1 and v.groups[0].group==idx and v.groups[0].weight==1. for v in me.vertices)
    obj=tree(o); assert not any(obj.overlap(t) for t in barriers)
    # Root-to-tip tonal change plus low-frequency sculpted specular breakup,
    # without alpha sorting, extra render passes, or a second shader.
    mat=me.materials[0]
    n=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Roughness'].default_value=.57
    p.inputs['Specular IOR Level'].default_value=.16
    h,w=512,256
    yy,xx=np.mgrid[:h,:w];u=xx/w;v=yy/h
    comb=(u+.009*np.sin(4.*v+5.*u)+.004*np.cos(9*v+11*u))
    f=np.pi*2*comb
    streak=.025*np.sin(13*f)+.017*np.sin(41*f+.88)+.014*np.cos(67*f-.12)+.012*np.sin(97*f)
    ribbon=.6*np.cos(5*f)+.4*np.cos(3*f+1.9)
    rise=np.exp(-((v-.47-.093*np.cos(7*u))/.185)**2)
    fine=np.clip(np.cos(17.*f+2.5*v),0.,1.)**5
    value=.081+.028*ribbon+streak*.85+rise*(.041+.062*fine+.010*ribbon)
    value*=.85+.15*np.sin(v*np.pi)
    new=bpy.data.images.new('Kagari_R7_LayeredComb',width=w,height=h,alpha=True,float_buffer=False)
    pix=np.ones((h,w,4),np.float32)
    pix[:,:,:3]=np.clip(value[...,None]*np.array([1.09,.915,.86]),.018,.30)
    new.pixels.foreach_set(pix[::-1].ravel());new.update();new.file_format='PNG';new.pack()
    n.image=new
    bpy.context.view_layer.update()
_r7_hair()
