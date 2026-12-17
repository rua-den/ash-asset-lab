"""Taper and woven shading for the V1.2 hood. Live Blender MCP only."""
import bpy
import numpy as np
from math import exp, cos, sin, tau, copysign, hypot
from mathutils import Vector

assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
hood=bpy.data.objects['K_Hood'].data
yoke=bpy.data.objects['KGR_V4_Three_Panel_Mantle'].data
lap=bpy.data.objects['K_MantleLap'].data
collar=bpy.data.objects['K_Collar'].data
assert hood.materials[0].name=='KGR_R10_Hood'
assert len(yoke.shape_keys.key_blocks)==3


def smooth(a,b,k):
    v=max(0.,min(1.,(k-a)/(b-a)))
    return v*v*(3.-2.*v)


def peak(x,w):
    return exp(-(x/w)**2)


def open_hood():
    # Move only the outer corner, not the inner hair line or temple hardware.
    before=[v.co.copy() for v in hood.vertices]
    parts={i:f.material_index for f in hood.polygons for i in f.vertices}
    for i,v in enumerate(hood.vertices):
        if parts[i]==2:
            continue
        x,y,z=v.co*1000.
        a=abs(x)
        sign=copysign(1.,x)
        forward=smooth(147.,-29.,y)
        safe=smooth(105.,139.,a)
        cheek=peak(z-1557.,34.)*safe*forward
        lip=forward*smooth(1422.,1524.,z)*smooth(1612.,1569.,z)*smooth(87.,134.,a)
        x-=sign*(6.2*cheek+1.20*lip)
        y+=5.80*cheek-1.70*lip
        z-=4.35*cheek+2.20*lip
        # Lift and soften the peak. Crown shading should point back toward the nape.
        rise=smooth(1702.,1762.,z)
        brim=rise*smooth(12.,-123.,y)
        y+=brim*(4.1+1.6*peak(a,33.))
        z+=brim*(3.64*peak(a,68.)+1.56)
        soft=rise*peak(y-22.,102.)
        z-=soft*(3.95+1.62*cos(.045*x))
        z+=.82*rise*peak(y+50.,28.)*cos(.14*x+.029*y)
        v.co=Vector((x,y,z))*.001
        if hypot(y+30.,z-1653.)<38. and a>92.:
            v.co=before[i]
    # Carry a tiny seam island by its average offset only if the local
    # gradients would buckle the thread itself.
    links={v.index:set() for v in hood.vertices}
    danger=set()
    for f in hood.polygons:
        if f.material_index!=3:
            continue
        i,j,k=f.vertices
        for v in (i,j,k):
            links[v].update((i,j,k))
        a,b,c=before[i],before[j],before[k]
        d,e,f=(hood.vertices[q].co for q in (i,j,k))
        n=(b-a).cross(c-a)
        if n.length>1.e-12 and ((e-d).cross(f-d).dot(n)<.58*n.length_squared or
                                  (e-d).cross(f-d).length>2.2*n.length):
            danger.add(i)
    while danger:
        group={min(danger)}
        edges=set(group)
        while edges:
            edges={j for i in edges for j in links[i]}-group
            group.update(edges)
        danger.difference_update(group)
        d=sum((hood.vertices[i].co-before[i] for i in sorted(group)),Vector())/len(group)
        for i in group:
            hood.vertices[i].co=before[i]+d
    # Set both existing embossed studs into the fold at the temple, oriented
    # forward so that the cup is legible in front and three-quarter views.
    from mathutils.bvhtree import BVHTree
    tri=[p.vertices[:] for p in hood.polygons if p.material_index==0]
    outer=BVHTree.FromPolygons([v.co*1000. for v in hood.vertices],tri,all_triangles=True)
    for sign,center in ((1,(113.04,-20.38,1659.54)),(-1,(-111.09,-17.80,1651.56))):
        inds=[v.index for v in hood.vertices if parts[v.index]==2 and v.co.x*sign>0]
        normal=Vector((.93246,-.34222,-.11580) if sign>0 else (-.93419,-.34656,-.08475))
        for i in inds:
            v=hood.vertices[i]
            d=v.co*1000.-Vector(center)
            y,z=-28.2+d.y*1.126,1664.5+d.z*1.126
            root=outer.ray_cast(Vector((200.*sign,y,z)),Vector((-sign,0.,0.)),200.)[0]
            assert root is not None
            bead=3.81+1.38*d.dot(normal)+.68*peak(d.length-13.9,1.07)
            v.co=Vector((root.x+bead*sign,y,z))*.001
    hood.update()


