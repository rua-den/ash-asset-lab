"""Live hood, fold, neckline and fastening adjustment from the R14 preview.
Mix in Head on the upper returns only, never alter a bone or a clip.
"""
import bpy
import numpy as np
from mathutils import Vector
from math import pi,exp,cos,sin,tau,copysign,sqrt

assert bpy.context.screen and not bpy.app.background and bpy.types.blendermcp_server.running
hood=bpy.data.objects['K_Hood']
collar=bpy.data.objects['K_Collar']
yoke=bpy.data.objects['KGR_V4_Three_Panel_Mantle']
lap=bpy.data.objects['K_MantleLap']
assert hood.data.materials[0].name=='KGR_R13_DarkHood'
assert collar.data.materials[1].name=='KGR_R12_Ecru'


def s(a,b,x):
    t=min(1.,max(0.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)


def bell(x,width):
    return exp(-(x/width)**2)


def fitted_cut():
    # Round the low, projecting corner of the hood and roll its opening
    # forward at cheek height. Keep a quiet zone around both temple pins.
    me=hood.data
    slots={i:p.material_index for p in me.polygons for i in p.vertices}
    before=[v.co.copy() for v in me.vertices]
    for v in me.vertices:
        x,y,z=v.co*1000.
        a=abs(x)
        sign=copysign(1.,x)
        if slots[v.index]==2:
            continue
        # An affine lower lip carries the full stitch strip, its lining
        # and its shadow as one. The transition dies below the temple pins.
        return_depth=max(0.,1633.-z)*s(1442.,1512.,z)*s(117.,24.,y)
        x-=sign*.030*return_depth
        y+=.075*return_depth
        z-=.043*return_depth
        crown=s(1701.,1752.,z)*s(27.,-85.,y)*bell(a,110.)
        t=s(-28.,-128.,y)
        z+=crown*(6.7*bell(y+94.,43.)+2.3*bell(y+50.,44.)-4.*t**3)
        y+=crown*(6.6-1.8*bell(a,31.))
        # Round the back, above the shadow where it falls into the cowl.
        back=s(32.,143.,y)*s(1481.,1569.,z)*s(1780.,1666.,z)
        y+=back*(-6.*bell(x,60.)+3.1*cos(.068*x+.016*z))
        x+=sign*back*2.2*bell(z-1575.,47.)*s(45.,109.,a)
        v.co=Vector((x,y,z))*.001
    # Preserve the tiny thread islands' own corners if a gradient
    # would stretch them more than the textile.
    links=[set() for v in me.vertices]
    danger=set()
    for p in me.polygons:
        if p.material_index!=3:
            continue
        i,j,k=p.vertices
        for v in (i,j,k):
            links[v].update((i,j,k))
        a,b,c=before[i],before[j],before[k]
        d,e,f=(me.vertices[q].co for q in (i,j,k))
        n=(b-a).cross(c-a)
        if n.length>1.e-12 and ((e-d).cross(f-d).dot(n)<.62*n.length_squared or
                                  (e-d).cross(f-d).length>1.85*n.length):
            danger.add(i)
    while danger:
        group={min(danger)}
        edges=set(group)
        while edges:
            edges={j for i in edges for j in links[i]}-group
            group.update(edges)
        danger.difference_update(group)
        d=sum((me.vertices[i].co-before[i] for i in sorted(group)),Vector())/len(group)
        for i in group:
            me.vertices[i].co=before[i]+d
    me.update()


def rolled_return():
    me=collar.data
    slots={i:p.material_index for p in me.polygons for i in p.vertices}
    lip={i for p in [p for p in me.polygons if p.material_index==0][3300:] for i in p.vertices}
    head=collar.vertex_groups['Head']
    count=0
    for v in me.vertices:
        slot=slots[v.index]
        x,y,z=v.co*1000.
        a=abs(x);sign=copysign(1.,x)
        f=s(14.,-93.,y)
        influence=0.
        if slot==1:
            # Let the linen stand high enough to meet the two rolled hems.
            turn=s(1470.,1519.,z)
            z+=turn*(6.5+3.1*bell(a-48.,36.))-.85*f*bell(a,17.)*turn
            y-=3.*f*turn+.74*bell(z-1490.,19.)*f*cos(x*.18)
            x+=turn*1.8*sign*s(18.,56.,a)
            influence=.78*s(1465.,1527.,z)
        elif slot==0:
            lift=1.2*s(1448.,1507.,z)*f
            edge=s(11.,66.,a)
            x+=sign*edge*f*(5.3*bell(z-1477.,48.)+1.2*bell(z-1530.,30.))
            z+=lift+3.7*s(12.,-65.,y)*s(1399.,1442.,z)*s(1534.,1498.,z)*bell(a-119.,26.)
            y-=f*(.96+3.1*bell(z-1469.-.18*(a-61.),12.)-2.6*bell(z-1480.-.24*(a-61.),9.))*edge
            nape=s(96.,185.,y)
            z+=nape*3.8*bell(a,55.)
            if v.index not in lip:
                influence=.80*s(1460.,1534.,z)*s(214.,91.,y)
        elif slot>=2:
            # The front crossbar and both rosettes move together.
            forward=s(-103.,-128.,y)*s(1420.,1445.,z)
            x+=sign*forward*(5.55*s(.0,33.,a)+.040*(a-53.)*s(31.,41.,a))
            y-=forward*(2.1-.82*bell(a,29.))
            z-=forward*1.4
        if influence>.001:
            old={g.group:g.weight for g in v.groups if g.weight}
            if len(old)<4 and head.index not in old:
                for j,w in old.items():
                    collar.vertex_groups[j].add([v.index],w*(1.-influence),'REPLACE')
                head.add([v.index],influence,'REPLACE')
                count+=1
        v.co=Vector((x,y,z))*.001
    me.update()
    print('RETURN_BIAS',count)


def pigment(obj,idx,label,kind):
    material=obj.data.materials[idx]
    tree=material.node_tree
    sh=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    base=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
    old=base.image
    W,H=old.size
    arr=np.empty((H,W,4),'f')
    old.pixels.foreach_get(arr.ravel())
    y,x=np.mgrid[:H,:W].astype('f')
    u,v=(x+.5)/W,(y+.5)/H
    rgb=arr[:,:,:3]
    def gaussian(t,w):
        return np.exp(-(t/w)**2)
    if kind=='wool':
        center=u-.7798
        edge=np.clip((abs(center)-.003)/.102,0.,1.)
        edge=edge*edge*(3.-2.*edge)
        # A line of slanted stitches across the broader rolled border.
        offset=v-(.335-.049*edge+.00135*np.sin(21.*tau*u))
        oldline=v-.279+.0013*np.sin(tau*4.*u)
        corridor=(u>.563)&(u<.993)&(v>.201)&(v<.692)
        dash=(u*128.+v*.1)%1.-.5
        lozenge=np.clip((.412-abs(dash))*7.,0.,1.)
        shine=gaussian(offset+.0038*dash,.00242)*lozenge
        dark=gaussian(offset,.0084)
        raised=gaussian(offset-.0065,.0037)
        roll=gaussian(v-.231,.0075)
        shade=1.02-.40*dark+.29*raised+.26*roll-.27*gaussian(oldline,.0055)
        rgb[corridor]*=(shade[corridor,None]*np.array([.98,1.01,.92],'f'))
        rgb[corridor]+=shine[corridor,None]*np.array([.463,.315,.162],'f')
        sh.inputs['Specular IOR Level'].default_value=.159
        next(n for n in tree.nodes if n.type=='NORMAL_MAP').inputs['Strength'].default_value=.236
    elif kind=='linen':
        rgb*=np.array([.847,.86,.90])
        rgb*=1.-.24*gaussian(u-.5,.025)[:,:,None]
    elif kind=='brass':
        rgb*=np.array([.816,.792,.758])
        sh.inputs['Roughness'].default_value=.50
        sh.inputs['Metallic'].default_value=.61
    elif kind=='red':
        rgb*=np.array([.773,.811,.888])
        sh.inputs['Specular IOR Level'].default_value=.176
        next(n for n in tree.nodes if n.type=='NORMAL_MAP').inputs['Strength'].default_value=.314
    I=bpy.data.images.new('KGR_R15_'+label+'Cloth',W,H,alpha=False,float_buffer=False)
    I.colorspace_settings.name='sRGB'
    I.pixels.foreach_set(np.clip(arr,0.,1.).ravel())
    I.update()
    I.pack()
    base.image=I
    tree.nodes.active=base
    material.name='KGR_R15_'+label


fitted_cut()
rolled_return()
pigment(hood,0,'Arc','wool')
pigment(collar,0,'Return','red')
pigment(collar,1,'Stone','linen')
pigment(collar,3,'Rosette','brass')
pigment(lap,0,'Port','red')
pigment(yoke,0,'Mantle','red')
bpy.context.view_layer.update()
