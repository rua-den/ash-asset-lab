"""Oxblood winter mantle, collar and hanging fastening. Blender MCP, R9 neutral rest."""
import bpy
from math import pi, cos, sin, exp, copysign
from mathutils import Vector
import numpy as np

assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
hood,collar,yoke,lap = (bpy.data.objects[key].data for key in
    ('K_Hood','K_Collar','KGR_V4_Three_Panel_Mantle','K_MantleLap'))
assert len(yoke.shape_keys.key_blocks)==3

def smooth(a,b,k):
    v=max(0.,min(1.,(k-a)/(b-a)))
    return v*v*(3.-2.*v)

def bump(k,w):
    return exp(-(k/w)**2)

def fit(me,fn):
    uv=me.uv_layers.active.data
    geo={loop.vertex_index:uv[loop.index].uv.copy() for loop in me.loops}
    original=[v.co.copy() for v in me.vertices]
    parts={i:f.material_index for f in me.polygons for i in f.vertices}
    for v in me.vertices:
        xyz=v.co*1000.
        new=Vector(fn(*xyz,parts[v.index]))*.001
        if me.shape_keys:
            u,t = geo[v.index]
            a,b,c=xyz
            # Keep the inner lining below the outer face even as joints diverge.
            if parts[v.index]==1 and .032 < t < .978:
                f=max(0.,sin(pi*t))**.64
                new.z -= f*.0032
                new.y -= f*.005*(smooth(21.,130.,b)-smooth(-17.,-104.,b))
                new.x -= f*.0024*copysign(smooth(90.,172.,abs(a)),a)
            d=new-v.co
            for key in me.shape_keys.key_blocks:
                key.data[v.index].co += d
        v.co=new
    if me == hood:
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

def mantle(x,y,z,m):
    a=abs(x); s=copysign(1.,x)
    # Flatten puffed shoulders, let the lower rim descend over the sleeves.
    side=smooth(88.,218.,a)
    rim=smooth(1510.,1392.,z)
    rear=smooth(116.,214.,y)
    front=smooth(-67.,-130.,y)
    arch=bump(a-177.,52.)*bump(y-41.,96.)
    outward=(a/243.)**1.2
    v=sin(.044*x+.039*y+.029*z)+.55*sin(.11*x+.087*y)
    pleat=side*(3.6*v+1.5*sin(.16*y+.02*z))
    x += s*(rim*(3.6*side+pleat)-4.8*arch*(1.-rim))
    z -= (26.*rim+7.8)*side+7.2*arch
    # The center-back must cover the join but show the hanging tab.
    z += rear*rim*(13.*bump(a,23.)+4.4*bump(a-99.,24.)+3.5*cos(.046*x))
    z += rim*front*((16. if x>0 else 1.)*bump(a-42.,42.)-5.*bump(a-116.,36.))
    z += 2.0*side*sin(.071*y+.027*x+.022*z)
    y += rim*((4.7*v+1.3)*rear-4.1*side*front)
    y -= front*(4.8*rim+2.0*bump(a-44.,19.))*(1. if x>0 else -.71)
    # Return the upper cloth over the back anchor; do not crowd the hidden
    # sleeve lining into the train attachment.
    join=smooth(92.,150.,y)*bump(z-1460.,52.)
    y+=join*6.9
    z+=join*2.95
    return x,y,z

def lapel(x,y,z,m):
    top=smooth(1421.,1462.,z)
    side=smooth(-86.,-145.,x)
    outer=smooth(8.,66.,x)
    x += 7.*outer*(1.-top)-4.*side
    z += (3.7+10.*outer-15.*side-3.5*bump(x+82.,44.))*(1.-top)
    y += -1.9*bump(x+26.,57.)*(1.-top)-4.8*side
    y += 1.18*sin(.091*x+.02*z)
    return x,y,z

