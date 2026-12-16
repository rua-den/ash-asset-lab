"""R12 author-defined local texture adjustments, made only through live Blender MCP.
No photographed or goal texture pixels used. Existing UV map preserved.
"""
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def _r12_paint():
    O=bpy.context.scene.objects
    def g(x,w):return np.exp(-(x/w)**2)
    def s(a,b,d):
        t=np.clip((d-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    def T(mesh,color):
        mat=O[mesh].data.materials[0]
        n=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name==color)
        return mat,n
    def read(node):
        w,h=node.image.size;a=np.empty((h,w,4),np.float32)
        node.image.pixels.foreach_get(a.ravel())
        return a[::-1].copy()
    def put(node,p,name):
        h,w=p.shape[:2]
        I=bpy.data.images.new(name,width=w,height=h,alpha=True)
        I.colorspace_settings.name=node.image.colorspace_settings.name
        I.pixels.foreach_set(np.clip(p[::-1],0,1).astype('f').ravel())
        I.update(); I.file_format='PNG';I.pack();node.image=I
        print(name,I.packed_file.size)
    mat,skin=T('Superhero_Female','sRGB');_,normal=T('Superhero_Female','Non-Color')
    assert mat.name=='KGR_R10_Portrait'
    A=read(skin);N=read(normal)
    assert A.shape==N.shape==(2048,2048,4)
    ys=slice(276,643);xs=slice(94,660);y,x=np.mgrid[ys,xs]
    U=A[ys,xs,:3].copy();P=U.copy();r=abs(x-376.3)
    edge=s(94,166,x)*s(660,592,x)*s(276,306,y)*s(642,587,y)
    cheek=g(r-107.,89.)*g(y-443.,99.);high=np.clip((U@np.array([.2126,.7152,.0722])-.39)*2.7,0,1)
    # Lower highly reflective-looking baked makeup in pale cheeks and
    # add low red-brown midtone richness without erasing texture.
    mix=(.32+.68*high)*cheek
    P+=mix[...,None]*np.array([-.012,-.018,-.011])
    P+=g(r-107.,54.)[...,None]*g(y-455,52.)[...,None]*np.array([.009,-.003,-.001])
    P+=g(r-126.,58.)[...,None]*g(y-407,17.)[...,None]*np.array([-.012,-.012,-.007])
    t=np.clip((y-402)/69,0.,1.)
    loc=271.3-44.4*t-6.2*np.sin(t*np.pi*1.093)+.70*np.sin(t*16.1)+.31*np.sin(t*31.7)
    fade=s(0,.12,t)*s(1,.83,t);d=x-loc
    scar=g(d,6.2)*fade
    A0=np.clip(np.rint(loc).astype(int)-xs.start,12,U.shape[1]-13)
    yy=np.arange(len(U))[:,None]
    adjacent=.48*U[yy,A0-10]+.52*U[yy,A0+9]
    # Muting raised bright dye and keeping a short warm healed contour.
    P+=(adjacent-P)*(.23*scar)[...,None]
    P-=((.52+.48*g(y-436,20))*g(d-.28,1.6)*fade)[...,None]*np.array([.060,.040,.038])
    p0=np.clip(np.rint(376.3-r).astype(int)-xs.start,0,U.shape[1]-1)
    p1=np.clip(np.rint(376.3+r).astype(int)-xs.start,0,U.shape[1]-1)
    left=U[yy,p0];right=U[yy,p1]
    # Separate a short soft edge around each nostril from the previous
    # hard black occlusion baked into the nose texture.
    dark=(g(r-25.1,12.3)*g(y-468.2,8.9)+.44*g(r-9.,7.1)*g(y-474.3,5.0))
    frame=.52*(left+right)/2+.48*P
    mid=frame@np.array([.2126,.7152,.0722])
    patch=np.maximum(0,.52-mid)*.71
    P+=dark[...,None]*patch[...,None]*np.array([1.06,.91,.79])
    P+=g(r-25.,8.5)[...,None]*g(y-469.,2.4)[...,None]*np.array([.012,.009,.008])
    P-=g(r,6.7)[...,None]*g(y-454.,7.5)[...,None]*np.array([.015,.016,.016])
    P+=g(r-15.,7.9)[...,None]*g(y-496.6,9.4)[...,None]*np.array([.006,.003,.004])
    # Neutral cocoa and muted red, not vivid upper-lip lipstick.
    lip=g(r-6.5,39.)*g(y-538.,16.4)
    P-=lip[...,None]*np.array([.019,.004,.009])
    shimmer=g(r-13.,24.8)*g(y-545.3,2.5)
    P+=shimmer[...,None]*np.array([.010,.006,.007])
    # Retain the natural central joint, ease out the two smoky painted
    # dark tails so the action-ready lip line doesn't read smudged.
    cut=g(r-44.5,17.1)*g(y-532.9,5.4)
    P+=cut[...,None]*np.clip((.447-P@np.array([.2126,.7152,.0722]))*.35,0,.11)[...,None]*np.array([1.09,.94,.80])
    cupid=512.7-2.6*g(r-13.4,7.7)+.0058*r*r
    P+=g(y-cupid,1.45)[...,None]*g(r-12.,27.)[...,None]*np.array([.014,.008,.006])
    A[ys,xs,:3]=U+edge[...,None]*(P-U)
    n=N[ys,xs,:3];v=2*n-1
    # Reduced scar swelling and softer nostril normals in just these zones.
    amount=np.clip(.25*scar+.50*dark+.12*g(r,21.)*g(y-448,16.),0,.46)*edge
    vv=v.copy();vv[:,:,:2]*=(1.-amount)[...,None]
    vv/=np.maximum(1e-10,np.linalg.norm(vv,axis=2))[:,:,None]
    use=np.clip(5.*amount,0,1)
    n[:]=n+use[...,None]*(.5+.5*vv-n)
    put(skin,A,'KGR_R12_PortraitColor')
    put(normal,N,'KGR_R12_PortraitNormal')
    mat.name='KGR_R12_Portrait'
    m,n=T('Eyes','sRGB');assert m.name=='KGR_R11_Globe'
    E=read(n);assert E.shape==(256,256,4)
    p=E[:,:,:3]; y,x=np.mgrid[:256,:256]
    dx=x-126.8;dy=y-127.7;R=np.hypot(dx,dy);t=np.arctan2(dy,dx)
    fil=.36*np.sin(43*t+.020*R*R)+.28*np.sin(67*t+.245*R)+.20*np.cos(91*t-.132*R)+.16*np.sin(119*t+.382*R)
    amber=(.192+.088*g(R-17.2,4.8)*s(-12.,16.,dy)+.046*g(R-13.6,3.4)+.072*fil)*(.77+.23*s(-12.,3.,dy))
    iris=amber[...,None]*np.array([1.24,.741,.482])
    rim=s(20.7,24.3,R)
    iris+=(np.array([.055,.038,.033])-iris)*rim[...,None]
    pupil=s(12.23,10.66,R)
    iris+=(np.array([.028,.022,.021])-iris)*pupil[...,None]
    catch=.84*g(dx+4.8,1.67)*g(dy+7.,1.60)+.17*g(dx+1.9,1.26)*g(dy+7.78,1.27)
    iris+=(np.array([.885,.859,.803])-iris)*np.clip(catch,0,1)[...,None]
    arc=.18*g(R-18.7,1.66)*g(t-.83,.25)
    iris+=(np.array([.63,.46,.34])-iris)*arc[...,None]
    iris_mask=s(25.72,24.25,R)
    p[:]=p+(iris-p)*iris_mask[...,None]
    # Retain the sclera texels and UVs. Lower broad corneal glare so warm
    # iris pigment remains legible in cool side lighting.
    b=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value=.345
    b.inputs['Specular IOR Level'].default_value=.128
    put(n,E,'KGR_R12_IrisUmber')
    m.name='KGR_R12_Globe'
    bpy.context.view_layer.update()
_r12_paint()
