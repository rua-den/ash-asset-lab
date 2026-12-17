"""R15 graded skin finish authored in active Blender MCP with exact hand atlas preservation."""
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def R15_finish():
    def g(x,w):return np.exp(-(x/w)**2)
    def s(a,b,x):
        t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    o=bpy.context.scene.objects['Superhero_Female'];m=o.data.materials[0]
    assert m.name=='KGR_R14_HandsAndFace'
    def texture(color):
        n=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name==color)
        assert n.image.size[:]==(2048,2048)
        a=np.empty((2048,2048,4),np.float32);n.image.pixels.foreach_get(a.ravel())
        return n,a[::-1].copy()
    def reuse(n,P,name):
        im=bpy.data.images.new(name,width=2048,height=2048,alpha=True)
        im.colorspace_settings.name=n.image.colorspace_settings.name
        im.pixels.foreach_set(np.clip(P[::-1],0.,1.).astype('f').ravel())
        im.file_format='PNG';im.update();im.pack();n.image=im
        print(im.name,im.packed_file.size)
    C,A=texture('sRGB');B,N=texture('Non-Color')
    yy=slice(310,602);xx=slice(164,588)
    y,x=np.mgrid[yy,xx];r=abs(x-376.3);data=A[yy,xx,:3];P=data.copy()
    band=s(164.,193.,x)*s(588.,554.,x)*s(310.,332.,y)*s(602.,580.,y)
    luma=P@np.array([.2126,.7152,.0722])
    sheen=s(.48,.76,luma)*(g(r-75.,71.)*g(y-448.,79.)+.37*g(r,32.)*g(y-552.,40.))
    scar_zone=g(x-(267.3-.59*(y-412.)),13.)*g(y-435.,29.5)
    sheen*=1.-.86*scar_zone
    P-=sheen[...,None]*np.array([.033,.022,.010])
    # Midtone warmth without introducing additional gloss or changing the
    # original face material factors shared by hands and limbs.
    middle=g(r-97.7,67.0)*g(y-446.0,58.6)*(.47+.53*g(luma-.55,.22))
    middle*=1.-.85*scar_zone
    P+=middle[...,None]*np.array([-.009,.004,.005])
    fine=np.sin(x*.091+np.sin(y*.089)*.8)*np.cos(y*.078-.34*np.sin(x*.078))
    P+=fine[...,None]*middle[...,None]*np.array([.004,.002,.001])
    # Fairly elongated, low spot of occlusion below the new rounded wings.
    # Main shadow is the physical mesh; pigment treatment only removes the
    # leftover upward triangle and keeps a barely visible dark seam.
    nostril_x=r-24.9
    old_peak=g(nostril_x,9.4)*g(y-468.0,6.6)
    lowerWing=g(r-32.5,12.2)*g(y-469.4,9.1)
    crest=g(r-15.5,15.4)*g(y-460.5,5.6)
    curve=468.5+.0108*(nostril_x+2.6)**2+.064*nostril_x
    aperture=g(y-curve,2.45)*g(nostril_x,7.5)
    P+=old_peak[...,None]*np.maximum(0.,.55-luma)[...,None]*np.array([.198,.155,.141])
    P-=aperture[...,None]*np.array([.011,.014,.013])
    P+=lowerWing[...,None]*np.array([.015,.010,.008])
    P-=crest[...,None]*np.array([.008,.009,.006])
    pucker=g(r-18.,15.0)*g(y-491.0,8.5)
    P+=pucker[...,None]*np.array([.007,.004,.003])
    # A thin warm waterline and softened lower rim, with neither false
    # lashes drawn into bare skin nor added glare on the cornea.
    fold_y=390.8-.0089*(r-98.4)**2
    water=g(y-fold_y,1.25)*g(r-89.3,35.1)
    lower=g(y-fold_y-3.8,3.8)*g(r-88.8,47.8)
    bag=g(r-92.1,44.3)*g(y-403.7,9.8)
    P+=water[...,None]*np.array([.017,.014,.011])
    P+=lower[...,None]*np.array([.011,.013,.010])
    P+=bag[...,None]*np.array([-.007,.006,.007])
    # Quiet the pink cast of the lower lip, keeping the true central line.
    lip=g(r-17.8,41.4)*g(y-545.6,16.)
    P+=lip[...,None]*np.array([-.011,.004,.002])
    A[yy,xx,:3]=data+band[...,None]*(P-data)
    reuse(C,A,'KGR_R15_PortraitWithHandsColor')
    p=N[yy,xx,:3];v=2.*p-1.;q=v.copy()
    w=np.clip(.36*old_peak+.20*lowerWing+.12*crest+.24*water+.095*lower+.06*sheen,0.,.45)*band
    q[:,:,:2]*=(1.-w)[...,None]
    q/=np.maximum(1e-10,np.linalg.norm(q,axis=2))[:,:,None]
    p[:]=p+np.clip(4.5*w,0.,1.)[...,None]*(.5+.5*q-p)
    reuse(B,N,'KGR_R15_PortraitRelief')
    m.name='KGR_R15_HandsAndFace'
    bpy.context.view_layer.update()
R15_finish()