def cowl(x,y,z,m):
    a=abs(x);s=copysign(1.,x)
    if m==0:
        # Break the even three-ring section into gathered returns with a central V.
        fore=smooth(-2.,-81.,y)
        back=smooth(74.,150.,y)
        side=smooth(58.,110.,a)
        high=smooth(1466.,1513.,z)
        hem=smooth(1510.,1456.,z)
        q=bump(z-1480.+.16*x,22.)
        x+=s*fore*smooth(29.,74.,a)*(3.1*high+4.1*q+4.4*hem)
        x+=s*side*(3.8*cos(.124*z+.024*y+.5*s)+1.8*sin(.112*y-.016*z))
        z-=fore*smooth(42.,108.,a)*(3.1+2.8*sin(.077*x+.014*z))
        z-=back*(5.2*bump(x,69.)-1.8*sin(.051*x))
        z+=4.1*side*cos(.054*x+.059*y+.05*z)*high
        y-=fore*(2.9*q+2.0*cos(.065*x-.04*z))*side
        y+=back*1.9*sin(.077*z+.047*x)
        # Feather the inner fold towards the collar instead of exposing
        # a square of bare shoulder alongside the linen in a turned pose.
        shoulder=smooth(23.,62.,a)*smooth(112.,75.,a)*smooth(-8.,-48.,y)*smooth(1477.,1526.,z)
        x-=s*13.1*shoulder
        y-=6.3*shoulder
        z+=3.7*shoulder
    elif m==1:
        f=smooth(1.,-48.,y)
        r=smooth(1492.,1534.,z)
        pleat=sin(.187*z+.78*sin(.074*x))+cos(.13*z+.052*x)
        central=1.-smooth(14.,44.,a)
        flank=smooth(18.,45.,a)
        back=smooth(-13.,46.,y)
        x*=1.-.103*flank*r
        z+=f*r*(3.7*central-6.8*flank)
        y-=f*r*5.8*central
        y+=.96*f*bump(a,2.3)
        y-=8.*back*smooth(1479.,1513.,z)
        z-=smooth(1474.,1514.,z)*(8.4*back+3.9*flank)
        y+=flank*r*3.4
        lip=smooth(1477.,1511.,z)*bump(y+24.,33.)*smooth(22.,42.,x)
        x-=7.5*lip
        y+=2.4*lip
        z-=1.5*lip
        # Turn the top lip down towards the central throat seam.
        z-=4.2*bump(x,24.)*smooth(1502.,1534.,z)*f
        z+=2.8*bump(x-31.,18.)*smooth(1505.,1530.,z)*f
        # Ease diffuse puckers into the concealed lower linen.
        y-=.83*f*pleat*(1.-r)
    elif y>0.:
        # The brass back stud and hanging leather strip sat inside the old yoke.
        t=smooth(1414.,1378.,z)
        y+=9.0+10.9*t+(3.0 if m!=2 else 0.)
        z-=13.6*t
        x*=1.054
    else:
        # The tabs sit on the turned fabric rather than a straight line.
        t=smooth(7.,44.,a)
        x*=1.089
        z+=2.3*t+1.5
        y-=1.2*(1.-t)
    return x,y,z

def crown(x,y,z,m):
    a=abs(x);s=copysign(1.,x)
    # Flared points just below the jaw and taut over-edge stitch.
    if m==2:
        return x+s*.7,y-.8,z+.4
    front=smooth(78.,-28.,y)
    rear=smooth(38.,138.,y)
    cheek=smooth(48.,107.,a)*bump(z-1551.,57.)
    top=smooth(1706.,1771.,z)
    x+=s*(7.4*cheek*front+1.7*rear*smooth(17.,64.,a)*bump(z-1622.,47.)*cos(.091*z+.078*y))
    y-=cheek*front*9.3
    y+=rear*(3.8*bump(z-1595.-.27*a,17.)-2.6*bump(z-1609.-.22*a,9.))
    y-=top*front*1.5*bump(a,9.)
    z-=top*(1.35+1.8*sin(.038*x-.015*y))*smooth(47.,92.,a)
    z-=2.4*cheek*front
    return x,y,z

