"""Kagari: V1.2 hood opening, turned funnel, hammered navigation pins, live Blender MCP."""
import bpy
from math import pi, cos, sin, exp, copysign, hypot, atan2
from mathutils import Vector
import numpy as np

assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
hood,collar = (bpy.data.objects[key].data for key in ('K_Hood','K_Collar'))

def smooth(a,b,k):
    v=max(0.,min(1.,(k-a)/(b-a)))
    return v*v*(3.-2.*v)

def bump(k,w):
    return exp(-(k/w)**2)

def fit(me,fn):
    original=[v.co.copy() for v in me.vertices]
    parts={i:f.material_index for f in me.polygons for i in f.vertices}
    for v in me.vertices:
        xyz=v.co*1000.
        new=Vector(fn(*xyz,parts[v.index]))*.001
        v.co=new
    if me == hood:
        # Brass on a thin leather pad is disconnected from the lining despite
        # sharing the dark material. Recover the two pad islands in bind space.
        near=set()
        for i,v in enumerate(original):
            if parts[i]!=1:
                continue
            x,y,z=v*1000.
            if 97.5<abs(x)<107. and hypot(y+52.5,z-(1660.9 if x>0. else 1653.))<16.:
                near.add(i)
        links={v.index:set() for v in me.vertices}
        for e in me.edges:
            a,b=e.vertices
            if parts[a]==parts[b]==1:
                links[a].add(b)
                links[b].add(a)
        more=set(near)
        while more:
            more={q for k in more for q in links[k]}-near
            near.update(more)
        assert len(near)==1317
        for i,v in enumerate(me.vertices):
            x,y,z=original[i]*1000.
            side=copysign(1.,x)
            if parts[i]==2 or i in near:
                v.co.x-=side*(.0034 if x>0. else .00284)
            elif parts[i] in (0,1,3):
                depth=3.64 if x>0. else 2.69
                disc=hypot((y+51.)*.905,z-(1660.9 if x>0. else 1653.))
                v.co.x+=side*depth*.001*smooth(36.,12.,disc)

        # Carry stitch islands together where a narrow thread would buckle.
        # The tiny, detached pieces use the mean movement of the cloth below.
        links={v.index:set() for v in me.vertices}
        pending=set()
        for poly in me.polygons:
            if poly.material_index!=3:
                continue
            i,j,k=poly.vertices
            for vertex in (i,j,k):
                links[vertex].update((i,j,k))
            a,b,c=(original[h] for h in (i,j,k))
            x,y,z=(me.vertices[h].co for h in (i,j,k))
            pre=(b-a).cross(c-a)
            post=(y-x).cross(z-x)
            if pre.length>1.e-12 and (post.dot(pre)<.4*pre.length_squared or post.length>2.4*pre.length):
                pending.add(i)
        while pending:
            island={min(pending)}
            neighbors=set(island)
            while neighbors:
                more={j for i in neighbors for j in links[i]}-island
                island.update(more)
                neighbors=more
            pending.difference_update(island)
            d=sum((me.vertices[i].co-original[i] for i in sorted(island)),Vector())/len(island)
            for i in island:
                me.vertices[i].co=original[i]+d
    me.update()

def hood_edge(x,y,z,m):
    a=abs(x);s=copysign(1.,x)
    side=smooth(36.,88.,a)
    # Retract the opening to the hollow behind the cheek; protect the crown.
    front=smooth(178.,-35.,y)
    region=bump(z-1624.,82.)
    top=smooth(1700.,1750.,z)
    tip=side*front*region
    y+=tip*39.2
    x+=s*(9.3*tip+1.25*side*bump(z-1574.,29.)*front)
    z-=1.65*tip
    # Bring the throat of the opening inwards as it meets the cowl.
    x-=s*1.5*bump(z-1550.,53.)*side*front
    # Sharpen the peak lightly and draw the cloth underneath the jaw.
    y-=top*front*4.25*bump(a,32.)
    z-=top*front*3.0*bump(a,39.)
    return x,y,z

def throat(x,y,z,m):
    a=abs(x);s=copysign(1.,x)
    if m==1:
        front=smooth(19.,-42.,y)
        at_top=smooth(1476.,1529.,z)
        # Match the lower funnel edge with a wider, rolled top lip.
        tg=smooth(2.,48.,a)*at_top
        x+=s*tg*(15.50*front+2.75)
        z-=at_top*(3.7+10.6*front-5.*smooth(7.,36.,a))
        y-=at_top*front*(7.2+2.8*smooth(23.,41.,a))
        y+=1.8*bump(a,2.25)*front
        y-=1.25*front*sin(.15*z+.087*x)
        # Tuck the right return beneath the hair in Roll.
        turn=smooth(14.,48.,x)*bump(y+25.,19.)*smooth(1476.,1510.,z)
        x-=turn*7.1
        z-=turn*3.9
        # Lower the hem at the center front of the double stitched funnel.
        z-=1.4*bump(a,22.)*at_top*front
        y-=2.75*bump(a,22.)*at_top*front
    elif m==0:
        flare=smooth(25.,85.,a)*smooth(68.,-43.,y)
        c=flare*smooth(1459.,1528.,z)
        y-=12.1*c+2.6*flare*sin(.137*z+.051*x)
        z-=2.2*c
        x-=s*2.12*c
        # Fuller rolled scarf around the lower jaw.
        fold=bump(z-1501.,25.)*smooth(-12.,-69.,y)
        x-=s*1.58*fold*smooth(11.,55.,a)
        z+=2.31*fold
        y-=3.83*fold+1.24*sin(.157*z-.05*x)*fold
        front=smooth(-17.,-81.,y)
        y-=2.6*front*smooth(15.,49.,a)*bump(z-1491.,16.)
        z+=front*1.65*bump(a,16.)*bump(z-1472.,12.)
    elif y<0.:
        if a>36.0 and m>=3:
            # Emboss a distinctive four-point star with shorter diagonal rays.
            px,pz=a-52.10,z-1470.74
            r=hypot(px,pz)
            ang=atan2(pz,px)
            dome=1.-smooth(0.,16.,r)
            y-=1.52*dome
            if m==5:
                if r>7.0:
                    scale=.786+.155*cos(4.*ang)
                    x=s*(52.10+px*scale)
                    z=1470.74+pz*scale
                    y+=.25*(abs(x)-a)-.72*(1.-scale)
                elif 3.1<r<4.25:
                    d=.154*cos(4.*ang)
                    x+=s*px*d
                    z+=pz*d
                    y-=.41
        t=smooth(27.,42.,a)
        # Slightly deeper leather and more upright clasp strap.
        z+=.64*(1.-t)
        y-=1.4*bump(a,21.)
    return x,y,z

fit(hood,hood_edge)
fit(collar,throat)
bpy.context.view_layer.update()
print('R11_RIM',len(hood.vertices),len(collar.vertices))

def shade(me, index, title, base, rough):
    mat=me.materials[index]
    mat.name='KGR_R11_'+title
    col=(*base,1.)
    mat.diffuse_color=col
    bsdf=next(k for k in mat.node_tree.nodes if k.type=='BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value=col
    bsdf.inputs['Roughness'].default_value=rough

shade(hood,1,'HoodDepth',(.0031,.00084,.0014),.92)
shade(hood,3,'HoodThread',(.23,.057,.029),.74)
