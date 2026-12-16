"""Cloak-only continuous rolled hem and baked yarn/surface finish."""
from pathlib import Path
import sys
import bpy,numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari'))
import kg_materials as M

# Physical local roll: (along original downward meridian, inward thickness).
# One covering surface around the folded edge; there is no duplicated lining.
HEM_PROFILE=((.00130,.00042),(.00212,.00130),(.00178,.00242),(.00048,.00312),(-.00480,.00349))
NX=43
CORE=43*31

def normalize(q):
    return q / np.maximum(1e-10,np.linalg.norm(q,axis=1,keepdims=True))

def rolled_coordinates(ar):
    assert ar.shape==(CORE,3)
    edge=ar[-NX:]
    last=ar[-2*NX:-NX]
    direction=normalize(edge-last)
    lateral=normalize(np.vstack((edge[1]-edge[0],edge[2:]-edge[:-2],edge[-1]-edge[-2])))
    out=normalize(np.cross(lateral,direction))
    return np.vstack([ar]+[edge+dt*direction-dn*out for dt,dn in HEM_PROFILE]).astype('f')

def roll(c):
    old=c.data
    ks=old.shape_keys
    names=[x.name for x in ks.key_blocks]
    def co(k):
        v=np.empty((len(k.data),3),dtype='f');k.data.foreach_get('co',v.ravel());return v
    arrays={k.name:rolled_coordinates(co(k)) for k in ks.key_blocks}
    original=[tuple(p.vertices) for p in old.polygons]
    faces=original.copy()
    assert len(original)==1260
    # Check ordinal winding at the last original quad so the new rollover
    # meets the existing face orientation and is not a coplanar overlay.
    last=set(range(CORE-NX,CORE))
    face=next(p for p in original if CORE-2 in p and CORE-1 in p)
    winding=any(a==CORE-2 and b==CORE-1 for a,b in zip(face,face[1:]+face[:1]))
    for j in range(len(HEM_PROFILE)):
        a=CORE+(j-1)*NX;b=a+NX
        for i in range(NX-1):
            order=(a+i,a+i+1,b+i+1,b+i)
            faces.append(order[::-1] if winding else order)
    tex=old.uv_layers.active.uv
    original_uv=[[tuple(tex[i].vector)for i in p.loop_indices] for p in old.polygons]
    edge_uv={}
    for p in old.polygons:
        for l in p.loop_indices:
            idx=old.loops[l].vertex_index
            if idx in last:edge_uv[idx]=tuple(tex[l].vector)
    assert len(edge_uv)==43
    weights=[[(g.group,g.weight)for g in v.groups]for v in old.vertices]
    groups=[g.name for g in c.vertex_groups]
    anim=[]
    for t in ks.animation_data.nla_tracks:
        a,=t.strips
        state={q:getattr(a,q)for q in ('frame_start','frame_end','action_frame_start','action_frame_end',
             'repeat','scale','influence','extrapolation','blend_type','blend_in','blend_out','use_auto_blend')}
        anim.append((t.name,t.mute,a.name,a.action,a.action_slot,state))
    mesh=bpy.data.meshes.new('K_Cape_V12_Rolled_Seam')
    mesh.from_pydata(arrays['Basis'].tolist(),[],faces)
    mesh.update()
    mesh.materials.append(old.materials[0])
    c.data=mesh
    if not c.vertex_groups:
        for n in groups:c.vertex_groups.new(name=n)
    assert groups==[g.name for g in c.vertex_groups]
    for j in range(len(mesh.vertices)):
        lookup=j if j<CORE else (j-CORE)%NX+CORE-NX
        for l,w in weights[lookup]:c.vertex_groups[l].add([j],w,'REPLACE')
    uv=mesh.uv_layers.new(name=old.uv_layers.active.name)
    for p in mesh.polygons:
        p.use_smooth=True
        for j,l in enumerate(p.loop_indices):
            if p.index<len(original):
                v=original_uv[p.index][j]
            else:
                idx=mesh.loops[l].vertex_index
                if idx<CORE:v=edge_uv[idx]
                else:
                    r=(idx-CORE)//NX
                    x,y=edge_uv[(idx-CORE)%NX+CORE-NX]
                    # Turn onto the darker folded fabric while preserving the
                    # main stitched edge and its existing texel alignment.
                    v=(x,y-(.0006,.0014,.0021,.0032,.0068)[r])
            uv.uv[l].vector=v
    for name in names:
        key=c.shape_key_add(name=name,from_mix=False)
        key.data.foreach_set('co',arrays[name].ravel())
    data=mesh.shape_keys.animation_data_create()
    for tname,ismute,n,a,slot,st in anim:
        t=data.nla_tracks.new();t.name=tname
        z=t.strips.new(n,int(st['frame_start']),a)
        z.action_slot=slot
        for q in ('action_frame_start','action_frame_end','repeat','scale','blend_type','extrapolation',
                  'influence','blend_in','blend_out','use_auto_blend','frame_start','frame_end'):
            if abs(getattr(z,q)-st[q])<1e-6 if isinstance(st[q],float) else getattr(z,q)==st[q]:
                continue
            setattr(z,q,st[q])
        assert all((abs(getattr(z,q)-want)<3e-5 if isinstance(want,float) else getattr(z,q)==want)
                    for q,want in st.items()),tname
        t.mute=ismute
    mesh.update()
    print('V12_HEM',len(mesh.vertices),len(mesh.polygons),len(HEM_PROFILE),flush=True)
    return mesh