def inlay_backs():
    # Seat a shallow, rolled bronze backing below the two openwork rosettes.
    # The shoulder emerges from the actual outside of the hood. It follows
    # the same Head rigid assignment as the existing pin and reuses its atlas.
    import bmesh
    from mathutils.bvhtree import BVHTree
    tri=[p.vertices[:] for p in hood.polygons if p.material_index==0]
    outer=BVHTree.FromPolygons([v.co*1000. for v in hood.vertices],tri,all_triangles=True)
    bm=bmesh.new()
    bm.from_mesh(hood)
    surf=bm.loops.layers.uv.active
    weights=bm.verts.layers.deform.verify()
    head=bpy.data.objects['K_Hood'].vertex_groups['Head'].index
    count=24
    for side in (1,-1):
        def vertex(rho,t,depth):
            u,v=cos(t)*rho,sin(t)*rho
            u*=13.6 if side>0 else 12.72
            v*=20.35 if side>0 else 19.85
            sy,cy=(.565,.825) if side>0 else (.512,.859)
            y=-28.2+cy*u-sy*v
            z=1664.5+sy*u+cy*v
            r=outer.ray_cast(Vector((200.*side,y,z)),Vector((-side,0.,0.)),200.)[0]
            assert r is not None,(side,y,z)
            q=bm.verts.new(Vector((r.x+depth*side,y,z))*.001)
            q[weights][head]=1.
            return q,(.5+.018*u,.5+.018*v)
        def face(*corners):
            row=corners if side>0 else corners[::-1]
            f=bm.faces.new([k for k,_ in row])
            f.smooth=True
            f.material_index=2
            for loop,(_,coord) in zip(f.loops,row):
                loop[surf].uv=coord
        loops=[]
        for radius,depth in ((1.005,-.75),(.998,.57),(.92,2.99),(.86,3.26),(.795,2.66),(.335,2.78)):
            loops.append([vertex(radius,tau*j/count,depth) for j in range(count)])
        for outer_ring,inner_ring in zip(loops,loops[1:]):
            for j in range(count):
                a,b,c,d=outer_ring[j-1],outer_ring[j],inner_ring[j],inner_ring[j-1]
                face(a,b,c)
                face(a,c,d)
        center=vertex(0.,0.,2.84)
        for j in range(count):
            face(loops[-1][j-1],loops[-1][j],center)
    bm.normal_update()
    bm.to_mesh(hood)
    bm.free()
    hood.update()


