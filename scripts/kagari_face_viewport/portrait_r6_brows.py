"""Paint brow fibers onto the existing skinned mesh; retain the lash topology."""
import bpy, math
from pathlib import Path
from collections import defaultdict
import numpy as np
from mathutils import Vector
ns=bpy.app.driver_namespace
def streams(me):
    adj=defaultdict(set);seen=set()
    for e in me.edges:
        a,b=e.vertices;adj[a].add(b);adj[b].add(a)
    for v in me.vertices:
        if v.index in seen:continue
        now=[v.index]; q=now.copy();seen.add(v.index)
        while q:
            for i in sorted(adj[q.pop()]-seen):
                q.append(i);now.append(i);seen.add(i)
        yield now

def brow_material():
    o=bpy.data.objects['Eyebrows'];me=o.data
    org=ns['r6-origin-Eyebrows']
    brows=set(i for group in streams(me) if len(group)>3 and min(org[i].z for i in group)>1.662 for i in group)
    # Keep the new paint on TEXCOORD_0 for Godot portability.
    # Eyebrows had no texture before this pass, so their first UV map is free.
    old=me.uv_layers.get('PortraitGazeUV')
    if old is not None: me.uv_layers.remove(old)
    uv=me.uv_layers[0]
    assert len(brows)==200
    for l in me.loops:
        i=l.vertex_index
        x,y,z=tuple(a*1000 for a in me.vertices[i].co)
        r=abs(x)
        u=max(.015,min(.985,(r-9.)/54.))
        if i in brows:
            z0=1667.4+7.2*math.exp(-((r-37.)/21.4)**2)
            v=.70+.276*max(-1.,min(1.,(z-z0)/8.8))
        else:
            v=.16+.10*max(-1.,min(1.,(z-1658)/9))
        uv.data[l.index].uv=(u,v)
    size=256; yy,xx=np.mgrid[:size,:size]
    u=xx/size;v=1-yy/size
    # Smooth near brow root, directional fibers with small natural clumps.
    wiggle=.012*np.sin(u*38+v*5)
    d= u+.31*(v-.72) + wiggle
    rng=np.random.default_rng(911)
    hair=.038*np.cos(2*math.pi*d*39)+.019*np.cos(2*math.pi*d*83)+.014*np.sin(2*math.pi*d*11)
    cloth=.085+hair*(.4+.6*np.sin(math.pi*u)**2)
    wear=.04*(np.sin(u*math.pi*6+.5)*.5+.5)
    fiber=(cloth + wear)*np.clip((v-.32)/.18,0,1)
    lash= .054+.014*np.sin(u*13)*np.sin(2*math.pi*v*3)
    bmask=np.clip((v-.33)/.18,0,1)
    rgb=(fiber + lash*(1-bmask))[...,None]*np.array([1.13,.88,.70])
    img=bpy.data.images.get('Kagari_R6_GazeFibers') or bpy.data.images.new('Kagari_R6_GazeFibers',size,size,alpha=True)
    rgba=np.concatenate((rgb,np.ones((size,size,1))),axis=-1).astype(np.float32)
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.update()
    img.filepath_raw=str(Path(bpy.data.filepath).parent/(img.name+'.png'))
    img.file_format='PNG'
    img.save();img.pack()
    m=me.materials[0]
    n=m.node_tree
    p=next(a for a in n.nodes if a.type=='BSDF_PRINCIPLED')
    u=n.nodes.get('Portrait UV') or n.nodes.new('ShaderNodeUVMap')
    u.name='Portrait UV';u.uv_map=uv.name
    tx=n.nodes.get('Portrait Fibers') or n.nodes.new('ShaderNodeTexImage')
    tx.name='Portrait Fibers';tx.image=img
    n.links.new(u.outputs['UV'],tx.inputs['Vector'])
    n.links.new(tx.outputs['Color'],p.inputs['Base Color'])
    print('R6 non-metallic brow and lash atlas:',img.size[:], img.packed_file.size)

brow_material()
bpy.context.view_layer.update()