def baked(c,out):
    mat=c.data.materials[0].copy()
    mat.name='K_Cape_V12_Burgundy_Weave'
    tree=mat.node_tree
    bs=tree.nodes.get('Principled BSDF')
    color=bs.inputs['Base Color'].links[0].from_node
    norm=bs.inputs['Normal'].links[0].from_node
    assert norm.type=='NORMAL_MAP'
    old=color.image
    W,H=old.size
    assert (W,H)==(2048,2048)
    data=np.empty((H,W,4),dtype='f');old.pixels.foreach_get(data.ravel())
    y,x=np.ogrid[:H,:W]
    # Byte sRGB inputs. Painted reference texture is never projected onto the
    # garment; use the already authored UV emblem and wear masks.
    r,g,b=data[:,:,:3].transpose(2,0,1)
    gold=np.clip((g-b-.021)*16,0,1)*np.clip((g-.205)*7,0,1)
    v=x/W
    sel=(v<.554)
    twill=.64*np.sin(x*1.22+y*.18)*np.sin(y*1.68)+.36*np.cos(x*.46-y*.86)
    fold_color=(.90+.062*twill)*(1-.06*np.cos(y*.014+x*.006))
    stain=(1.-gold)*fold_color+gold*.845
    data[:,:,:3]*=np.where(sel,stain,1.)[:,:,None]
    color.image=M.save_image('K_Cape_V12_Train_Dye',np.clip(data,0,1),str(out),'sRGB')
    tw=(np.sin(x[:,:1024]*1.44+y[:1024]*.84)*.23+
        np.sin(x[:,:1024]*.50-y[:1024]*1.92)*.18+
        (M._periodic_noise(1024,154,271)-.5)*.22).astype('f')
    normal=M._normal_from_height(tw,.00092)
    p=M.save_image('K_Cape_V12_Stitched_Fiber',normal,str(out),'Non-Color')
    norm.inputs['Color'].links[0].from_node.image=p
    norm.inputs['Strength'].default_value=.39
    rn=bs.inputs['Roughness'].links[0].from_node
    if rn.type=='SEPARATE_COLOR':rn=rn.inputs['Color'].links[0].from_node
    assert rn.type=='TEX_IMAGE'
    rough=np.clip(.83+.10*tw,.74,.91)
    rn.image=M.save_image('K_Cape_V12_Roughness',M.pack_orm(rough,0.,1.),str(out),'Non-Color')
    bs.inputs['Specular IOR Level'].default_value=.13
    bs.inputs['Coat Weight'].default_value=0.0
    assert all(n.image.packed_file is not None for n in tree.nodes if n.type=='TEX_IMAGE')
    c.data.materials[0]=mat
