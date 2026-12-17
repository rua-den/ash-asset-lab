"""R17: fulled wool, folded train and recessed bronze. Live Blender MCP only.

A local dye/nap treatment for the existing garment textures and BSDFs.
No alteration of geometry, joints, clips, atlas UVs or shape keys.
"""
import bpy
import numpy as np
import math
from math import tau
assert bpy.context.screen and not bpy.app.background and bpy.types.blendermcp_server.running


def step(a,b,x):
    r=np.clip((x-a)/(b-a),0.,1.)
    return r*r*(3.-2.*r)


def gauss(x,w):
    return np.exp(-(x/w)**2)


def project_folds(u,v):
    """Read the real garment section curves in rest space, not an image overlay."""
    obj=bpy.data.objects['K_Cape_R2_Seamed']
    m=obj.data
    xs,ys,zs=np.zeros((3,36,43),'f')
    uz=np.zeros(43,'f')
    vz=np.zeros(36,'f')
    uv=m.uv_layers.active.data
    uu,vv=np.unique(np.round([k.uv.x for k in uv],6)),np.unique(np.round([k.uv.y for k in uv],6))
    assert len(uu)==43 and len(vv)==36
    for loop in m.loops:
        U,V=uv[loop.index].uv
        a,b=np.argmin(abs(uu-U)),np.argmin(abs(vv-V))
        pt=m.vertices[loop.vertex_index].co
        xs[b,a],ys[b,a],zs[b,a]=pt*1000.
        uz[a]=U
        vz[b]=V
    assert zs.min()>341. and np.all(np.diff(uz)>0.) and np.all(np.diff(vz)>0.)
    y=np.pad(ys,((0,0),(6,6)),mode='reflect')
    def filterrow(r):
        seq=np.exp(-((np.arange(-6,7)/r)**2))
        seq/=sum(seq)
        return np.vstack([np.convolve(y0,seq,'valid') for y0 in y])
    crimp=filterrow(.84)-filterrow(4.8)
    crimp=np.clip(crimp/(4.+np.ptp(crimp,axis=1,keepdims=True)*.52),-.95,.95)
    warped=np.vstack([np.interp(u[0],uz,c) for c in crimp])
    return np.stack([np.interp(v[:,0],vz,c) for c in warped.T],axis=1)


