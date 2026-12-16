"""Contour, panel relief and surface-local tuning against the original Goal V1."""
from pathlib import Path
from math import exp,sin,pi
import json
import numpy as np
import bpy
import kg_materials as M
import kg_common as C

EDITS={}

def blend(a,b,v):
    z=max(0.,min(1.,(v-a)/(b-a)))
    return z*z*(3-2*z)
def band(a,b,c,d,v):
    return blend(a,b,v)*blend(d,c,v)
def dilation(p,mask,z=0.,y=0.,x=0.):
    p.x+=x*mask;p.y+=y*mask;p.z+=z*mask
def each(obj,func):
    me=bpy.data.objects[obj].data
    mx=0.
    collar_brass={i for face in me.polygons if me.materials[face.material_index].name=='K_Brass' for i in face.vertices} if obj=='K_Collar' else set()
    for v in me.vertices:
        p=v.co;old=p.copy()
        if obj=='K_Collar' and v.index in collar_brass:continue
        func(p,v.index)
        mx=max(mx,(p-old).length)
    me.update()
    EDITS[obj]={'max_shift_m':round(mx,6),'vertices':len(me.vertices)}

def dye(out,obj,src,tag,scale,rough=None,spec=None):
    me=bpy.data.objects[obj].data
    ids=[i for i,base in enumerate(me.materials) if base.name==src]
    assert len(ids)==1,(obj,src)
    name='KGR_Look_'+tag
    dst=bpy.data.materials.get(name)
    if dst is None:
        dst=me.materials[ids[0]].copy();dst.name=name
        bs=next(n for n in dst.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        c=bs.inputs['Base Color']
        tint=np.array(scale,dtype='f')
        if c.is_linked:
            tex=c.links[0].from_node
            assert tex.type=='TEX_IMAGE' and tex.image.colorspace_settings.name=='sRGB'
            im=tex.image
            w,h=im.size
            rgb=np.empty((h,w,4),dtype='f')
            im.pixels.foreach_get(rgb.ravel())
            assert not im.is_float
            px=rgb[:,:,:3]
            px[:]=np.clip(px*tint[None,None,:],0.,1.)
            tex.image=M.save_image(name+'_Albedo',rgb,str(out),'sRGB')
        else:
            old=list(c.default_value)
            def f(v,t): return max(0.,min(1.,v*(t**2.2)))
            c.default_value=tuple(f(v,t) for v,t in zip(old[:3],scale))+(old[3],)
        for i,k in enumerate(scale[:3]):dst.diffuse_color[i]=min(1.,dst.diffuse_color[i]*k**2.2)
        for slot,value in [('Roughness',rough),('Specular IOR Level',spec)]:
            if value is None:continue
            for line in list(bs.inputs[slot].links):dst.node_tree.links.remove(line)
            bs.inputs[slot].default_value=value
    me.materials[ids[0]]=dst

def hood(p,i):
    x,y,z=p
    # Lower forward brow overhang moved rearward just above the fringe so
    # facial framing is more open, while retaining the burgundy corner lips.
    peak=band(1.620,1.682,1.751,1.794,z)*blend(.060,-.081,y)
    p.y+=.043*peak
    p.z+=.005*peak
    p.x*=1-.074*band(1.489,1.537,1.675,1.747,z)*blend(.125,-.022,y)
    back=band(1.615,1.691,1.756,1.801,z)*blend(.054,.215,y)
    p.y-=.016*back
    p.z-=.008*back

def collar(p,i):
    x,y,z=p
    # Compress the dominant forward roll; thinning, not deleting the collar.
    front=blend(.047,-.116,y)*band(1.373,1.442,1.505,1.577,z)
    p.y+=.009*front
    p.z-=.010*front
    p.x*=1-.065*front

def mantle(p,i):
    x,y,z=p
    outer=blend(.129,.230,abs(x))
    front=blend(.106,-.077,y)
    hip=blend(1.508,1.330,z)
    p.x*=1-.053*outer*front
    p.z+=.028*outer*front*hip
    p.y-=.009*front*hip*(1-outer)
    p.z+=.007*front*hip*(1-outer)*exp(-((x+.062)/.061)**2)

def tailor(p,i):
    x,y,z=p
    f=blend(-.022,-.145,y)*band(1.10,1.22,1.38,1.43,z)
    p.y-=f*(.002+.0022*(sin(24*x)**2))
def modest_sprint_volume():
    ob=bpy.data.objects['K_Cape']
    k=ob.data.shape_keys.key_blocks['V12_FastCurtain']
    assert len(k.data)==1548
    dr=0.
    for i in range(len(k.data)):
        y,x=divmod(i,43)
        row=min(y,30)/30.
        side=(x-21)/21.
        f=band(.30,.56,.87,1.18,row)*(abs(side)**.88)
        p=k.data[i].co
        p.z-=.052*f
        p.y+=.025*f
        p.x+=.015*side*f
        dr=max(dr,.052*f)
    ob.data.update()
    EDITS['K_Cape']={'sprint_morph_only':'V12_FastCurtain','max_extra_drop_m':round(dr,6)}

def apply(out):
    assets=out/'packed-look'
    each('K_Hood',hood);each('K_Collar',collar)
    each('K_Mantle',mantle);each('K_MantleLap',mantle)
    each('K_Tailoring',tailor)
    modest_sprint_volume()
    for o in ('K_Hood','K_Collar','K_Mantle','K_MantleLap'):
        dye(assets,o,'K_Front_WineOuter','WineOuter',(1.075,.856,.890),.88,.21)
    for o in ('K_Mantle','K_MantleLap'):
        dye(assets,o,'K_Front_BoundEdging','WarmBinding',(1.12,.984,.87),.84,.185)
    for o in ('K_Collar','K_Wraps'):
        dye(assets,o,'K_Ivory','OldLinen',(.876,.816,.752),.88,.185)
        dye(assets,o,'K_LinenEdge','OldLinenEdge',(.87,.812,.764),.91,.16)
    for o in ('K_Outfit','K_TunicPanels'):
        dye(assets,o,'K_Front_Charcoal','WarmMain',(1.19,1.090,1.012),.87,.20)
    for old,n,scale,rr in [
        ('K_Front_Bodice','Panel',(1.17,1.101,1.025),.89),
        ('K_Front_BodiceSide','Side',(1.19,1.115,1.029),.88),
        ('K_Front_BodiceCenter','Placket',(1.26,1.179,1.07),.88)]:
        dye(assets,'K_Tailoring',old,n,scale,rr,.21)
    for o in ('K_Filigree','K_Tailoring'):
        dye(assets,o,'K_Front_TailoringThread','GarnetThread',(1.29,1.09,1.018),.83,.19)
    dye(assets,'K_Filigree','K_Front_CrossThread','CrossGarnet',(1.24,1.075,.97),.84,.19)
    dye(assets,'K_TrouserDetail','K_BodiceSide','KneeInset',(1.22,1.12,1.014),.88,.19)
    for old,n,col in [('K_BootLeather','WornBoot',(1.19,1.119,1.03)),('K_BootPanel','Shaft',(1.28,1.15,1.05))]:
        dye(assets,'K_Boots',old,n,col,None,.40)
    dye(assets,'K_BootWelts','K_Leather','Welt',(1.20,1.124,1.02),None,.32)
    (out/'look-edit.json').write_text(json.dumps(EDITS,indent=2)+'\n')
    print('KGR_LOOK_EDITS',json.dumps(EDITS),flush=True)
