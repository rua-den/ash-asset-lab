"""R16 matte neutral lip, healed scar and balanced complexion.
Blender MCP only, with exact inherited hand atlas and material factors.
"""
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def r16_surface():
    O=bpy.context.scene.objects;M=O['Superhero_Female'].data.materials[0]
    assert M.name=='KGR_R15_HandsAndFace'
    def g(q,w):return np.exp(-(q/w)**2)
    def s(a,b,q):
        t=np.clip((q-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    def image(color):
        D=next(n for n in M.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name==color)
        A=np.empty((2048,2048,4),np.float32);assert D.image.size[:]==(2048,2048)
        D.image.pixels.foreach_get(A.ravel())
        return D,A[::-1].copy()
    def pack(n,A,name):
        I=bpy.data.images.new('KGR_R16_'+name,width=2048,height=2048,alpha=True)
        I.colorspace_settings.name=n.image.colorspace_settings.name
        I.pixels.foreach_set(np.clip(A[::-1],0.,1.).astype('f').ravel())
        I.update();I.file_format='PNG';I.pack();n.image=I
        print(I.name,I.packed_file.size)
    cn,A=image('sRGB');nn,N=image('Non-Color')
    Y=slice(296,643);X=slice(169,591)
    y,x=np.mgrid[Y,X];r=np.abs(x-376.3);U=A[Y,X,:3];Q=U.copy()
    band=s(169.,194.,x)*s(591.,563.,x)*s(296.,324.,y)*s(643.,618.,y)
    ori=U@np.array([.2126,.7152,.0722])
    # Rebuild a narrow closed oral contact line by keeping the original
    # natural discoloration and smoothing its heavy diffuse surrounding.
    seam=532.8+.00152*r*r-.56*g(r,13.5)
    y0=(np.rint(seam).astype(int)-Y.start).clip(21,len(U)-26)
    dx=np.clip((x-X.start).astype(int),0,U.shape[1]-1)
    upper=U[y0-8,dx];lower=U[y0+12,dx]
    midpoint=.54*upper+.46*lower
    spread=g(y-seam,4.72)*s(94.,67.,r)
    core=g(y-seam,1.40)*g(r,41.3)
    Q+=(midpoint-Q)*np.maximum(0,.52*spread-.17*core)[...,None]
    # Keep the central edge actual pigment. Lips become restrained sienna,
    # not the broad saturated lipstick contour of the old diffuse.
    lip=g(r-8.0,48.)*g(y-542.8,19.5)
    shade=g(r-26.,34.7)*g(y-553.3,12.1)
    Q+=lip[...,None]*np.array([-.043,-.012,-.008])
    Q+=shade[...,None]*np.array([-.023,-.010,-.004])
    ends=g(r-61.3,14.6)*g(y-539.1,8.2)
    Q+=ends[...,None]*np.clip((.492-ori)*.30,0.,.056)[...,None]*np.array([1.08,.86,.77])
    tight=g(r-49.4,14.9)*g(y-seam,1.12)
    lipshine=g(r-12.3,36.)*g(y-550.8,10.5)*s(.436,.68,ori)
    Q-=tight[...,None]*np.array([.022,.018,.015])
    Q*=1.-(.069*lipshine)[...,None]
    ridge=513.1-2.65*g(r-12.9,7.17)+.0062*r*r
    Q+=g(y-ridge,1.46)[...,None]*g(r-8.,29.)[...,None]*np.array([.005,.003,.002])
    # Skin in reference is matte but warm, particularly beneath the chin.
    chin=g(r-5.0,51.8)*g(y-590.9,21.1)*s(.42,.73,ori)
    Q-=chin[...,None]*np.array([.030,.036,.031])
    warm=g(r-59.,59.)*g(y-567.3,27.5)
    Q+=warm[...,None]*np.array([.004,-.006,-.004])
    g_unshine=g(r,20.7)*g(y-360.8,24.0)
    roots=g(r-25.,16.6)*g(y-344.,21.)
    Q-=g_unshine[...,None]*np.array([.014,.017,.016])
    Q+=roots[...,None]*np.array([.004,-.008,-.007])
    nose=g(r-20.,25.5)*g(y-439.1,18.0)
    Q-=nose[...,None]*np.array([.010,.011,.007])
    # Refine the visible healed slash (thin dark muted red, no fake shine).
    # The inherited outline is the same contact contour as the user's goal.
    t=np.clip((y-399.0)/72.,0.,1.)
    oldx=274.9-48.8*t-8.67*np.sin(t*np.pi*.95)+.91*np.sin(t*15.5)+.29*np.sin(t*32.)
    tint_x=oldx-12.5*s(.39,.96,t)
    depth=s(.015,.13,t)*s(1.0,.77,t)
    xx0=(np.rint(oldx).astype('int')-X.start).clip(12,U.shape[1]-13)
    by=np.arange(U.shape[0])[:,None]
    az=.43*U[by,xx0-9]+.57*U[by,xx0+10]
    oldbrush=.48*depth*g(x-oldx,4.8)*s(.16,.69,t)
    Q+=(az-Q)*oldbrush[...,None]
    d=x-tint_x
    center=depth*g(d-.18,1.48+.35*np.sin(np.pi*t)**.81)
    glow=depth*g(d+1.09,3.25)
    grain=1.+.103*np.sin(x*.86+y*.71)+.046*np.cos(y*2.09-x*.161)
    Q-=center[...,None]*grain[...,None]*np.array([.084,.067,.053])
    Q+=glow[...,None]*np.array([.002,-.011,-.009])
    shine=g(r-101.6,46.9)*g(y-435.0,32.4)*s(.51,.72,ori)*(1.-.68*glow)
    Q*=1.-(.077*shine)[...,None]
    # Preserve existing freckle, fold and lettering across the body atlas.
    A[Y,X,:3]=U+band[...,None]*(Q-U)
    pack(cn,A,'PortraitWithHandsColor')
    rgb=N[Y,X,:3];n=2.*rgb-1.;v=n.copy()
    # Matte down overly steep tangent relief around lip shine and glabella.
    weight=np.clip(.21*spread+.22*chin+.19*g_unshine+.09*nose,0.,.36)*band
    v[:,:,:2]*=(1.-weight)[...,None]
    v/=np.maximum(1e-9,np.linalg.norm(v,axis=2))[:,:,None]
    rgb[:]=rgb+np.clip(4.3*weight,0.,1.)[...,None]*(.5+.5*v-rgb)
    pack(nn,N,'PortraitRelief');M.name='KGR_R16_HandsAndFace'
    bpy.context.view_layer.update()
r16_surface()
