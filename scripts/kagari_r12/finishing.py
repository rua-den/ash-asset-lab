"""R12 turned lip and fastening leather, plus the diagonal linen wind.
Run through a visible Blender MCP session on R11, in rest space.
"""
import bpy
import bmesh
import numpy as np
from math import sin, cos, atan2, pi, tau, exp, sqrt
from mathutils import Vector

assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running

ob=bpy.data.objects['K_Collar']
bm=bmesh.new()
bm.from_mesh(ob.data)
uv=bm.loops.layers.uv.active
skin=bm.verts.layers.deform.verify()
spine=ob.vertex_groups['spine_03'].index
neck=ob.vertex_groups['neck_01'].index


def vertex(co,weight=0.,clav=0.,rolled=False):
    v=bm.verts.new(co*.001)
    v[skin][spine]=1.-weight-clav
    if clav:
        v[skin][ob.vertex_groups['clavicle_'+('l' if co.x>0 else 'r')].index]=clav
    if weight:
        v[skin][neck]=weight
    if rolled:
        # Give the turned edge clearance on tucked rolls. The lower 1473 mm
        # and the clasp stay locked; the lip blends toward the existing head.
        amount=.595*min(1.,max(0.,(co.z-1473.)/39.))
        if amount:
            for bone in list(v[skin].keys()):
                v[skin][bone]*=1.-amount
            v[skin][ob.vertex_groups['Head'].index]=amount
    return v


def surface(rows,slot,reverse=False):
    for left,right in zip(rows[:-1],rows[1:]):
        for i in range(len(left)-1):
            a,b,c,d=left[i],left[i+1],right[i+1],right[i]
            for corners in ((a,b,c),(a,c,d)):
                if reverse:
                    corners=corners[::-1]
                f=bm.faces.new([v for v,coord in corners])
                f.smooth=True
                f.material_index=slot
                for l,(_,coord) in zip(f.loops,corners):
                    l[uv].uv=coord


def hermite(points,i):
    t=i*(len(points)-1)
    k=min(len(points)-2,int(t))
    u=t-k
    a,b,c,d=(points[max(0,min(len(points)-1,j))] for j in range(k-1,k+3))
    return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*b-a-3*c+d)))


# Arc over the old gap between hood opening and funnel. The seam is a folded
# return running from behind the leather pad to the side of the opening.
P=[Vector(x) for x in [(46,-117,1467),(47,-114,1482),(56,-106,1502),
   (74,-96,1519),(97,-78,1530),(107,-55,1539),(110,-28,1536),(105,-5,1517)]]
for side in (-1.,1.):
    rows=[]
    for k in range(15):
        t=k/14.
        p=hermite(P,t)
        axis=(hermite(P,min(1.,t+.01))-hermite(P,max(0.,t-.01))).normalized()
        cross=hermite([Vector(x) for x in [(1.,0.,-.08),(.85,.05,-.48),(.58,.2,-.78),(.48,.03,-.94),(.36,0.,-1.)]],t).normalized()
        outward=cross.cross(axis).normalized()
        width=1.-.63*(2*t-1.)**4
        p.z+=side*1.52*sin(pi*t)
        row=[]
        for i,(u,v) in enumerate(((-13.,-25.),(-9.,.5),(-7.,4.),(-4.,5.),(-2.,3.5),
                                  (5.,2.),(9.,-2.),(15.,-12.))):
            pt=p+cross*(u*width)+outward*(v*width)
            pt.x*=side
            w=min(.46,.46*t*1.52)
            co=vertex(pt,w,.088*t,True)
            row.append((co,(.09+.64*t,.19+.6*(u+14.)/32.)))
        rows.append(row)
    surface(rows,0,side<0)
    # Fine saddle thread follows the rolled edge rather than crossing it.
    # Endpoints lie slightly below the cloth.
    for k in range(1,11):
        lo,hi=rows[k],rows[k+1]
        stitch=[]
        for v,offset in ((.14,-.55),(.26,.59),(.58,.58),(.7,-.55)):
            rail=[V[0].co.lerp(W[0].co,v)*1000. for V,W in zip(lo,hi)]
            a=rail[2].lerp(rail[3],.44)
            b=rail[2].lerp(rail[3],.76)
            along=hi[2][0].co-lo[2][0].co
            n=(b-a).cross(along).normalized()*side
            t=(k+v)/14.
            w=min(.46,.46*t*1.52)
            stitch.append([(vertex(q+offset*n,w,.088*t,True),(.45+u*.11,.34+.19*v))
                           for u,q in enumerate((a,b))])
        surface(stitch,2,side<0)