def matte_studs():
    # Independent metal on the side embellishments. The front clasp keeps
    # the brighter, earlier alloy and its original woven texture.
    m=hood.materials[2].copy()
    assert m.name.startswith('KGR_R10_Boss')
    m.name='KGR_R13_AgedStud'
    hood.materials[2]=m
    base=next(k for k in m.node_tree.nodes if k.type=='TEX_IMAGE')
    bsdf=next(k for k in m.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value=.60
    bsdf.inputs['Metallic'].default_value=.54
    bsdf.inputs['Specular IOR Level'].default_value=.31
    W,H=base.image.size
    old=np.empty((H,W,4),'f')
    base.image.pixels.foreach_get(old.ravel())
    y,x=np.mgrid[0:H,0:W].astype('f')
    u,v=(x+.5)/W,(y+.5)/H
    radius=np.hypot((u-.5)/.24,(v-.5)/.36)
    band=np.clip((radius-.53)*4.,0.,1.)
    body=(.65+.28*band+.050*np.cos(x*.46+y*.311))
    old[:,:,:3]*=body[:,:,None]*np.array((.90,.93,.99),'f')
    img=bpy.data.images.new('KGR_R13_Oxide',W,H,alpha=False,float_buffer=False)
    img.colorspace_settings.name='sRGB'
    img.pixels.foreach_set(np.clip(old,0.,1.).ravel())
    img.update()
    img.pack()
    base.image=img
    m.node_tree.nodes.active=base


def normal_tile(me,label,w,h,strength):
    mat=me.materials[0]
    tree=mat.node_tree
    nodes=tree.nodes
    bsdf=next(k for k in nodes if k.type=='BSDF_PRINCIPLED')
    base=next(k for k in nodes if k.type=='TEX_IMAGE' and k.image.colorspace_settings.name=='sRGB')
    assert not bsdf.inputs['Normal'].is_linked
    mat.name='KGR_R13_'+label
    bsdf.inputs['Specular IOR Level'].default_value=.186 if me==hood else .226
    bsdf.inputs['Roughness'].default_value=.924 if me==hood else .875
    # Continuous periodic weave, alternating handedness along each broken rib.
    # Use a single tiled normal atlas per distinct textile scale.
    H,W=96,96
    y,x=np.mgrid[:H,:W].astype('f')
    u,v=(x+.5)/W,(y+.5)/H
    warp=u+.0022*np.sin(tau*(v*2.+5.*u))+.004*np.sin(tau*v)
    weft=v+.0022*np.cos(tau*(u*3.-v))+.0036*np.sin(tau*(3.*u+2.*v))
    saw=np.arcsin(.976*np.sin(tau*3.*warp))/tau/3.
    thread=9.*(weft+.92*saw)
    yarn=.53*np.cos(tau*thread)+.27*np.sin(tau*(warp*14.+.17*np.cos(tau*thread)))
    yarn+=.21*np.cos(tau*weft*22.)+.15*np.cos(tau*(21.*warp+4.*weft))
    yarn+=np.random.default_rng(732).standard_normal(yarn.shape,dtype='f')*.13
    a=np.roll(yarn,1,axis=1)-np.roll(yarn,-1,axis=1)
    b=np.roll(yarn,1,axis=0)-np.roll(yarn,-1,axis=0)
    n=np.stack((a,b,np.ones_like(a)),axis=2)
    n*=1./np.sqrt((n*n).sum(axis=2))[...,None]
    arr=np.ones((H,W,4),'f')
    arr[:,:,:3]=.5+.5*n
    tex=bpy.data.images.new('KGR_R13_'+label+'Twill',w,h,alpha=False,float_buffer=False)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set(np.tile(arr,(h//H,w//W,1)).ravel())
    tex.update()
    tex.pack()
    image=nodes.new('ShaderNodeTexImage')
    image.location=(-920,-430)
    image.image=tex
    normal=nodes.new('ShaderNodeNormalMap')
    normal.location=(-620,-400)
    normal.inputs['Strength'].default_value=strength
    tree.links.new(image.outputs['Color'],normal.inputs['Color'])
    tree.links.new(normal.outputs['Normal'],bsdf.inputs['Normal'])
    nodes.active=base
    print('TWILL',mat.name,tex.packed_file.size)
    return base


def dye(tex):
    old=tex.image
    W,H=old.size
    arr=np.empty((H,W,4),'f')
    old.pixels.foreach_get(arr.ravel())
    yd,xd=np.mgrid[:H,:W].astype('f')
    u,v=(xd+.5)/W,(yd+.5)/H
    active=((u>.562)&(u<.993)&(v>.206)&(v<.676))
    def wave(q):
        return np.sin(q*tau)
    def g(x,w):
        return np.exp(-(x/w)**2)
    # A mellow wine-dyed crown, shadowed at the return. A rolled crown line
    # sits above the piping, more than one projected pixel wide at portrait size.
    rim=v-.279+.0013*wave(4.*u)
    center=(u-.7795)+.00083*wave(3.*v)
    tr=u*108.%1.-.5
    near=np.clip((.422-np.abs(tr))*9.,0.,1.)
    nap=.047*wave(51.*u+2.*v)+.049*wave(38.*v+1.2*wave(19.*u))
    dash=g(rim+.0020*tr,.00180)*near
    weave=.073*wave(137.*u+112.*v)+.063*wave(145.*v-154.*u+.31*wave(17.*v))
    factor=.694+nap+weave-.53*g(rim,.0071)+.35*g(rim-.0046,.0021)-.15*g(center,.004)
    rgb=arr[:,:,:3]
    rgb[active]*=factor[active,None]*np.asarray((.96,1.04,1.33),dtype="f")
    rgb[active]+=dash[active,None]*np.asarray((.59,.387,.24),'f')
    rgb[active]+=np.clip((weave[active,None]-.07)*.24,0.,.17)*np.asarray((.74,.47,.46),'f')
    image=bpy.data.images.new('KGR_R13_DyedWool',W,H,alpha=False,float_buffer=False)
    image.colorspace_settings.name='sRGB'
    image.pixels.foreach_set(np.clip(arr,0.,1.).ravel())
    image.update()
    image.pack()
    tex.image=image


open_hood()
inlay_backs()
matte_studs()
dye(normal_tile(hood,'DarkHood',960,960,.37))
normal_tile(collar,'Turned',672,288,.43)
normal_tile(yoke,'Shoulder',768,384,.45)
normal_tile(lap,'Lap',480,288,.43)
bpy.context.view_layer.update()
