"""R1 Blender materials: cut-specific cloth atlas, edge stitching and antique appliqué.

The tracing below is a geometric embroidery design in a *UV island*, not a
poster projected on the figure. The same UVs drive albedo, relief and wear.
"""
from pathlib import Path
import math
import bpy
import numpy as np
import kg_materials as KM
import kg_common as C

# x bounds then y bounds, in UV space. Gutters survive downsampling.
UV = {
    'train': (.012, .555, .011, .988),
    'yoke':  (.57, .989, .014, .201),
    'hood':  (.573, .986, .224, .663),
    'fold':  (.574, .988, .679, .806),
    'lap':   (.576, .92, .834, .985),
}

def rgb(code):
    return np.array(
                    [int(code.lstrip('#')[i:i+2], 16) / 255. for i in (0,2,4)], np.float32)

def cut(bm, name):
    x0,x1,y0,y1 = UV[name]
    uv = bm.loops.layers.uv.active
    for face in bm.faces:
        for lp in face.loops:
            u,v = lp[uv].uv
            lp[uv].uv = (x0+(x1-x0)*u, y0+(y1-y0)*v)
    return bm

def draw(width=2048):
    n=width
    y,x=np.ogrid[:n,:n]
    # linen fibre, small-scale pilling and low-frequency dye mottling
    grain = np.random.default_rng(216).normal(0.,1.,(n,n)).astype('f')
    def fog(k):
        t = KM._periodic_noise(512,k,702+k).astype('f') - .50
        return np.tile(t, (n//512,n//512))
    weave=.36*np.cos(2.*x)*np.cos(2.*y)+.40*np.sin(.73*x+2.16*y)+.18*np.cos(1.8*y-.43*x)
    weave=weave.astype('f')
    cloud=fog(8)*.15+fog(40)*.22+fog(116)*.21+grain*.040+weave*.032
    base=np.clip(1.+cloud,.60,1.34)[...,None]*rgb('8E263B')
    height=(grain*.041+weave*.076+fog(80)*.082).astype('f')
    roughness=np.clip(.725-cloud*.24-grain*.019,.58,.91)
    for name,(x0,x1,y0,y1) in UV.items():
        a,b,c,d=int(n*x0)-6,int(n*x1)+6,int(n*y0)-6,int(n*y1)+6
        crop=np.s_[c:d,a:b]
        v,u=np.ogrid[c:d,a:b]
        u=((u/n-x0)/(x1-x0)).astype('f')
        v=((v/n-y0)/(y1-y0)).astype('f')
        X=u*(x1-x0)*n
        Y=v*(y1-y0)*n
        color=base[crop]; h=height[crop]; gloss=roughness[crop]; dust=grain[crop]
        def paint(mask,tint,strength=.90,bump=.10,sheen=.15):
            val=np.clip(mask*strength,0,1)
            color[:] = (color*(1-val[...,None]) + rgb(tint)*val[...,None]*(1+.11*dust[...,None]))
            h[:] += mask*bump
            gloss[:] -= mask*sheen
        def line(dist,rad):
            return np.clip(rad+.65-np.abs(dist),0,1)
        def hem(dist,s,variant=0):
            # Welting, braid, stitch holes and alternating running thread.
            wide=variant==1
            w=8 if wide else 4
            paint(np.exp(-((dist-w-1.)/3.7)**2),'260F1A',.72,-.14)
            paint(line(dist, w), 'B08050' if wide else '8B3D33', .87,.16)
            paint(line(dist-w+.8,1.0),'F3CA88' if wide else 'D98259', .8,.19)
            if wide: paint(line(dist-2.,.65), '5B271E',.90,-.10)
            y0=dist-w-(8 if wide else 10)
            paint(line(y0,2.1),'3C111A',.66,-.08)
            paint(line(y0,.92)*np.clip(.96+np.cos(s*.62)*1.25,0,1),'E6B579',.83,.21)
        if name=='train':
            hem((1.-v)*(y1-y0)*n,X)
            hem(np.minimum(u,1-u)*(x1-x0)*n,Y)
            # Faded, split-tip fleur / reliquary motif on upper back, modelled on the
            # shape proportions of the approved turnaround; embroidered, not an FX.
            xx=np.abs((u-.50)/.172); yy=(v-.332)/.100
            lines=[
              [(0,-1),(.107,-.729),(.069,-.52),(.096,-.397),(.061,-.25),(.19,-.092),(.32,-.115),(.46,-.032),(.57,-.116),(.503,-.26),(.707,-.19),(.95,.075),(.75,.045),(.676,.225),(.63,.205),(.568,.107),(.39,.09),(.233,.115),(.096,.269),(.057,.51),(.083,.614),(0,1)],
              [(0,-.692),(0,-.31)],[(0,.28),(0,.81)],
              [(.0,-.224),(.143,.015),(.0,.239)],
              [(.187,-.236),(.218,-.444),(.34,-.49),(.435,-.429),(.298,-.407),(.246,-.301)],
              [(.247,.254),(.327,.567),(.473,.36),(.465,.199),(.546,.234)],
              [(.59,-.321),(.74,-.261),(.85,-.178)],
              [(.087,.78),(.181,.588),(.15,.44)]]
            def strokes(paths):
                val=np.ones((len(yy),xx.shape[1]),dtype='f')*4
                for path in paths:
                    for (e,f),(g,j) in zip(path,path[1:]):
                        dx=(g-e)*.85; dy=j-f
                        p=(xx-e)*.85; q=yy-f
                        k=np.clip((p*dx+q*dy)/(dx*dx+dy*dy),0,1)
                        val=np.minimum(val,(p-k*dx)**2+(q-k*dy)**2)
                return np.sqrt(val)
            dist=strokes(lines[:3])
            wear=np.clip(.92 + .7*cloud[crop] +.135*np.cos(520*xx+180*yy),.43,1.)
            paint(line(dist*220,8),'441521',.85,-.08)
            paint(line(dist*220,5)*wear,'CD905C',.94,.24,.27)
            paint(line(dist*220,1.45)*wear,'EDBB82',.9,.09)
            dist=strokes(lines[3:])
            paint(line(dist*220,2.7)*wear,'D7A164',.92,.15,.22)
            paint(np.clip((.085-xx-.55*np.abs(yy))*200,0,1),'E5B676',.96,.29)
            color[:] *= (1.-.20*np.exp(-((v-.04)/.14)**2))[...,None]
        elif name=='yoke':
            hem((1-v)*(y1-y0)*n,X,1)
            hem(np.minimum(u,1-u)*(x1-x0)*n,Y)
            # Soft gathered striations beneath the rolled cowl.
            color[:] *= (1.-.33*np.exp(-((v-.1)/.32)**2))[...,None]
        elif name=='hood':
            hem(Y,X)
            mid=abs(u-.50)*(x1-x0)*n
            paint(np.exp(-(mid/4.)**2),'3F1625',.78,-.12)
            paint(line(mid-5.,1)*np.clip(1.2+np.cos(Y*.68),0,1),'B65E4B',.88,.15)
            paint(line(Y-37,3.4),'3D1521',.77,-.15)
            paint(line(Y-37,1.15)*np.clip(.82+1.1*np.cos(X*.73),0,1),'DEAB72',.84,.23)
            paint(line(Y-32,.7),'AD514B',.82,.08)
        elif name=='lap':
            hem((1-v)*(y1-y0)*n,X,1)
        else:
            hem((1-v)*(y1-y0)*n,X)
            color[:]*=.82
    return (KM.rgba(base),KM._normal_from_height(height,.00087),
            KM.pack_orm(np.clip(roughness,.33,.91),0.,1.))

def grab(mat,slot):
    b=mat.node_tree.nodes['Principled BSDF']; n=b.inputs[slot].links[0].from_node
    if n.type in ('NORMAL_MAP','SEPARATE_COLOR'): n=n.inputs[0 if n.type=='SEPARATE_COLOR' else 'Color'].links[0].from_node
    assert n.type=='TEX_IMAGE', (slot,n.type)
    return n

def replace(material,slot,tag,arr,path):
    img=KM.save_image('R1_'+tag,arr,str(path),'sRGB' if slot=='Base Color' else 'Non-Color')
    grab(material,slot).image=img
    return img

def fabric(path,fast=False):
    m=bpy.data.materials
    wine=m['K_Wine']
    for slot,pixels in zip(('Base Color','Normal','Roughness'),draw(2048)):
        # Spend the full 2K only on the embroidery colour. Non-colour
        # maps carry lower-frequency cloth relief and roughness at 1K.
        if slot!='Base Color':pixels=pixels.reshape(1024,2,1024,2,4).mean(axis=(1,3))
        replace(wine,slot,'Wine_'+slot.replace(' ',''),pixels,path)
    # Retain the licensed V2 leather and linen scans, change dye & finishes.
    tints={'K_Charcoal':'24252D','K_Bodice':'2B272C','K_BodiceSide':'221F25',
           'K_BodiceCenter':'28232A','K_BootLeather':'302429','K_BootPanel':'3B2D2A',
           'K_BootSole':'221B1E','K_Ivory':'D8CBB1','K_LinenEdge':'AF9880',
           'K_Leather':'4B332B','K_Brass':'A48756','K_Hair':'201C1D',
           'K_Thread':'C24B4B','K_WineDark':'511822'}
    for name,col in tints.items():
        mat=m[name]; node=grab(mat,'Base Color'); im=node.image; w,h=im.size
        color=np.zeros((h,w,4),np.float32); im.pixels.foreach_get(color.ravel())
        srgb=np.clip(color[...,:3],.0001,1)
        srgb=np.where(srgb>.0031308,1.055*srgb**(1/2.4)-.055,srgb*12.92)
        factor=srgb.mean(axis=2)
        factor=factor/np.median(factor)
        wear=1.6 if name!='K_Hair' else 1.16
        if name in ['K_WineDark','K_Thread']:
            factor=1+(KM._periodic_noise(w,80,12)-.50)*.24
        if name=='K_Brass':
            factor=1.12+(factor-1)*.76
        if name=='K_Hair':
            factor+=.14*np.sin(np.arange(w)*.96)[None,:]
        rgba=KM.rgba(rgb(col)*np.clip(1+wear*(factor-1),.49,1.97)[...,None])
        replace(mat,'Base Color',name[2:],rgba,path)
        mat.diffuse_color=C.hex_lin(col)
    wine.diffuse_color=C.hex_lin('#8E263B')
    for mat in (m['K_Leather'], m['K_Brass']):
        n=grab(mat,'Roughness'); src=n.image
        data=np.empty((src.size[1],src.size[0],4),'f')
        src.pixels.foreach_get(data.ravel())
        data[...,1]=np.clip(.78*data[...,1]+.072,.36,.67)
        if mat.name=='K_Brass': data[...,2] = np.clip(.65*data[...,2]+.12,.37,.8)
        image=KM.save_image('R1_'+mat.name[2:]+'_finish',data,str(path),'Non-Color')
        for other in m:
            if not other.use_nodes: continue
            for t in other.node_tree.nodes:
                if t.type=='TEX_IMAGE' and t.image==src:t.image=image
    # A matte, tightly woven gambeson and hose. Do NOT share the boot and
    # belt clearcoat: these layers should not read as sprayed-on patent leather.
    cloth_orm=np.ones((512,512,4),dtype='f')
    cloth_orm[...,1]=.81+.10*(KM._periodic_noise(512,117,17)-.5)
    cloth_orm[...,2]=0.
    weave=KM.save_image('R1_Gambeson_finish',cloth_orm,str(path),'Non-Color')
    for name in ('K_Charcoal','K_Bodice','K_BodiceCenter','K_BodiceSide'):
        mat=m[name]
        grab(mat,'Roughness').image=weave
        mat.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.158
    # Tint the existing licensed base in its skin UV space, staying within the
    # face island. There is no artwork overlay on the model or its renders.
    mat=m['MI_Superhero_Female']
    skin_node=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith('kg_skin_albedo'))
    original=skin_node.image
    w,h=original.size
    tint=np.zeros((h,w,4),'f')
    original.pixels.foreach_get(tint.ravel())
    raw=tint[...,:3]
    raw[:]=np.where(raw>.0031308,1.055*np.maximum(raw,0)**(1/2.4)-.055,raw*12.92)
    u,v=np.ogrid[:h,:w]
    u=u/h;v=v/w
    def glow(x,y,dx,dy): return np.exp(-(((v-x)/dx)**2+((u-y)/dy)**2)).astype('f')
    cheeks=glow(.10,.781,.047,.024)+glow(.27,.781,.047,.024)
    mouth=glow(.183,.735,.035,.011)
    skin=glow(.184,.798,.214,.19)
    raw[:]*=(1+cheeks[...,None]*np.array([.053,-.041,-.043])+
              mouth[...,None]*np.array([-.049,-.187,-.154])+
              skin[...,None]*np.array([-.023,-.07,-.032]))
    raw[:]*=(.89,.86,.84)
    skin_node.image=KM.save_image('R1_Complexion',np.clip(tint,0,1),str(path),'sRGB')
    for name,mode,level in (('K_Hair','Roughness',.41),('MI_Eyes','Roughness',.24),
                           ('MI_Eyes','Specular IOR Level',.44),('MI_Hair_2','Roughness',.52)):
        m[name].node_tree.nodes['Principled BSDF'].inputs[mode].default_value=level
    m['MI_Hair_2'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=C.hex_lin('#342326')
    for mat in (m['MI_Superhero_Female'],m['K_WineDark'],m['K_Thread']):
        for node in mat.node_tree.nodes:
            if node.type=='NORMAL_MAP': node.inputs['Strength'].default_value=.37 if mat.name.startswith('MI_') else .12
    for im in list(bpy.data.images):
        if im.users==0 and im.type=='IMAGE': bpy.data.images.remove(im)
