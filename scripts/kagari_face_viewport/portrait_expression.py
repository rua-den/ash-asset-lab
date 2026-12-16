"""Portrait refinements on the exact Astra_v4 live scene. Execute in Blender MCP."""
import bpy
from mathutils import Vector
import math
import numpy as np
from pathlib import Path
from collections import defaultdict

ns=bpy.app.driver_namespace
DIR=Path(bpy.data.filepath).parent

def ss(a,b,v):
    t=max(0,min(1,(v-a)/(b-a)))
    return t*t*(3.-2.*t)

def coords(o):
    key='R5-cor-'+o.name
    if key not in ns:ns[key]=tuple(v.co.copy() for v in o.data.vertices)
    return ns[key]

def gauss(x):return math.exp(-x*x)

def expression():
    source=bpy.data.objects['Superhero_Female']
    brows=bpy.data.objects['Eyebrows']
    eyes=bpy.data.objects['Eyes']
    srcface=coords(source)
    srcbase=next(o for o in bpy.data.scenes['B'].objects if o.name.startswith('Superhero_Female'))
    assert len(srcbase.data.vertices)==len(source.data.vertices)
    for ob in (source,brows,eyes):
        orig=coords(ob)
        low=defaultdict(list)
        for i,(a,v) in enumerate(zip(orig,ob.data.vertices)):
            x,y,z=tuple(n*1000 for n in a); r=abs(x); sign=1 if x>=0 else -1
            if z<1502:continue
            # Subtle tapered eyelid line, outer tail higher rather than wide round stare.
            t=(r-33.3)/18.0
            near=ss(-46,-67,y)*gauss(t)*ss(1644,1651,z)*(1-ss(1668,1675,z))
            if ob==eyes:
                # Eyes remain spheres; slightly recess across full globe, not a squash.
                y+=.55
                z-=.12
            elif ob==brows and z>=1666.5:
                p=ss(11.,56.,r)
                tail=gauss((r-32.)/13.)
                centerline=1674.4+1.6*tail-.062*(r-31.)
                dz=.95*tail-1.2*gauss((r-16.)/11.)-.84*ss(43,59,r)
                z+=dz-(z-centerline)*(.12+.27*ss(41.,62.,r))
                y+=.56*tail+.40*p
            else:
                lid=near*(-1.18*ss(1656.0,1661.5,z)+.68*(1-ss(1651,1657,z)))
                dz=lid+.70*near*t
                z+=dz
                y-=near*(.28+.32*ss(1655,1664,z))
            if ob==source:
                z0=z
                jaw=gauss((z-1561)/24)*ss(-27.,-60.,y)*ss(1502,1545,z)
                x*=1-.032*jaw
                z+=1.5*jaw
                chin=gauss((z0-1551)/13.5)*gauss(r/25.)*ss(-41.,-74.,y)
                y-=1.55*chin
                # Remove doll-like over-wide upper cheeks, preserve scar landmark.
                cheek=gauss((z-1616)/20.5)*gauss((r-44)/14.)*ss(-31,-68,y)
                x*=1-.013*cheek
                r=abs(x)
                lip=gauss((z-1588)/13)*ss(-57,-83,y)
                x+=sign*1.1*lip*gauss((r-14)/12)
                y+=.5*lip*gauss((r-16)/12)
                if a.z<1.62 and srcbase.data.vertices[i].co.y<0:
                    low[tuple(round(n,5) for n in srcbase.data.vertices[i].co)].append(v)
            v.co=Vector((x,y,z))*.001
        for key,vs in low.items():
            if len(vs)>1:
                a=sum([v.co for v in vs],Vector())/len(vs)
                if a.z>1.502:
                    for v in vs:v.co=a
        ob.data.update()

def replace_pixels(img,data,pack=True):
    np.clip(data,0,1,out=data)
    img.pixels.foreach_set(data[::-1].ravel())
    img.update()
    if pack:
        img.filepath_raw=str(DIR/(img.name+'.png'));img.file_format='PNG'
        img.save()
        img.pack()

def original_tex(img):
    w,h=img.size;key='R5-tex-'+img.name
    if key not in ns:ns[key]=np.array(img.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1].copy()
    return ns[key].copy()