# Lower leather tongue through the mantle crossover. Tuck both ends back
# underneath the cloth. Independent curve controls for the left/right rails.
left=[Vector(x) for x in [(26,-111,1459),(37,-126,1443),(50,-145,1425),(63,-153,1410),(76,-146,1398),(81,-123,1396)]]
right=[Vector(x) for x in [(44,-108,1468),(55,-121,1455),(69,-131,1435),(78,-142,1419),(91,-136,1403),(96,-116,1401)]]
rows=[]
for j in range(11):
    t=j/10.
    l,r=hermite(left,t),hermite(right,t)
    row=[]
    for u,y in ((0.,4.),(.04,.5),(.11,.9),(.16,0.),(.52,-.5),(.85,0.),(.9,1.),(.96,.5),(1.,4.)):
        p=l.lerp(r,u)
        p.y+=y
        row.append((vertex(p,0.,.055*t),(u,.098+.805*t)))
    rows.append(row)
surface(rows,2,True)

# Press the center of a darkened brass stud into the flexible tab.
t=.59
l,r=hermite(left,t),hermite(right,t)
mid=l.lerp(r,.52)
u=(r-l).normalized()
v=(hermite(left,t+.01)+hermite(right,t+.01)-hermite(left,t-.01)-hermite(right,t-.01)).normalized()
n=v.cross(u).normalized()
v=u.cross(n).normalized()
rings=[]
for radius,relief in ((.02,2.94),(1.8,2.7),(2.65,1.8),(3.15,-1.8)):
    rings.append([(vertex(mid+radius*(u*cos(theta)+v*sin(theta))+n*relief,
                         0.,.055*t),(.5+.08*cos(theta),.5+.08*sin(theta)))
                  for theta in np.linspace(0.,tau,11)])
surface(rings,3)

# Ease the front linen at the turned opening, preserving the back hair clearance.
for p in {v for f in bm.faces if f.material_index==1 for v in f.verts}:
    x,y,z=p.co*1000.
    w=min(1.,max(0.,(z-1476.)/38.))*min(1.,max(0.,(-y-29.)/45.))
    p.co.x+=.001*w*min(12.,max(-12.,x*.278))
    p.co.y-=.001*w*7.6
    p.co.z+=.001*w*2.05*(1.-min(abs(x/41.),1.))