def finish(label,new,kind,repeat,strength):
    m=bpy.data.materials[label]
    node=m.node_tree.nodes
    tex=next(n for n in node if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB')
    bsdf=next(n for n in node if n.type=='BSDF_PRINCIPLED')
    old=tex.image
    w,h=old.size
    a=np.empty((h,w,4),'f')
    old.pixels.foreach_get(a.ravel())
    c=a[:,:,:3]
    x0,x1,y0,y1=0,w,0,h
    if kind=='cap':
        x0,x1,y0,y1=816,1449,305,990
    if kind=='train':
        x1=471
    J,I=np.mgrid[y0:y1,x0:x1].astype('f')
    u=(I+.5)/w;v=(J+.5)/h
    active=c[y0:y1,x0:x1]
    raw=active.copy()
    # Cloth, smut and worn edges are carried entirely in the existing UVs.
    # Eliminate the flat saturated red in the shadows without greying out gold.
    rng=np.random.default_rng(171040+repeat)
    fleck=rng.standard_normal(I.shape,dtype='f')
    if kind=='brass' or kind=='button':
        p=np.sin(tau*(4.24*u+.43*np.cos(6.7*v)))+.55*np.sin(tau*(3.*v+.9*u))
        shade=.627+.050*p+.025*fleck+.038*np.sin(22.*u+39.*v)
        glaze=.023*step(-.8,-1.46,p)
        if kind=='brass':
            # Select the original relief by value, not a new stamped ring.
            high=step(.358,.535,active[:,:,0])
            shade+=.30*high
        else:
            rim=step(.53,.66,np.hypot((u-.5)/.245,(v-.5)/.358))
            shade+=.191*rim
        active[:]=raw*shade[...,None]*[1.,1.055,1.17]+glaze[...,None]*[.18,.46,.66]
        bsdf.inputs['Metallic'].default_value=.575 if kind=='brass' else .343
        bsdf.inputs['Roughness'].default_value=.558 if kind=='brass' else .697
        bsdf.inputs['Specular IOR Level'].default_value=.275 if kind=='brass' else .183
    else:
        r=raw[:,:,0]
        wool=step(.03,.147,r)*step(.61,.344,raw[:,:,1]/np.maximum(.012,r))
        X=I*.205+.07*np.sin(J*.121)+.047*np.cos(I*.162+J*.041)
        Y=J*.193+.043*np.cos(J*.258-I*.032)+.1*np.sin(I*.069)
        braid=np.sin(tau*(X-.397*Y+.06*np.sin(tau*Y)))
        tow=np.sin(tau*(.364*X+Y+.083*braid))
        tuft=np.sin(.19*I-.231*J+.44*np.sin(.044*J))
        pile=.045*braid+.032*tow+.021*tuft+.043*fleck
        # Long, low-frequency drape lines, dusting on tips and valleys.
        dyes=[.986,1.178,1.103]
        level=1.+pile*.97
        edge=np.zeros_like(wool)
        if kind=='train':
            fold=project_folds(u,v)
            depth=step(.06,.285,v)
            # Dim sheltered valleys while retaining the actual embroidered
            # lance and stitches in the unmasked layer of the original.
            level+=depth*(.117*fold-.306*step(-.08,-.89,fold))-.09
            level-=.12*step(.274,.016,v)
            level+=.04*np.sin(31.*u+.96*np.sin(4.*v))
            edge+=.050*step(.94,.981,v)*step(.29,.84,fold)
            dyes=[1.,1.145,1.09]
        elif kind=='cap':
            mid=abs(u-.7799)
            crown=step(.235,.38,v)*step(.62,.475,v)
            # Hand-cut double seam. Follow the existing center join.
            level+=crown*(-.105*gauss(mid,.00175)+.05*gauss(mid-.00615,.0031))
            whisk=v-.246-.006*np.sin(u*39.)-.007*np.sin(68.*u)
            level+=.052*gauss(whisk,.006)-.12*gauss(whisk-.012,.005)
            flank=step(.024,.104,mid)*step(.184,.144,mid)
            swell=v-.356-.095*flank-.026*np.sin(21.*u+1.25)
            level+=flank*(.08*gauss(swell,.014)-.11*gauss(swell+.012,.007))
            edge+=.044*gauss(v-.231,.006)
            dyes=[.978,1.161,1.085]
        elif kind=='mantle':
            # Tension trails and pressure marks under the back clasp,
            # fading across the rolled hem rather than parallel stripes.
            t=u+.103*v+.007*np.sin(20.*v)
            level+=.032*np.sin(tau*(7.*t+.113*np.sin(13.*v)))
            level+=.065*gauss(v-.917,.027)-.128*gauss(v-.862,.016)
            level-=.148*step(.64,.029,v)
            edge+=.027*gauss(v-.942,.019)
            dyes=[1.023,1.173,1.087]
        elif kind=='cowl':
            level+=.067*step(.34,.104,r)
            level+=.027*np.sin(tau*(7.5*u+.18*np.cos(21.*v)))
            dyes=[1.010,1.161,1.108]
        elif kind=='lap':
            level-=.065*gauss(v-.812,.033)
        filled=raw*dyes*level[...,None]+edge[...,None]*[.98,.66,.44]
        filled+=np.maximum(pile-.069,0.)[...,None]*[.159,.135,.092]
        active[:]=raw+(filled-raw)*wool[...,None]
        if kind!='train':
            bsdf.inputs['Roughness'].default_value=.917
        bsdf.inputs['Specular IOR Level'].default_value=.095 if kind!='train' else .073
        normal=next(k for k in node if k.type=='NORMAL_MAP')
        normal.inputs['Strength'].default_value=strength
    image=bpy.data.images.new('KGR_R17_'+new+'_Color',w,h,alpha=False,float_buffer=False)
    image.colorspace_settings.name='sRGB'
    # A very small quantization on wide swatches limits unnecessary PNG growth.
    if kind!='button' and kind!='brass':
        levels=85. if kind in ('train','mantle','lap') else 127.5
        active[:]=np.round(np.clip(active,0.,.996)*levels)/levels
    image.pixels.foreach_set(np.clip(a,0.,1.).ravel())
    image.update()
    image.file_format='PNG'
    image.pack()
    tex.image=image
    node.active=tex
    m.name='KGR_R17_'+new
    print('R17_MCP_DYE',label,m.name,old.packed_file.size,image.packed_file.size)


for job in (
    ('KGR_R14_MerlotSpearworkB','Claret','train',1,.91),
    ('KGR_R15_Arc','Coif','cap',2,.293),
    ('KGR_R15_Mantle','Fald','mantle',3,.514),
    ('KGR_R15_Return','Velvet','cowl',4,.449),
    ('KGR_R15_Port','Lap','lap',5,.457),
    ('KGR_R15_Rosette','Rosette','brass',6,None),
    ('KGR_R13_AgedStud','Verdigris','button',7,None),
):
    finish(*job)
bpy.context.view_layer.update()
