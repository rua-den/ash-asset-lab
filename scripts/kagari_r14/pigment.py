"""R14: soft cheek and eyelid planes, lower-nose occlusion and living iris depth.
Authored and packed entirely in the live Blender MCP context; no source artwork pixels used.
"""
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def R14_pigment():
    O=bpy.context.scene.objects
    def s(a,b,q):
        t=np.clip((q-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    def g(q,w):return np.exp(-(q/w)**2)
    def node(name,color,mat):
        m=O[name].data.materials[0]
        assert m.name==mat
        return m,next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name==color)
    def read(n):
        w,h=n.image.size; a=np.empty((h,w,4),np.float32)
        n.image.pixels.foreach_get(a.ravel());return a[::-1].copy()
    def put(n,p,name):
        h,w=p.shape[:2]
        i=bpy.data.images.new('KGR_R14_'+name,width=w,height=h,alpha=True)
        i.colorspace_settings.name=n.image.colorspace_settings.name
        i.pixels.foreach_set(np.clip(p[::-1],0.,1.).astype('f').ravel())
        i.update();i.file_format='PNG';i.pack();n.image=i
        print(i.name,i.packed_file.size)
    m,n=node('Superhero_Female','sRGB','KGR_R12_PortraitC')
    _,a=node('Superhero_Female','Non-Color','KGR_R12_PortraitC')
    A=read(n);N=read(a);assert A.shape==N.shape==(2048,2048,4)
    Y=slice(295,609);X=slice(122,635)
    y,x=np.mgrid[Y,X];r=abs(x-376.3);P=A[Y,X,:3].copy();U=P.copy()
    lim=s(122,165,x)*s(635,595,x)*s(295,322,y)*s(609,583,y)
    # Optional low enhancement around the visible tear trough. Soften the
    # hard triangular pigment and retain color but not bright orange.
    inner=g(r-53.5,13.0)*g(y-372.8,11.4)
    corner=g(r-62.,18.0)*g(y-393.3,11.7)
    crease=g(y-(391.6-.0095*(r-101.)**2),2.30)*g(r-108.7,60.0)
    orbit=g(r-104.2,47.2)*g(y-398.4,16.4)
    wing=g(r-149.8,29.7)*g(y-372.,13.5)
    P+=inner[...,None]*np.array([.020,.025,.020])
    P+=corner[...,None]*np.array([.016,.018,.015])
    P+=crease[...,None]*np.array([.035,.027,.023])
    P+=orbit[...,None]*np.array([.002,.011,.012])
    P+=wing[...,None]*np.array([.011,.014,.013])
    # Keep a clear but soft nose sill; soften broad outside darkness and
    # paired central specular-looking albedo, not the scar on the cheek.
    wingN=g(r-31.3,12.4)*g(y-457.6,14.3)
    hole=g(r-24.9,7.8)*g(y-468.8,5.0)
    sill=g(r-13.2,9.0)*g(y-477.9,7.2)
    ridge=g(r-16.9,7.4)*g(y-440.8,15.5)
    large=g(r,15.5)*g(y-455.1,10.9)
    Yp=P@np.array([.2126,.7152,.0722])
    lift=np.maximum(0,.60-Yp)*(.23*hole+.11*wingN)
    P+=lift[...,None]*np.array([1.02,.85,.80])
    P+=ridge[...,None]*np.array([.013,.013,.011])
    P+=sill[...,None]*np.array([.013,.011,.009])
    P-=large[...,None]*np.array([.016,.019,.016])
    fill=g(r-51.3,14.1)*g(y-534.5,9.6)
    lip=g(r-16.7,47.8)*g(y-544.,16.4)
    P+=fill[...,None]*np.array([.009,.013,.011])
    P+=lip[...,None]*np.array([-.003,.008,.006])
    A[Y,X,:3]=U+lim[...,None]*(P-U)
    put(n,A,'PortraitColor')
    p=N[Y,X,:3];V=2*p-1;W=V.copy()
    # Soften local tangent normals around the under-eye and alar crease
    # while preserving the actual scar, cheek grain and philtrum elsewhere.
    amp=np.clip(.22*crease+.17*corner+.14*inner+.32*hole+.12*wingN+.10*sill,0.,.34)*lim
    W[:,:,:2]*=(1.-amp)[...,None]
    W/=np.maximum(1e-9,np.linalg.norm(W,axis=2))[:,:,None]
    p[:]=p+np.clip(5.*amp,0.,1.)[...,None]*(.5+.5*W-p)
    put(a,N,'PortraitRelief');m.name='KGR_R14_Portrait'
    m,e=node('Eyes','sRGB','KGR_R12_Globe');I=read(e)
    assert I.shape==(256,256,4); a=I[:,:,:3]
    y,x=np.mgrid[:256,:256];dx=x-126.8;dy=y-127.7;R=np.hypot(dx,dy);t=np.arctan2(dy,dx)
    # Preserve exact scleral pixels and diffuse properties. Low brown
    # striation above aperture, and a silver warm point rather than a
    # flat orange disc. Pupil remains centred in the globe.
    f=s(25.6,24.22,R)
    p=a.copy()
    ann=g(R-17.2,5.1)
    warmth=(.032+.021*np.sin(53.13*t+.45*R)+.017*np.cos(77.2*t-.13*R))*ann*s(-10.,14.,dy)
    p+=warmth[...,None]*np.array([1.,.72,.50])
    inner=s(12.67,11.02,R)
    p+=(np.array([.031,.025,.024])-p)*(.54*inner)[...,None]
    limbal=g(R-22.88,1.7)
    p-=limbal[...,None]*np.array([.014,.010,.007])
    limit=g(dx+4.65,1.90)*g(dy+7.20,1.62)
    glint=g(dx+4.2,1.40)*g(dy+7.7,1.36)
    p+=(np.array([.634,.560,.488])-p)*(.24*limit)[...,None]
    p+=(np.array([.917,.851,.773])-p)*(.415*glint)[...,None]
    a[:]=a+f[...,None]*(p-a)
    put(e,I,'DarkHazelIris')
    sh=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    sh.inputs['Roughness'].default_value=.355
    sh.inputs['Specular IOR Level'].default_value=.108
    m.name='KGR_R14_Globe'
    bpy.context.view_layer.update()
R14_pigment()