# Two low-polish channels on the tab, and more visible dyed weave.
def patina(j,label):
    mat=ob.data.materials[j]
    nodes=mat.node_tree.nodes
    tex=next(n for n in nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
    W,H=tex.image.size
    arr=np.empty((H,W,4),'f')
    tex.image.pixels.foreach_get(arr.ravel())
    y,x=np.mgrid[:H,:W].astype('f')
    u,v=(x+.5)/W,(y+.5)/H
    def gauss(p,w):
        return np.exp(-(p/w)**2)
    def stripe(q):
        return np.cos(tau*q)
    if j==2:
        d=np.minimum(u,1.-u)
        f=.81-.32*gauss(d-.123,.033)+.27*gauss(d-.089,.021)
        f+=.16*gauss(d-.205,.025)*(stripe(v*20.)>.1)
        f+=.035*stripe(x*.12+y*.21)
    elif j==1:
        f=.851+.052*stripe(x*.15-y*.22)+.055*stripe(y*.18+x*.27)
    else:
        f=.908+.112*stripe(x*.183+y*.186)+.085*stripe(y*.183-x*.18)
        f+=.048*stripe(.148*x+.087*y+.2*stripe(.041*x))
    arr[:,:,:3]*=f[...,None]
    image=bpy.data.images.new('KGR_R12_'+label+'Tex',W,H,alpha=False,float_buffer=False)
    image.colorspace_settings.name='sRGB'
    image.pixels.foreach_set(arr.ravel())
    image.update()
    image.pack()
    tex.image=image
    nodes.active=tex
    mat.name='KGR_R12_'+label

patina(0,'Merlot')
patina(1,'Ecru')
patina(2,'Tobacco')
bm.normal_update()
bm.to_mesh(ob.data)
bm.free()
ob.data.update()

# One unwrapped spiral follows both sides around the forearms. The two
# materials share a seam and a common elbow break down to the cuff.
wr=bpy.data.objects['K_Wraps'].data
uv=wr.uv_layers.active.data
for face in wr.polygons:
    if face.material_index not in (3,4):
        continue
    fixed=None
    for k in face.loop_indices:
        x,y,z=wr.vertices[wr.loops[k].vertex_index].co*1000.
        v=atan2(z-1416.,y-54.)/tau
        if fixed is None:
            fixed=v
        v+=round(fixed-v)
        uv[k].uv=((abs(x)-390.)/218.,v+.5)
# Keep every position untouched. Only soften the old folded cloth normals
# on the newly visible skin portion; the underlying sleeve stays concealed.
corner=[n.vector.copy() for n in wr.corner_normals]
for face in wr.polygons:
    if face.material_index not in (3,4):
        continue
    for k in face.loop_indices:
        x,y,z=wr.vertices[wr.loops[k].vertex_index].co*1000.
        w=min(1.,max(0.,(abs(x)-402.)/11.))*min(1.,max(0.,(454.-abs(x))/14.))
        n=Vector((2.1 if x>0 else -2.1,y-55.,z-1414.)).normalized()
        if n.dot(corner[k])>.28:
            corner[k]=corner[k].lerp(n,.88*w).normalized()
wr.normals_split_custom_set(corner)
wr.update()
W,H=320,448
y,x=np.mgrid[:H,:W].astype('f')
v,u=(y+.5)/H,(x+.5)/W
theta=tau*(v-.5)
mm=390.+218.*u
start=441.+5.*np.cos(theta)+2.6*np.sin(theta*2.)
dist=mm-start
fade=np.clip((dist+.4)*.93,0.,1.)
turn=(dist-3.*np.sin(theta))*.043+v
seam=np.minimum(np.mod(turn,1.),1.-np.mod(turn,1.))
thread=np.sin(x*2.50+y*.75)+np.cos(y*2.40-x*.55)
fuzz=np.random.default_rng(5533).standard_normal(u.shape,dtype='f')
for slot,label in ((3,'Fold'),(4,'Linen')):
    mat=wr.materials[slot]
    nodes=mat.node_tree.nodes
    tex=nodes.active=next(n for n in nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
    mat.name='KGR_R12_'+label
    rgb=np.array((201,177,151) if slot==4 else (186,163,138),'f')
    base=rgb[None,None,:]*(1.-.10*np.exp(-(seam/.08)**2)-.075*np.exp(-(dist/8.)**2)
          +.022*thread+.023*fuzz+.012*np.sin(2.*theta+.14*mm))[...,None]
    flesh=np.array((168,118,96),'f')[None,None,:]*(1.-.20*np.exp(-((mm-411.)/7.)**2)
          -.16*np.exp(-(dist/3.8)**2)+.008*fuzz+.04*np.sin(theta))[...,None]
    arr=np.ones((H,W,4),'f')
    arr[:,:,:3]=np.clip((base*fade[...,None]+flesh*(1.-fade[...,None]))/255.,0.,1.)
    image=bpy.data.images.new('KGR_R12_Sleeve_'+label,W,H,alpha=False,float_buffer=False)
    image.colorspace_settings.name='sRGB'
    image.pixels.foreach_set(arr.ravel())
    image.update()
    image.pack()
    tex.image=image
bpy.context.view_layer.update()
print('R12 folded edges',len(ob.data.polygons),len(wr.polygons))
