"""R13 softer brow fibers; only existing brow albedo UV band. Live Blender MCP."""
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def R13_fibers():
    eye=bpy.context.scene.objects['Eyebrows']
    m=eye.data.materials[0]
    assert m.name=='KGR_R10_Brows'
    n=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
    assert n.image.size[:]==(256,256)
    A=np.empty((256,256,4),np.float32);n.image.pixels.foreach_get(A.ravel())
    P=A[::-1].copy();p=P[:,:,:3]
    y,x=np.mgrid[:256,:256]
    def g(x,w):return np.exp(-(x/w)**2)
    def s(a,b,d):
        t=np.clip((d-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    # UV rows of brow plate and roots only. The separate lash strip is
    # y=.80–.94 except occasional upper fiber roots; leave all of that exact.
    area=s(27,42,y)*s(104,90,y)*s(0,12,x)*s(255,249,x)
    # Individually spaced short warm fibers cut through the planar black
    # brow footprint; sparse fork highlights instead of filling all black.
    q=x+(.52+.21*np.sin(x*.09))*y+.022*(y-55.)**2+1.7*np.cos(y*.115+x*.039)
    rhythm=.5+.5*np.sin(q*1.64)
    soft=.64+.36*np.sin(x*.164-y*.095)**2
    crest=area*soft*(.016+.045*rhythm**7+.016*g(y-53.,13.)*(.5+.5*np.sin(q*2.21))**4)
    atten=area*(.018*g(x-39.,33.)+.024*g(y-84.,7.8))*(.8+.2*np.sin(q*.7))
    p+=crest[...,None]*np.array([.95,.792,.636]);p-=atten[...,None]*np.array([1.,.81,.66])
    assert np.array_equal(P[104:],A[::-1][104:])
    img=bpy.data.images.new('KGR_R13_BrowFiber',width=256,height=256,alpha=True)
    img.colorspace_settings.name=n.image.colorspace_settings.name
    img.pixels.foreach_set(np.clip(P[::-1],0.,1.).astype('f').ravel());img.update();img.file_format='PNG';img.pack()
    n.image=img;m.name='KGR_R13_BrowFiber'
    bpy.context.view_layer.update()
    print('R13_BROW_E',img.packed_file.size)
R13_fibers()
