"""Cut a sloped, turned shoulder and dye the under-suit inside Blender MCP.

The entire garment stack uses the same smooth field. Carry that offset
through all keys, so the displacement encoded by each key stays intact.
"""
import bpy
import numpy as np
from math import exp,cos,sin,copysign,tau
from mathutils import Vector
assert bpy.context.screen and not bpy.app.background and bpy.types.blendermcp_server.running
yoke=bpy.data.objects['KGR_V4_Three_Panel_Mantle']
assert yoke.data.materials[0].name=='KGR_R15_Mantle'


def s(a,b,x):
    t=min(1.,max(0.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)


def bell(x,w):
    return exp(-(x/w)**2)


def drape():
    m=yoke.data
    basis,*others=m.shape_keys.key_blocks
    assert len(others)==2
    def field(co):
        x,y,z=co*1000.
        a=abs(x)
        sign=copysign(1.,x)
        # Keep the neck, the front lap and cape landing stable. Lift the
        # strip at the lower, lateral crest to turn out its velvet lining.
        lateral=s(139.,236.,a)*s(114.,51.,y)*s(-119.,-18.,y)
        hem=s(1471.,1384.,z)
        flare=hem*lateral
        shoulder=s(155.,188.,a)*s(236.,179.,a)*s(1444.,1491.,z)*bell(y-5.,91.)*s(108.,42.,y)
        crease=bell(y+7.,22.)-.6*bell(y-36.,21.)
        dx=24.*flare-3.*shoulder+1.3*crease*flare
        dz=16.*flare-7.*shoulder-1.8*crease*flare
        dy=(y-18.)*.035*flare
        delta=Vector((sign*dx,dy,dz))*.001
        return delta
    normal=[n.vector.copy() for n in m.corner_normals]
    axes=[Vector(v)*.00001 for v in ((1,0,0),(0,1,0),(0,0,1))]
    transforms={}
    from mathutils import Matrix
    for v in m.vertices:
        delta=field(v.co)
        if delta.length<.00001:
            continue
        JT=Matrix([(2*h+field(v.co+h)-field(v.co-h))/.00002 for h in axes])
        assert JT.determinant()>.30
        transforms[v.index]=JT.inverted()
        for key in [basis]+others:
            key.data[v.index].co+=delta
        v.co=basis.data[v.index].co
    for loop in m.loops:
        if loop.vertex_index in transforms:
            normal[loop.index]=(transforms[loop.vertex_index] @ normal[loop.index]).normalized()
    m.normals_split_custom_set(normal)
    m.update()


def tint():
    m=bpy.data.materials['KGR_R7_InkWool']
    nodes=m.node_tree.nodes
    tex=next(n for n in nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    W,H=tex.image.size
    assert (W,H)==(256,256)
    arr=np.empty((H,W,4),'f')
    tex.image.pixels.foreach_get(arr.ravel())
    y,x=np.mgrid[:H,:W].astype('f')
    u,v=(x+.5)/W,(y+.5)/H
    # Remove the large herringbone contrast from the torso and keep a
    # quiet, directional woven sheen at the raised seams.
    rgb=arr[:,:,:3]
    mid=rgb.mean(axis=(0,1))
    thread=.016*np.cos(tau*64.*(u+v))+.011*np.cos(tau*74.*(u-v))
    thread+=.006*np.sin(tau*14.*u+1.6*np.sin(4.*tau*v))
    rgb[:]=np.array([.827,.852,.907])*(mid+.64*(rgb-mid))+thread[:,:,None]
    I=bpy.data.images.new('KGR_R16_InkedWeft_Tile',W,H,alpha=False,float_buffer=False)
    I.colorspace_settings.name='sRGB'
    I.pixels.foreach_set(np.clip(arr,0.,1.).ravel())
    I.update()
    I.pack()
    tex.image=I
    nodes.active=tex
    bs.inputs['Roughness'].default_value=.854
    bs.inputs['Specular IOR Level'].default_value=.248
    m.name='KGR_R16_InkedWeft'
    # Blender's importer gives the vertex-colored tunic a second graph.
    # Give both views of the original one material the same image and BSDF.
    outfit=bpy.data.objects['K_Outfit.001'].data.materials[0]
    assert outfit.name=='KGR_R7_InkWool.001'
    outfit.name='KGR_R16_InkedWeft.001'
    nodes=outfit.node_tree.nodes
    tex=next(n for n in nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
    tex.image=I
    nodes.active=tex
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.854
    bs.inputs['Specular IOR Level'].default_value=.248
    for i,kind in ((3,'Fold'),(4,'Linen')):
        wrap=bpy.data.objects['K_Wraps'].data.materials[i]
        assert wrap.name=='KGR_R12_'+kind
        assert any(n.type=='TEX_IMAGE' and n.image.name.startswith('KGR_R16_') for n in wrap.node_tree.nodes)
        wrap.name='KGR_R16_'+kind
    seam=bpy.data.materials['KGR_R13_CopperSkein']
    sh=next(n for n in seam.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    sh.inputs['Base Color'].default_value=(.083,.0345,.0208,1.)
    sh.inputs['Roughness'].default_value=.821
    seam.name='KGR_R16_GarnetSkein'


drape()
tint()
bpy.context.view_layer.update()