def shaders():
    eye=bpy.data.images['Kagari_DF_BrownEye'];ep=original_tex(eye)
    w,h=eye.size;yy,xx=np.mgrid[:h,:w]
    dx,dy=xx-126.6,yy-127.7; r=np.hypot(dx,dy)
    limbus=np.exp(-((r-24.9)/1.6)**2)[...,None]
    eye_rays=(.55*np.sin(np.arctan2(dy,dx)*33+.102*r)+.45*np.sin(np.arctan2(dy,dx)*63-.012*r))
    rays=(eye_rays*np.clip((26-r)/5,0,1)*np.clip((r-11)/6,0,1))[...,None]
    pupil=np.clip((11.9-r)/1.5,0,1)[...,None]
    sclera=np.clip((r-29)/13,0,1)[...,None]
    ep[...,:3]*=(1- .28*limbus) * (1+.20*rays) * (1-.40*pupil) * (1-sclera*np.array([.12,.169,.21]))
    cl=np.exp(-(((dx-4.3)/1.8)**2+((dy+7.6)/1.30)**2))[...,None]
    ep[...,:3]+=(1-ep[...,:3])*cl*.47
    replace_pixels(eye,ep)
    p=next(n for n in bpy.data.materials['MI_Eyes'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Roughness'].default_value=.30

    img=bpy.data.images['Kagari_DF_FacialAlbedo'];px=original_tex(img)
    yy,xx=np.mgrid[100:720,:760]
    patch=px[100:720,:760,:3]
    def g(a,b,c,d):return np.exp(-(((xx-a)/c)**2+((yy-b)/d)**2))[...,None]
    fade=(np.clip((yy-100)/40,0,1)*np.clip((720-yy)/54,0,1)*np.clip((760-xx)/72,0,1))[...,None]
    shade=.07*g(376,608,228,65)+.05*g(376,460,154,113)
    shade+=sum(.09*g(376+x,362,70,20)+.10*g(376+x,376,62,13) for x in (-94,94))
    shade+=sum(.065*g(376+x,347,44,12) for x in (-120,120))
    erode=.025*g(376,402,235,83)
    rng=np.random.default_rng(813)
    variation=(rng.normal(size=xx.shape)*.019)[...,None]*(g(376,452,238,176)+erode)
    freckles=np.zeros(xx.shape,np.float32)
    for x,y,rad in zip(rng.normal(376,98,176),rng.normal(414,26,176),rng.uniform(.64,1.43,176)):
        ix,iy=int(x),int(y)-100
        if not 3<=ix<757 or not 5<=iy<615:continue
        i=np.s_[iy-3:iy+4,ix-3:ix+4]
        s=np.exp(-(((xx[i]-x)/rad)**2+((yy[i]-y)/rad)**2))
        freckles[i]=np.maximum(freckles[i],s*rng.uniform(.026,.09))
    patch *= 1+fade*(variation-shade*np.array([.82,1.06,1.11])-freckles[...,None]*np.array([.8,1.,1.05]))
    # Scar reads as old healed tissue, not a layer of black paint.
    pale=.04*g(239,442,21,45)
    patch+=fade*(pale+g(376,537,46,6)*.02)*np.array([.12,.09,.08])
    replace_pixels(img,px)

def locks():
    ob=bpy.data.objects['K_Hair'];mesh=ob.data; orig=coords(ob)
    edges=defaultdict(set); seen=set(); t=[None]*len(orig)
    for l in mesh.loops: t[l.vertex_index]=1.-mesh.uv_layers[0].data[l.index].uv.y
    for e in mesh.edges:
        a,b=e.vertices
        edges[a].add(b);edges[b].add(a)
    for i in range(len(orig)):
        if i in seen:continue
        q=[i]; c=[i]; seen.add(i)
        while q:
            for j in edges[q.pop()]-seen:
                q.append(j); c.append(j);seen.add(j)
        if len(c)!=45:continue
        ends=[orig[j]*1000 for j in c if t[j]>.999]
        tip=sum(ends,Vector())/len(ends); s=1. if tip.x>=0 else -1.
        rng=abs(math.sin(i*3.15))
        for j in c:
            u=t[j]; a=orig[j]*1000;x,y,z=a
            if abs(tip.x)>49 and tip.z<1659 and tip.y<43:
                # Every card leans around the cheek toward the ear and relaxes at the tip.
                # A staggered curve and varying direction are essential to avoid paper teeth.
                k=ss(.14,.92,u)
                v=math.sin(math.pi*ss(.23,1.,u))
                inward=(.047+.096*rng)*ss(.34,.97,u)
                x=s*(abs(x)*(1-inward)+2.4*v*(1-2*rng))
                y+= (4.+12*rng)*k + 4.2*v*(1-2*rng)
                z+=(2.8+7.1*(rng-.4))* k
            elif tip.z>1652 and tip.y< -62:
                x+= (3.35+3.3*rng) * math.sin(math.pi*u*.93)*ss(.05,.35,u)
                y+= 1.65 * rng * ss(.23,.95,u)
                z+=1.3*(.5-rng)*ss(.48,1.,u)
            mesh.vertices[j].co=Vector((x,y,z))*.001
    # Hand-combed real glints inside the original hair cards' UV. No change to opacity,
    # weights, clipping masks, silhouettes outside the head or engine shader custom code.
    old=bpy.data.images['R1_Hair']
    src=original_tex(old)
    w,h=old.size; yy,xx=np.mgrid[:h,:w];u=xx/w;v=yy/h
    f=u+.0033*np.sin(7.9*v+8.5*u)+.0027*np.sin(21*v)*(1-.70*u)
    fibers=.087*np.sin(2*math.pi*64*f)+.072*np.sin(2*math.pi*28*f+.18*np.sin(11*v))
    fibers+=.13*np.sin(2*math.pi*18*f+.25*np.cos(9*v))*np.sin(1.2+3.8*v)**2
    soft=np.exp(-((v-(.47+.17*np.sin(14*u)))/.24)**2)
    src[...,:3]*=np.array([.88,.85,.82])*(1+fibers[...,None])
    src[...,:3]+=np.array([.11,.079,.065])*soft[...,None]*(.29+1.23*np.maximum(0,fibers[...,None]))
    dst=bpy.data.images.get('Kagari_R5_Comb') or old.copy();dst.name='Kagari_R5_Comb'
    replace_pixels(dst,src)
    mat=ob.data.materials[0]
    p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name in (old.name,dst.name))
    node.image=dst
    p.inputs['Roughness'].default_value=.67
    ob.data.update()

expression()
shaders()
locks()
bpy.context.view_layer.update()
print('R5 face fields, iris detail and combed card sweeps applied')
