"""Warm the existing exposed finger skin on the live model in Blender MCP.
Keep the current head atlas, handedness, UVs, supple finger weights and all motion.
"""
import bpy
import numpy as np

assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running


def hand_tint():
    layer=bpy.data.objects['Superhero_Female'].data
    mat=layer.materials[0]
    assert len(layer.vertices)==5893 and len(layer.polygons)==10470
    assert mat.name.startswith(('KGR_R14_', 'KGR_R12_Portrait'))
    nodes=mat.node_tree.nodes
    base=next(n for n in nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
    old=base.image
    W,H=old.size
    assert (W,H)==(2048,2048)
    tex=np.empty((H,W,4),dtype=np.float32)
    old.pixels.foreach_get(tex.ravel())
    P=np.array([tuple(v.co) for v in layer.vertices])*1000.
    normals=np.array([tuple(n.vector) for n in layer.corner_normals])
    uv=np.array([tuple(q.uv) for q in layer.uv_layers.active.data])*[W,H]-.5
    # Rasterize the existing UV triangles, not a new XY projection. Pad only
    # the hand islands out by four texels; the portrait is explicitly excluded.
    mask=np.zeros((H,W),bool)
    held=np.zeros_like(mask)
    points=np.zeros((H,W,6),'f')
    for f in layer.polygons:
        q=P[list(f.vertices)]
        hand=abs(q[:,0]).min()>580.
        inds=list(f.loop_indices)
        a,b,c=uv[inds]
        lo,hi=uv[inds].min(0),uv[inds].max(0)
        x0,y0=np.maximum(0,np.ceil(lo).astype(int))
        x1,y1=np.minimum([W,H],np.floor(hi).astype(int)+1)
        if x0>=x1 or y0>=y1:
            continue
        if not hand:
            held[y0:y1,x0:x1]=True
            continue
        m=np.stack((b-a,c-a),axis=1)
        if abs(np.linalg.det(m))<.00001:
            continue
        y,x=np.mgrid[y0:y1,x0:x1]
        coord=(np.stack((x,y),axis=-1)-a)@np.linalg.inv(m).T
        weights=np.concatenate(((1.-coord.sum(axis=2))[...,None],coord),axis=2)
        interior=np.all(weights>=-1.e-5,axis=2)
        xx=x[interior]
        yy=y[interior]
        if not len(xx):
            continue
        mask[yy,xx]=True
        points[yy,xx]=weights[interior]@np.concatenate((q,normals[inds]),axis=1)
    used=mask&~held
    for z in range(4):
        rare=used.copy()
        for axis,s in [(0,1),(0,-1),(1,1),(1,-1)]:
            extra=np.roll(used,s,axis)&~rare&~held
            y,x=np.where(extra)
            points[y,x]=points[y-(s if axis==0 else 0), x-(s if axis==1 else 0)]
            rare|=extra
        used=rare
    assert not used[H-648:H-270,80:675].any()
    P=points[used]
    x=np.abs(P[:,0]);y,z=P[:,1],P[:,2];n=P[:,3:]
    dorsal=n[:,2]
    def smooth(a,b,x):
        w=np.clip((x-a)/(b-a),0.,1.)
        return w*w*(3.-2.*w)
    def peak(x,w):
        return np.exp(-(x/w)**2)
    thumb=(y<10.5)&(x<732.)&(z<1408.)
    # A subtle return of warmth at the gloved edge, two joint bands, and
    # flushed finger pads. Preserve the original specular/normal maps.
    f=np.where(y<31.4,0,np.where(y<53.6,1,np.where(y<74.4,2,3)))
    j1=np.array((759.,765.,756.,745.))[f]
    j2=np.array((785.,795.,781.,768.))[f]
    tip=np.array((810.,827.3,815.8,796.5))[f]
    yy=np.array((20.4,43.4,65.3,86.1))[f]
    mid=(y-yy)/8.5
    along=x+.86*np.sin(mid*1.65)
    bound=np.array((740.,741.,740.,728.))[f]
    d=along-bound
    j=along-j1
    k=along-j2
    end=along-tip
    top=smooth(-.1,.87,dorsal)
    nail=peak(np.maximum(0.,abs(mid)-.39),.21)*smooth(-15.2,-13.3,end)*smooth(.5,-2.,end)*top
    cut=peak(end+14.43+mid**2*1.85,.67)*peak(mid,.72)*top
    d=np.where(thumb,.83*(x-681.)-.49*(z-1387.),d)
    j=np.where(thumb,d-15.,j)
    k=np.where(thumb,d-31.,k)
    end=np.where(thumb,d-48.,end)
    nail=np.where(thumb,0.,nail)
    cut=np.where(thumb,0.,cut)
    hue=(.57*peak(j,7.)+.38*peak(k,5.5)+.62*peak(end+5.,10.))
    edge=smooth(610.,652.,x)*np.where(thumb,smooth(-10.,4.,d),smooth(-16.,-2.,d))
    occlusion=.16*peak(d+1.,6.)+.058*peak(d-4.,4.)+.043*smooth(.4,1.,abs(n[:,1]))
    def crease(a):
        return .07*peak(a,.76)+.043*peak(a-2.,.68)-.039*peak(a+.98,.68)
    wrinkles=(crease(j)+.76*crease(k))*(1.-.37*top)
    grain=.0085*np.sin(y*2.84+z*.29+x*1.754)+.0085*np.cos(z*1.383+x*3.59)
    pigment=np.array((.894,.804,.757),dtype='f')+hue[:,None]*[.037,-.043,-.047]
    pigment+=nail[:,None]*[.043,.029,.017]
    pigment*=np.clip(1.-occlusion-wrinkles-.115*cut+grain,.51,1.16)[:,None]
    factor=1.+edge[:,None]*(pigment-1.)
    select=tex[used]
    select[:,:3]*=factor
    tex[used]=select
    img=bpy.data.images.new('KGR_R14_HandsAndPortrait',W,H,alpha=False,float_buffer=False)
    img.colorspace_settings.name='sRGB'
    img.pixels.foreach_set(np.clip(tex,0,1).ravel())
    img.update()
    img.pack()
    base.image=img
    nodes.active=base
    mat.name='KGR_R14_HandsAndFace'
    bpy.context.view_layer.update()
    print('HAND_TINT',mask.sum(),used.sum(),int((edge>.1).sum()),img.packed_file.size)


hand_tint()