# Ease the high rear edge of the black undershirt beneath the linen.
# Its two sleeve keys receive identical displacement, preserving their deltas.
under=bpy.data.objects['K_Outfit.001'].data
assert len(under.shape_keys.key_blocks)==3
for index,v in enumerate(under.vertices):
    x,y,z=v.co*1000.
    t=smooth(1457.,1540.,z)*(1.-smooth(59.,101.,abs(x)))
    if t<=0.:
        continue
    d=Vector((-x*.107*t,-(y-30.)*.071*t,-20.87*t))*.001
    for key in under.shape_keys.key_blocks:
        key.data[index].co+=d
    v.co+=d
under.update()

fit(yoke,mantle)
fit(lap,lapel)
fit(collar,cowl)
fit(hood,crown)
bpy.context.view_layer.update()
print('R10_CUT',len(yoke.vertices),len(collar.vertices))

# Dyed wool. Body space is millimetres; U follows the hem. We do not project
# reference pixels or scene lighting onto the head or chest.
def sew(me,j,key,width,height,rgb,rough,metal=0.):
    mat=me.materials[j]
    tex=next(v for v in mat.node_tree.nodes if v.type=='TEX_IMAGE' and v.image.colorspace_settings.name=='sRGB')
    mat.name='KGR_R10_'+key
    shader=next(v for v in mat.node_tree.nodes if v.type=='BSDF_PRINCIPLED')
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Specular IOR Level'].default_value=.28 if metal<.1 else .48
    rng=np.random.default_rng(39021+j)
    ty,tx=np.mgrid[:height,:width].astype('f')
    u=(tx+.5)/width
    v=(ty+.5)/height
    tau=2.*pi
    def wave(k):return np.sin(tau*k)
    def ga(k,s):return np.exp(-(k/s)**2)
    def sat(k):return np.clip(k,0.,1.)
    base=np.asarray(rgb,'f')
    # A twill with alternating runs of pile. Use gentle, irregular secondary
    # bias. Avoid the coarse horizontal ribbing of the older mantle.
    w=tx+.37*wave((ty+.23*tx)*.047)+1.04*wave(tx*.012-ty*.002)
    h=ty+.62*wave(.037*tx+.008*ty)+.8*wave((tx-.47*ty)*.007)
    n0=rng.standard_normal(u.shape,dtype='f')
    bias=np.where((w/23.)%2.<1.,1.,-1.)
    yarn=.078*wave((w*.372+h*.37*bias))+.037*wave(.445*h)+.05*wave(.39*w)
    slub=.034*wave(.065*h+.071*w+.51*wave(.012*h))+.027*wave(.154*h-.056*w+.16*wave(.09*w))
    k=1.+.084*n0+yarn+slub+.023*wave(.025*w+.008*h)
    fine=.05*sat(n0-.7)+.09*sat(n0-1.9)
    if metal>.1:
        k=1.+.076*n0+.078*wave(3*u+4*v+.44*wave(7*v))-.22*sat(-n0-1.3)
    c=k[:,:,None]*base+fine[:,:,None]*np.asarray([45.,32.,24.],dtype='f')
    def crease(a,b,amt):
        c[:]*=1.+(amt*ga(a,b))[:,:,None]
    def thread(a,b,f,s,pigment):
        t=(a*f)%1.-.5
        d=b+.71*s*t+.14*s*wave(a*63.)
        span=sat((.414-np.abs(t))*12.)
        c[:]*=1.-(.47*ga(d-s,s*1.38)*span)[:,:,None]
        alpha=ga(d,s)*span
        c[:]+=(np.asarray(pigment,'f')*(1.+.09*wave(a*f)+.082*n0)[:,:,None]-c)*alpha[:,:,None]
    if key=='Hood':
        mid=np.abs(u-.7795)
        crease(mid,.0021,-.43)
        crease(mid-.0037,.0014,.20)
        thread(v,mid-.0061,154.,.00105,(136,54,44))
        lip=v-.243+.0021*wave(7.*u)
        crease(lip,.0032,-.31);crease(lip-.0037,.0016,.11)
        crease(lip-.022,.0038,-.35);crease(lip-.025,.0019,.13)
        thread(u,lip-.023,96.,.00174,(174,112,77))
        thread(u,lip+.0012,124.,.00112,(137,58,42))
        c*=1.+(.044*wave(20.*u+1.9*wave(1.6*v))+.022*wave(11.*v+4.*u))[:,:,None]
        c[(u<.562)|(u>.993)|(v>.676)|(v<.206)]=base
    elif key=='Pauldron':
        b=v-.885+.0043*wave(13.*u)
        crease(b,.011,-.42); crease(b+.012,.012,.12)
        crease(b-.088,.009,-.29); crease(b-.076,.007,.22)
        thread(u,b-.019,104.,.00565,(181,116,74))
        thread(u,b-.072,132.,.0037,(159,73,51))
        for e in (.278,.5,.737):
            x=np.abs(u-e-.003*wave(1.*v+.12))
            crease(x,.0018,-.29);crease(x-.0034,.0017,.12)
            thread(v,x-.0053,16.,.00094,(143,59,46))
        c*=1.+(.048*wave(17*u+v*.54)-.12*ga(v-.07,.24))[:,:,None]
    elif key=='Lap':
        fold=1.-v-.25-.426*(u-.64)
        crease(fold,.036,-.19);crease(fold-.034,.05,.11)
        b=v-.804+.005*wave(6.*u)
        crease(b+.027,.014,-.27);crease(b+.047,.017,.12)
        crease(b-.120,.012,-.28);crease(b-.103,.013,.19)
        thread(u,b,27.,.0083,(172,108,73))
        thread(u,b-.09,42.,.006,(156,69,50))
    elif key=='Cowl':
        for line in (.298,.606,.921):
            fold=v-line+.018*wave(6.*u+v*.6)
            crease(fold,.029,-.31);crease(fold+.061,.032,.128)
        crease(np.abs(u-.5),.004,-.42)
        thread(v,np.abs(u-.5)-.004,26.,.0011,(109,41,35))
        thread(u,v-.969,103.,.0058,(130,62,48))
    elif key=='Linen':
        for i,line in enumerate((.157,.343,.558,.739)):
            fold=v-line+.021*wave(7.*u+1.2*line)+(.068-.006*i)*np.cos((u-.49)*tau*3.)
            crease(fold,.034,-.22);crease(fold-.058,.043,.17)
        for dx,s,e in ((0.,.006,-.44),(.008,.0028,.16),(.014,.0023,-.28)):
            crease(np.abs(u-.5)-dx,s,e)
        thread(v,np.abs(u-.5)-.008,18.,.00183,(150,112,87))
        crease(v-.904,.014,-.3);crease(v-.923,.012,.24)
        thread(u,v-.878,49.,.0055,(166,138,114))
        crease(u-.5,.148,.086)
    elif key=='Boss':
        crease(v-.53,.18,.16)
    elif key=='Binding':
        crease(v-.956,.02,-.21)
        crease(v-.986,.009,.16)
    else:
        raise ValueError(key)
    rgba=np.ones((height,width,4),np.float32)
    rgba[:,:,:3]=np.clip(np.round(c),4.,236.)/255.
    im=bpy.data.images.new('KGR_R10_'+key+'Weft',width,height,alpha=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(rgba.ravel());im.update();im.file_format='PNG';im.pack()
    tex.image=im
    mat.node_tree.nodes.active=tex

sew(hood,0,'Hood',1456,1456,(96.,26.,31.),.826)
sew(collar,0,'Cowl',896,256,(80.,20.,26.),.863)
sew(collar,1,'Linen',768,320,(99.,77.,61.),.845)
sew(collar,3,'Boss',128,128,(119.,80.,47.),.435,.72)
sew(yoke,0,'Pauldron',1280,320,(95.,27.,32.),.819)
sew(yoke,2,'Binding',256,48,(142.,91.,51.),.66,.245)
sew(lap,0,'Lap',512,192,(97.,27.,32.),.821)
bpy.context.view_layer.update()
print('R10_TEXTILES', len(bpy.data.images))
