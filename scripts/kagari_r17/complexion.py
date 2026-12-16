"""Kagari R17: local matte portrait finish on exact R16. Actual Blender MCP only.
No reference pixels, no simulated light, no edits to the mesh or shared hand texels.
"""
import bpy
import numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running

def r17_complexion(rough=True):
    S=bpy.context.scene
    m=S.objects['Superhero_Female'].data.materials[0]
    assert m.name=='KGR_R16_HandsAndFace'
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    assert not bs.inputs['Roughness'].is_linked and abs(bs.inputs['Roughness'].default_value-.58)<1e-6
    assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0
    def g(v,w):return np.exp(-(v/w)**2)
    def s(a,b,q):
        t=np.clip((q-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)
    def get(source,color):
        n=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name==color)
        assert n.image.name.startswith(source) and n.image.size[:]==(2048,2048),n.image.name
        p=np.empty((2048,2048,4),np.float32)
        n.image.pixels.foreach_get(p.ravel())
        return n,p[::-1].copy()
    def pack(owner,p,name,color):
        h,w=p.shape[:2]
        im=bpy.data.images.new('KGR_R17_'+name,width=w,height=h,alpha=True)
        im.colorspace_settings.name=color
        im.pixels.foreach_set(np.clip(p[::-1],0.,1.).astype('f').ravel())
        im.update();im.file_format='PNG';im.pack();owner.image=im
        print(im.name,im.packed_file.size)
    color,alb=get('KGR_R16_PortraitWithHandsColor','sRGB')
    relief,nrm=get('KGR_R16_PortraitRelief','Non-Color')
    x0,x1,y0,y1=167,596,305,638
    y,x=np.mgrid[y0:y1,x0:x1]
    r=np.abs(x-376.3)
    U=alb[y0:y1,x0:x1,:3];Q=U.copy()
    V=nrm[y0:y1,x0:x1,:3]
    past=U@np.array([.2126,.7152,.0722])
    gate=s(x0,198,x)*s(x1,555,x)*s(y0,338,y)*s(y1,605,y)
    # Mask only the exposed natural skin. Factor locally darkens midtone
    # pigmentation, retains granular texture and does not bake the key light.
    t=np.clip((y-399)/72.,0.,1.)
    scar_x=274.9-48.8*t-8.67*np.sin(t*np.pi*.95)+.91*np.sin(t*15.5)+.29*np.sin(t*32.)-12.5*s(.39,.96,t)
    scar_zone=g(x-scar_x,7.)*g(y-435.,26.8)
    cheek=g(r-98.,66.)*g(y-440.,53.)*(1.-.82*scar_zone)
    jaw=g(r-63.,48.)*g(y-554.,47.)*(.5+.5*s(y0,y0+45.,y))
    nose=g(r-7.,38.)*g(y-433.,62.)
    skin=np.clip(.47*cheek+.23*jaw+.23*nose,0.,1.)*s(.315,.59,past)
    Q-=skin[...,None]*np.array([.058,.075,.062])
    # Oxidized/healed chevron reads as stained tissue, not orange
    # edge lighting. Keep the R16 scar path and feather just the kerf.
    healed=s(.027,.14,t)*s(.983,.75,t)*g(x-scar_x-.12,2.03+.48*np.sin(np.pi*t)**.9)
    halo=s(.045,.23,t)*s(.955,.71,t)*g(x-scar_x+.62,4.29)
    Q-=healed[...,None]*np.array([.039,.032,.027])
    Q-=halo[...,None]*np.array([.008,.003,.000])
    # Replace the hard dark baked pigment in the sharp upper notch
    # by a softly blended local contour, without changing occlusion geometry.
    dx=r-24.9
    low_nostril=g(dx,11.7)*g(y-467.8,8.7)
    rim_nostril=g(dx-9.,12.1)*g(y-465.2,11.3)
    deep_taper=g(dx-1.7,7.4)*g(y-(470.1+.010*dx*dx),1.73)
    bridge=g(r-6.7,27.6)*g(y-418.0,48.3)
    tip=g(r-6.0,24.6)*g(y-448.0,16.2)
    Q+=low_nostril[...,None]*np.clip(.55-past,0.,.37)[...,None]*np.array([.318,.272,.224])
    Q+=rim_nostril[...,None]*np.clip(.51-past,0.,.24)[...,None]*np.array([.074,.077,.071])
    Q-=deep_taper[...,None]*np.array([.007,.009,.008])
    Q-=(.55*bridge+.64*tip)[...,None]*s(.49,.66,past)[...,None]*np.array([.018,.020,.016])
    phil_tops=g(r-10.0,11.6)*g(y-495.3,17.9)
    phil_scaffold=g(r,13.8)*g(y-494.0,13.1)
    Q+=phil_scaffold[...,None]*np.clip(.475-past,0.,.27)[...,None]*np.array([.135,.125,.103])
    Q-=phil_tops[...,None]*s(.45,.68,past)[...,None]*np.array([.013,.014,.012])
    lidcurve=390.6-.0084*(r-96.3)**2
    lower=g(y-lidcurve-3.25,3.7)*g(r-92.3,34.6)
    lowcore=g(y-lidcurve-.7,1.52)*g(r-93.5,34.3)
    Q+=lower[...,None]*np.clip(.50-past,0.,.21)[...,None]*np.array([.111,.103,.092])
    Q+=lowcore[...,None]*np.array([.005,.003,.002])
    U[:]=U+gate[...,None]*(Q-U)
    pack(color,alb,'PortraitWithHandsColor','sRGB')
    vector=2.*V-1.
    softened=vector.copy()
    weight=np.clip(.48*low_nostril+.23*rim_nostril+.29*tip+.17*bridge+.51*phil_scaffold+.26*lower+.13*lowcore,0.,.61)*gate
    softened[:,:,:2]*=(1.-weight)[...,None]
    softened/=np.maximum(1e-8,np.linalg.norm(softened,axis=2))[:,:,None]
    V[:]=V+np.clip(4.*weight,0.,1.)[...,None]*(.5+.5*softened-V)
    pack(relief,nrm,'PortraitRelief','Non-Color')
    if rough:
        H=512
        ty,tx=np.mgrid[:H,:H];ty=ty*4.+1.5;tx=tx*4.+1.5
        ax=np.abs(tx-376.3)
        nasal=g(ax-7.,31.7)*g(ty-432.0,55.3)
        tip=g(ax-7.,24.1)*g(ty-450.1,25.)
        nostril=g(ax-25.,16.6)*g(ty-469.,14.5)
        cheeks=g(ax-86.,57.3)*g(ty-435.,49.5)
        phil=g(ax-10.,17.)*g(ty-493.,21.2)
        mask=s(162,197,tx)*s(598,554,tx)*s(307,342,ty)*s(614,559,ty)
        r255=170.+np.clip(16.*nasal+55.*tip+11.*nostril+19.*cheeks+22.*phil,0.,73.)*mask
        r255=np.rint(r255).astype(np.float32)
        rgba=np.zeros((H,H,4),np.float32)
        rgba[...,0]=1.;rgba[...,1]=r255/255.;rgba[...,3]=1.
        tex=nt.nodes.new('ShaderNodeTexImage');tex.label='R17 cheek and nasal roughness only'
        tex.location=(-640,-350);tex.interpolation='Linear'
        sep=nt.nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';sep.location=(-420,-350)
        mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-240,-350)
        mul.inputs[1].default_value=bs.inputs['Roughness'].default_value*1.5
        nt.links.new(tex.outputs['Color'],sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'],mul.inputs[0])
        nt.links.new(mul.outputs[0],bs.inputs['Roughness'])
        zero=nt.nodes.new('ShaderNodeMath');zero.operation='MULTIPLY';zero.location=(-240,-535)
        zero.inputs[1].default_value=0.
        nt.links.new(sep.outputs['Blue'],zero.inputs[0])
        nt.links.new(zero.outputs[0],bs.inputs['Metallic'])
        pack(tex,rgba,'PortraitMatteRM','Non-Color')
        print('R17 G min/max/corrected texels',float(r255.min()),float(r255.max()),int((r255!=170.).sum()))
    m.name='KGR_R17_HandsAndFace'
    bpy.context.view_layer.update()
r17_complexion(rough=globals().get('R17_USE_LOCAL_ROUGHNESS',True))
