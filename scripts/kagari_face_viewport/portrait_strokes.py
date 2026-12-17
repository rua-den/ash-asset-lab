"""Hand-guided fine side locks and softened fabric motifs in the R5 live portrait."""
import bpy,bmesh,math
import numpy as np
from pathlib import Path
from mathutils import Vector

ns=bpy.app.driver_namespace
OUT=Path(bpy.data.filepath).parent

def polish_edges():
    ob=bpy.data.objects['K_Hair']
    src=ns.get('R5-hair-pre-sweep')
    if src is None:
        src=ob.data.copy()
        ns['R5-hair-pre-sweep']=src
    me=src.copy()
    bm=bmesh.new();bm.from_mesh(me)
    uv=bm.loops.layers.uv.active
    deform=bm.verts.layers.deform.verify()
    head=ob.vertex_groups['Head'].index
    # Each piece follows the pre-existing front-to-nape sweeps, and remains
    # fully bound to the original Head joint. Drop tiny overlapping paper
    # tips in favor of a few sweeping, layerable curves.
    cut=[0,.2,.5,.8,1.]
    guides=[
      ((46,-75,1721),(69,-80,1700),(71,-81,1651),(55,-75,1641),5.4),
      ((59,-60,1708),(67,-79,1674),(84,-69,1639),(62,-68,1615),8.2),
      ((61,-57,1691),(69,-77,1662),(84,-69,1612),(59,-61,1595),9.4),
      ((65,-46,1676),(84,-68,1629),(81,-61,1584),(64,-41,1581),11.0),
      ((72,-33,1669),(87,-49,1623),(87,-38,1575),(76,-23,1561),11.2),
      ((69,-22,1675),(87,-37,1625),(87,-29,1573),(69,-7,1556),13.6),
      ((79,-9,1648),(93,-10,1604),(80,6,1568),(67,19,1546),8.2)
    ]
    for sign in (-1,1):
        for j,(*path,w) in enumerate(guides):
            if sign==1 and j==0: continue
            shift=sign*.6+j%3*.72
            guide=[Vector((sign*x,y+shift,z+shift)) for x,y,z in path]
            def p(t):
                a,b,c,d=guide
                return a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3
            rows=[]
            for k in range(9):
                t=k/8.; pt=p(t)
                tangent=(p(t+.002)-p(t-.002)).normalized()
                radial=Vector((sign*(.49+j*.12),-1.+.10*j,.06)).normalized()
                span=tangent.cross(radial).normalized();front=span.cross(tangent).normalized()
                taper=(.38+.62*min(1.,t*6.5))*(1-.99*t**1.76)
                row=[]
                for s in cut:
                    a=2*s-1
                    coord=pt+span*(a*w*.5*taper)+front*(.62*(1-a*a)*taper)
                    v=bm.verts.new(coord*.001);v[deform][head]=1.
                    row.append(v)
                rows.append(row)
            for i in range(8):
                for k in range(4):
                    seq=[(i,k),(i,k+1),(i+1,k+1),(i+1,k)]
                    f=bm.faces.new([rows[x][y] for x,y in seq]);f.smooth=True
                    for l,(x,y) in zip(f.loops,seq):l[uv].uv=(cut[y],1-x/8.)
    bm.normal_update()
    bm.to_mesh(me);bm.free()
    if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
    ob.data=me
    me.update()
    print('Hair with overlaid S-shaped framing locks:',len(me.vertices))

def dye(base, name, mode):
    h,w=base.size[1],base.size[0]
    src=np.array(base.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1].copy()
    rgb=src[...,:3];r,g,b=[rgb[:,:,i].copy() for i in range(3)]
    # Green crown seam and orange stamp use very different hues than woven wine.
    if mode=='hood':
        mask=np.clip((g-r*.65)/.16,0,1)*np.clip((g-b*1.06)/.12,0,1)
        rgb[:]=rgb*(1-mask[...,None])+(r*.18+.04)[...,None]*np.array([1.,.30,.33])*mask[...,None]
    else:
        mask=np.clip((g-r*.58)/.13,0,1)*np.clip((g-b*.94)/.18,0,1)
        lum=np.clip(r*.43,.035,.18)
        rgb[:]=rgb*(1-mask[...,None])+np.array([1.,.31,.35])*lum[...,None]*mask[...,None]
        rgb*=np.array([.91,.82,.85])
    img=bpy.data.images.get(name) or base.copy();img.name=name
    img.pixels.foreach_set(np.clip(src,0,1)[::-1].ravel());img.update()
    img.filepath_raw=str(OUT/(name+'.png'));img.file_format='PNG';img.save();img.pack()
    return img

def weather():
    ob=bpy.data.objects['K_Hood']
    m=ob.data.materials[0]
    node=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    src=bpy.data.images['Kagari_R5_HoodWeave']
    node.image=dye(src,'Kagari_R5_HoodDye','hood')
    for obname in ('KGR_V4_Three_Panel_Mantle','K_MantleLap'):
        ob=bpy.data.objects[obname]
        p=ob.data.materials[0]
        tx=next(n for n in p.node_tree.nodes if n.type=='TEX_IMAGE' and n.name=='Image Texture')
        src=bpy.data.images['KGR_Look_WineOuter_Albedo']
        tx.image=dye(src,'Kagari_R5_LapelDye','lapel')
        m=ob.data.materials[-1]
        n=next(n for n in m.node_tree.nodes if n.type=='MIX')
        # Re-tint the lapel's binding only, never the base costume or its palette.
        n.inputs[6].default_value=(.21,.077,.046,1.)

polish_edges()
weather()
bpy.context.view_layer.update()
