"""Kagari R8 collar, hand-rolled hems, hood and clasps. Live Blender MCP only.

Use a clean R7 scene with its armature at rest. This pass never writes to disk
outside Blender data or touches armature actions, face, hand or cape meshes.
"""
import bpy
import bmesh
import math
from mathutils import Vector
from math import pi, sin, cos, exp, sqrt, copysign
import numpy as np


def refit():
    assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
    hood, collar, lap, yoke = (bpy.data.objects[n].data for n in
        ('K_Hood', 'K_Collar', 'K_MantleLap', 'KGR_V4_Three_Panel_Mantle'))
    assert len(hood.vertices) == 14031 and len(collar.vertices) == 6684
    assert len(yoke.shape_keys.key_blocks) == 3

    def ease(a,b,t):
        v = min(1., max(0., (t-a)/(b-a)))
        return v*v*(3.-2.*v)

    def blob(k): return exp(-k*k)
    def lerp(a,b,k): return a+(b-a)*k
    def slots(me):
        mats={}
        for p in me.polygons:
            for i in p.vertices: mats[i]=p.material_index
        return mats

    def fill(m, rgb, roughness=None):
        shader=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value=(*rgb,1.)
        m.diffuse_color=(*rgb,1.)
        if roughness is not None: shader.inputs['Roughness'].default_value=roughness

    # Under-hood darkness in both material preview and textured studio.
    fill(hood.materials[1],(.024,.0059,.0061),.97)
    fill(hood.materials[3],(.081,.017,.020),.84)

    def dye(mesh,slot,kind):
        m=mesh.materials[slot]
        tex=next(x for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.image.colorspace_settings.name=='sRGB')
        old=tex.image
        nx,ny=old.size
        px=np.empty(nx*ny*4,dtype='f')
        old.pixels.foreach_get(px)
        src=px.reshape((ny,nx,4));rgb=src[:,:,:3].copy()
        y,x=np.mgrid[0:ny,0:nx]
        u=(x+.5)/nx; v=(y+.5)/ny
        def band(dist,hw,amplitude):
            rgb[:]*=1.+(amplitude*np.exp(-(dist/hw)**2))[:,:,None]
        def stitch(a,b,number,hw,bright=(.75,.47,.29)):
            phase=((a*number)%1.)-.5
            alpha=np.clip((.39-np.abs(phase))/.08,0,1)*np.exp(-((b+.002*phase)/hw)**2)
            rgb[:]+=(np.array(bright)-rgb)*alpha[:,:,None]*.77
        # Raised-warp texture follows the source UV field.
        if kind=='hood':
            # Linen pressure seam, little diagonal dimples, darker nap.
            band(v-.242,.009,-.18);band(v-.234,.003,.15)
            band(v-.261,.003,.23);band(v-.264,.0018,-.33)
            stitch(u,v-.273,104,.0021)
            stitch(u,v-.238,135,.0013,(.55,.236,.176))
            band(np.abs(u-.7795)-.005,.0015,-.11)
            rgb*=np.array([.92,.94,.84])
            weave=.037*np.sin(365.*u+16.*v)+.034*np.cos(97.*u+8.*np.sin(11.*v))
            rgb*=1.+weave[:,:,None]
        elif kind=='linen':
            # Pleats, darker braid and a twin blind stitch around the face opening.
            at=v+.032*np.cos(41.*u+v*2.1)+.025*np.cos(16.*u-.4+v*7.)
            for k in (.13,.35,.55,.73,.84):
                band(at-k,.036,-.18);band(at-k-.043,.027,.12)
            band(v-.911,.011,-.30);band(v-.93,.010,.23)
            band(np.abs(u-.5)-.009,.0024,.17)
            band(np.abs(u-.5)-.012,.0024,-.34)
            stitch(v,np.abs(u-.5)-.005,23,.0018,(.52,.382,.25))
            stitch(u,v-.887,91,.006,(.56,.45,.36))
            rgb*=np.array([1.035,1.01,.991])
        elif kind=='cowl':
            for v0 in (.297,.612,.925):
                at=v-v0+.022*np.cos(27.*u+v*3.)
                band(at,.033,-.25);band(at+.058,.029,.12)
            rgb*=np.array([.93,.855,.84])
            rgb*=(.96+.094*np.cos(48.*u+4.*np.sin(v*7.)))[:,:,None]
            # A direction-dependent chevron over the cowl panels.
            rib=.051*np.cos(302.*u+65.*np.sin(3.*v))+.032*np.sin(764.*u+52.*v)
            rgb*=1.+rib[:,:,None]
            stitch(u,v-.969,131,.0056,(.49,.241,.147))
        elif kind=='yoke':
            # Local broad shoulder lips; stay inside the present mapped UV islands.
            band(v-.890,.009,-.22);band(v-.866,.014,.12)
            band(v-.955,.018,-.19);band(v-.975,.01,.17)
            stitch(u,v-.911,128,.0054)
            rgb*=(.95+.014*np.cos(27.*u)+.02*np.sin(28.*u+v*16.))[:,:,None]
        elif kind=='lap':
            band(v-.77,.014,-.3);band(v-.797,.011,.18)
            band(v-.91,.012,-.34);band(v-.932,.009,.15)
            stitch(u,v-.837,42,.0088)
            stitch(u,v-.79,43,.0047,(.56,.27,.19))
            b=(1.-v)-.26-.43*(u-.64)
            band(b,.046,-.16);band(b-.05,.07,.08)
        elif kind=='brass':
            # Patinated metal on the outward bevel, lighter pin incisions.
            rgb*=np.array([.84,.79,.74])
        src[:,:,:3]=np.clip(rgb,0,1)
        image=bpy.data.images.new('KGR_R8_'+kind,nx,ny,alpha=False)
        image.colorspace_settings.name='sRGB'
        image.pixels.foreach_set(src.ravel()); image.update()
        image.file_format='PNG'; image.pack(); tex.image=image

    dye(hood,0,'hood');dye(collar,1,'linen');dye(collar,0,'cowl')
    dye(yoke,0,'yoke');dye(lap,0,'lap');dye(collar,3,'brass')

    # Pull side opening slightly forward and lower the tip under the jaw.
    # Same field on the outer cloth, edge binding, stitches and lining.
    h=slots(hood)
    for v in hood.vertices:
        x,y,z=v.co*1000.; s=copysign(1.,x); a=abs(x)
        side=ease(54.,121.,a)
        if h[v.index]==2:
            x+=s*1.45
            v.co=Vector((x,y,z))*.001
            continue
        cuff=side*blob((z-1561.)/42.)*(1.-ease(20.,95.,y))
        base=side*blob((z-1551.-.25*y)/37.)
        crown=ease(1700.,1771.,z)
        rear=ease(79.,148.,y)
        # Keep the motion clearance envelope of the successful R7 shell.
        x+=s*(cuff*9.7+1.25*side*blob((z-1611.)/53.))
        y-=cuff*16.
        z-=cuff*1.8+4.7*(1.-ease(1518.,1563.,z))*side*(1.-ease(40.,79.,y))
        y+=base*(4.5*sin(.135*z-.077*y+1.7*s))
        # Crease rooted behind the temple pin. Shallow bias under the crown.
        x+=s*side*(1.-crown)*ease(-48.,27.,y)*(
            3.2*blob((z-1611.-.30*y)/18.)-1.6*blob((z-1627.-.3*y)/7.))
        z+=crown*(1.34*sin(.15*x+.037*y)+2.4*cos(.071*x-.038*y))
        y+=rear*(1.-crown)*(4.2*sin(.092*x+.029*z)+2.5*cos(.11*z-.07*x))
        v.co=Vector((x,y,z))*.001
    hood.update()

    # Return the three rolls under the scarf instead of leaving the last
    # ring hanging in space. Creases break the uniform spacing at the nape.
    cm=slots(collar)
    for v in collar.vertices:
        x,y,z=v.co*1000.; s=copysign(1.,x); a=abs(x)
        idx=cm[v.index]
        if idx==0:
            rear=ease(83.,197.,y)
            front=1.-ease(-110.,-14.,y)
            f=front*ease(1465.,1518.,z)*(1.-ease(59.,97.,a))
            x-=s*f*12.3
            y+=f*13.
            z+=f*2.5
            inner=blob((a-91.)/24.)*blob((y+26.)/39.)
            z+=inner*ease(1489.,1510.,z)*6.
            x+=s*inner*6.
            z+=ease(102.,143.,a)*ease(-88.,0.,y)*(1.-ease(0.,89.,y))*(2.+4.*cos(.084*z+.083*y))
            z+=rear*(3.8*sin(.064*x+.062*z)+1.72*cos(.131*x-.019*z))
            y+=rear*(4.7*cos(.051*x+.028*z)+1.4*sin(.16*x+.12*z))
            x+=rear*2.5*cos(.09*z+.018*x)
            z+=front*ease(44.,106.,a)*(2.8*sin(.079*x+z*.045)-4.2*blob((z-1484.)/11.))
            y-=front*(3.2*cos(.05*x+.078*z)+2.)*ease(54.,100.,a)
        if idx==1:
            front=ease(14.,-63.,y)
            z+=front*(2.7*sin(.091*x+.025*z)+3.9*blob((x+34.)/20.)-2.1*blob((x-26.)/14.))
            y+=front*(3.4*cos(.23*z+.045*x)-2.6*cos(.14*z-.045*x))
            x*=1.+.05*(1.-ease(1519.,1535.,z))
            # Let the high back lip end below the nape, without trimming the
            # visible pleats or introducing an angular cut under the jaw.
            back=ease(-37.,21.,y)
            side=ease(23.,51.,a)*ease(-40.,-8.,y)
            lift=ease(1467.,1547.,z)
            z-=lift*(22.7*back+11.3*side)
            x*=1.-.063*side*lift
            y-=10.5*lift*back
        v.co=Vector((x,y,z))*.001
    collar.update()

    # Work a turn into the front sash and a softer fitted line into the capelet.
    for v in lap.vertices:
        x,y,z=v.co*1000.
        edge=1.-ease(1395.,1464.,z)
        x+=ease(22.,62.,x)*(3.6-5.2*edge)
        z+=edge*(3.4*cos(.045*x+.22)+3.3*blob((x+47.)/42.))
        y+=edge*(2.8*sin(.086*x+.024*z)-3.9*blob((x+32.)/22.))
        v.co=Vector((x,y,z))*.001
    lap.update()

    keys=yoke.shape_keys.key_blocks
    for i,v in enumerate(yoke.vertices):
        x,y,z=v.co*1000.
        front=ease(-32.,-127.,y)
        side=ease(105.,219.,abs(x))
        rear=ease(88.,200.,y)
        edge=ease(1490.,1378.,z)
        dx=copysign(1.,x)*side*edge*(2.8*cos(.075*y+.016*x)+4.)
        dy=side*4.*sin(.038*x+.011*z)*edge
        dy+=rear*(1.5*sin(.091*x+.02*z)-1.1*cos(.077*x-.061*z)+4.4*side+9.5*blob((x+84.)/54.))
        dz=edge*(rear*(3.6*cos(.062*x+.07*z)-5.*blob((x-8.)/46.))-
                 side*7.-front*4.)
        delta=Vector((dx,dy,dz))*.001
        rest=keys[0].data[i].co.copy()
        for key in keys:key.data[i].co+=delta
        v.co=rest+delta
    yoke.update()

    # Two braided leather edges, a central pull and five aged stud centres.
    obj=bpy.data.objects['K_Collar']
    bm=bmesh.new()
    bm.from_mesh(collar)
    deform=bm.verts.layers.deform.verify()
    uv=bm.loops.layers.uv.active
    def add(x,y,z,wn=0.):
        v=bm.verts.new((x*.001,y*.001,z*.001))
        v[deform][obj.vertex_groups['spine_03'].index]=1.-wn
        if wn>1.e-7:v[deform][obj.vertex_groups['neck_01'].index]=wn
        return v
    def patch(row,mat,tex):
        f=bm.faces.new(row)
        f.smooth=True; f.material_index=mat
        for loop,t in zip(f.loops,tex):loop[uv].uv=t
    # Fabric return behind the two lateral folds.
    for sign in (-1,1):
        prev=None
        for i in range(13):
            t=i/12
            xx=50.-10.*t+2.7*sin(t*pi)
            yy=-109.+98.*t
            zz=1468.+64.*t
            row=[]
            for j in range(8):
                u=j/7
                x=xx+48.*u+5.*sin(u*pi)
                y=yy+28.*u-5.*cos(pi*u)
                z=zz-33.*u+4.*sin(t*11.+u*3.)
                row.append(add(sign*x,y,z,.46*t))
            if prev:
                for k in range(7):
                    t0=(i-1)/12;a=k/7;b=(k+1)/7
                    verts=[prev[k],prev[k+1],row[k+1],row[k]]
                    tex=[(.12+.06*a,t0),(.12+.06*b,t0),(.12+.06*b,t),(.12+.06*a,t)]
                    if sign<0:verts.reverse();tex.reverse()
                    patch(verts,0,tex)
            prev=row

    # Arc of binding where the hood folds down behind the jaw.
    for sign in (-1.,1.):
        prev=None
        for i in range(22):
            t=i/21
            theta=t*1.46
            xx=56.+56.*sin(theta)
            yy=-43.+71.*(1.-cos(theta))
            zz=1510.+21.*sin(2.9*t)+12.*t
            row=[]
            for u in (0.,.1,.25,.48,.63,.83,1.):
                e=4.*sin(pi*u)
                x=xx+6.*u-e
                y=yy+6.*u-e
                z=zz-30.*u+1.6*sin(t*19.+u*3.)
                row.append(add(sign*x,y,z,.35+.075*t))
            if prev:
                for k in range(6):
                    t0=(i-1)/21;a=k/6;b=(k+1)/6
                    verts=[prev[k],prev[k+1],row[k+1],row[k]]
                    tex=[(.13+.15*t0,.74+.13*a),(.13+.15*t0,.74+.13*b),
                         (.13+.15*t,.74+.13*b),(.13+.15*t,.74+.13*a)]
                    if sign<0:verts.reverse();tex.reverse()
                    patch(verts,0,tex)
            prev=row

    def rivet(x,y,z,r,tilt=0.):
        rows=[]
        N=16 if r>2.5 else 10
        for rad,d in ((1.,.05),(.91,.37),(.68,.28),(.55,.51),(.29,.64)):
            row=[]
            for i in range(N):
                t=i*2*pi/N
                dx=r*rad*cos(t);dz=r*rad*sin(t)
                row.append(add(x+dx,y-d*r+tilt*dx,z+dz))
            rows.append(row)
        for j,(a,b) in enumerate(zip(rows,rows[1:])):
            for i in range(N):
                k=(i+1)%N
                patch([a[i],a[k],b[k],b[i]],(3,4,3,5)[j],[(0,0),(1,0),(1,1),(0,1)])
        c=add(x,y-r*.701,z)
        arr=rows[-1]
        for i in range(N):
            patch([arr[i],arr[(i+1)%N],c],3,[(0,0),(1,0),(.5,1)])
    for s in (-1.,1.):
        rivet(s*47.8,-137.,1467.,3.36,.236*s)
        rivet(s*22.,-142.36,1463.37,3.86,.14*s)
    rivet(0.,-141.75,1462.,2.36)
    for sign in (-1.,1.):
        prev=None
        for i in range(23):
            x=i*3.-33.
            z=1462.5+.0028*x*x+sign*7.33
            y=-142.+.005*x*x
            row=[add(x,y+dy,z+sign*dz) for dy,dz in ((.66,-.9),(-.91,-.44),(-1.05,.35),(.67,.9))]
            if prev:
                for k in range(3):
                    verts=[prev[k],row[k],row[k+1],prev[k+1]]
                    if sign<0:verts.reverse()
                    patch(verts,2 if k==0 else 3 if k==1 else 4,[(0,0),(1,0),(1,1),(0,1)])
            prev=row
    bm.to_mesh(collar)
    bm.free()
    if 'custom_normal' in collar.attributes:collar.attributes.remove(collar.attributes['custom_normal'])
    collar.update()
    bpy.context.view_layer.update()
    print('R8_COWL',len(collar.vertices))

refit()
