"""R12-C pigment and normal pass layered on B, authored in live Blender MCP.
Adds no slots, channels, topology or artwork textures.
"""
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def _face_r12c_paint():
    def s(a,b,d):
        t=np.clip((d-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    def g(a,w):return np.exp(-(a/w)**2)
    obj=bpy.context.scene.objects['Superhero_Female'];mat=obj.data.materials[0];assert mat.name=='KGR_R12_Portrait'
    def fetch(color):
        tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name==color)
        A=np.empty((2048,2048,4),np.float32);assert tex.image.size[:]==(2048,2048)
        tex.image.pixels.foreach_get(A.ravel());return tex,A[::-1].copy()
    def pack(node,data,name):
        I=bpy.data.images.new(name,width=2048,height=2048,alpha=True)
        I.colorspace_settings.name=node.image.colorspace_settings.name
        I.pixels.foreach_set(np.clip(data[::-1],0,1).astype('f').ravel());I.update();I.file_format='PNG';I.pack()
        node.image=I
        print(name,I.packed_file.size)
    skin,A=fetch('sRGB');normal,N=fetch('Non-Color')
    ys=slice(326,513);xs=slice(182,570);y,x=np.mgrid[ys,xs];U=A[ys,xs,:3];r=np.abs(x-376.3);P=U.copy()
    curve=np.clip((y-402.)/69.,0.,1.)
    baseline=271.3-44.4*curve-6.2*np.sin(curve*np.pi*1.093)+.70*np.sin(curve*16.1)+.31*np.sin(curve*31.7)
    idx=np.clip(np.rint(baseline).astype(int)-xs.start,12,U.shape[1]-13)
    neighboring=.43*U[np.arange(len(U))[:,None],idx-10]+.57*U[np.arange(len(U))[:,None],idx+9]
    micro=(U-.5*(np.roll(U,1,axis=1)+np.roll(U,-1,axis=1)))*.19
    shadow=(.8+.2*g(y-433.,22))*g(x-baseline,4.3)*s(398,410,y)*s(474,456,y)
    P+=(neighboring+micro-P)*(.55*shadow)[...,None]
    # A darker healed warm scar, narrow and curved with one short irregular
    # secondary mark. This deliberately preserves surrounding skin pores.
    q=np.clip((y-399.0)/72.,0.,1.)
    v=274.9-48.8*q-8.67*np.sin(q*np.pi*.95)+.91*np.sin(q*15.5)+.29*np.sin(q*32)
    taper=s(.025,.14,q)*s(1,.74,q)
    dd=x-v
    width=.90+.58*np.sin(np.pi*q)**.83
    pigment=g(dd+.04,width)*taper*(.93+.09*np.sin(.97*x+.81*y)+.075*np.cos(1.5*y+.16*x))
    rim=g(dd+1.7,1.5)*taper
    pale=g(dd-2.2,.95)*taper
    branch=g(x-(260.4-.53*(y-417)),.70)*g(y-418.,4.9)*s(421,418,y)*s(410,415,y)
    P+=pigment[...,None]*np.array([-.108,-.124,-.117])
    P+=rim[...,None]*np.array([.017,-.021,-.020])
    P+=pale[...,None]*np.array([.013,.012,.011])
    P-=branch[...,None]*np.array([.026,.035,.034])
    # Tear duct reads as a small rounded wet fold, not shadow painted on
    # the sclera. Face texture only: hold the globe and lash resources.
    fold_y=385.4-.215*(75.-r)+.0052*(r-81.)**2
    duct=g(r-53.,8.8)*g(y-366.8,7.2)
    inner_lip=g(r-55.7,9.8)*g(y-373.9,1.85)
    line=g(y-fold_y,1.43)*g(r-71.0,21.)
    volume=g(y-fold_y-3.8,3.7)*g(r-70.,23.)
    ease=g(y-fold_y+2.1,3.1)*g(r-72.1,20.)
    P+=duct[...,None]*np.array([.027,-.011,-.014])
    P+=inner_lip[...,None]*np.array([.024,.014,.015])
    P-=line[...,None]*np.array([.018,.021,.017])
    P+=volume[...,None]*np.array([.020,.014,.012])
    P+=ease[...,None]*np.array([.012,.006,.005])
    # Lower a sharp nasal rim highlight and gradually refill flank tone;
    # retain a true subtle undernose for depth rather than flattening it.
    wall=g(r-17.3,12.1)*g(y-429.,22.4)
    hard=g(r-18.,9.3)*g(y-458.4,4.5)
    base=g(r-25.2,8.0)*g(y-469.,6.9)
    center=g(r-5.,13.3)*g(y-449.,11.8)
    occ=np.clip((.49-P@np.array([.213,.715,.072]))*.42,0,.107)
    P+=wall[...,None]*np.array([.019,.016,.014])
    P+=base[...,None]*occ[...,None]*np.array([.92,.77,.72])
    P-=hard[...,None]*np.array([.012,.013,.011])
    P-=center[...,None]*np.array([.014,.019,.020])
    edge=s(182,201,x)*s(570,553,x)*s(326,351,y)*s(513,495,y)
    A[ys,xs,:3]=U+edge[...,None]*(P-U)
    pack(skin,A,'KGR_R12_PortraitColorC')
    p=N[ys,xs,:3];V=2*p-1
    bump= -.19*pigment+.16*rim+.19*inner_lip-.096*line+.125*volume
    dy,dx=np.gradient(bump*edge)
    W=V.copy()
    damp=1.-.23*base-.17*hard-.058*wall
    W[:,:,0]=W[:,:,0]*damp-.162*dx;W[:,:,1]=W[:,:,1]*damp+.162*dy
    W/=np.maximum(1e-10,np.linalg.norm(W,axis=2))[:,:,None]
    changed=np.clip(4.87*(np.abs(dx)+np.abs(dy)+.37*base+.27*hard+.12*wall),0,1)*edge
    p[:]=p+changed[...,None]*(.5+.5*W-p)
    pack(normal,N,'KGR_R12_PortraitNormalC');mat.name='KGR_R12_PortraitC'
    bpy.context.view_layer.update()
_face_r12c_paint()
