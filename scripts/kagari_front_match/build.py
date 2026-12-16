"""Blender 5: recolor cut-specific cloth and local seams; keep geometry intact."""
import argparse
from pathlib import Path
import hashlib,sys
from collections import defaultdict
import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari')]
import scope as S
import kg_common as C
import kg_materials as M

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def dye(rgb):
    return np.array([int(rgb[i:i+2],16)/255. for i in (0,2,4)],np.float32)

def principal(mat):
    return next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

def clear(mat,slot,value):
    bs=principal(mat)
    for l in list(bs.inputs[slot].links):
        mat.node_tree.links.remove(l)
    bs.inputs[slot].default_value=value

def texture(mat,slot):
    return principal(mat).inputs[slot].links[0].from_node

def clone(name,base):
    mat=bpy.data.materials[base].copy()
    mat.name=S.PREFIX+name
    return mat

def finish(mat,hex,rough,spec):
    mat.diffuse_color=C.hex_lin('#'+hex)
    clear(mat,'Roughness',rough)
    clear(mat,'Metallic',0.0)
    clear(mat,'Specular IOR Level',spec)
    clear(mat,'Coat Weight',0.0)

def flat(name,base,dye_hex,rough,sp):
    mat=clone(name,base); finish(mat,dye_hex,rough,sp)
    clear(mat,'Base Color',C.hex_lin('#'+dye_hex))
    clear(mat,'Normal',(0.,0.,0.))
    return mat

def textile_seed(N=1024):
    y,x=np.ogrid[:N,:N]
    fibers=(np.sin(2*np.pi*x/7+np.sin(2*np.pi*y/11)*.65)
             *.46+np.sin(2*np.pi*y/7-np.sin(2*np.pi*x/11)*.70)*.54)
    mottles=.23*(M._periodic_noise(N,16,530)-.5)+.36*(M._periodic_noise(N,61,12273)-.5)
    pilling=np.random.default_rng(3702).normal(0,.021,(N,N))
    # Wrapped periodic low-frequency dyes plus repeating fine thread twill.
    h=(.145*fibers+mottles+pilling).astype('f')
    return h

def wine(out):
    mat=clone('WineOuter','K_Wine'); finish(mat,'8E263B',.86,.15)
    n=texture(mat,'Base Color');im=n.image
    w,h=im.size
    old=np.empty((h,w,4),dtype='f');im.pixels.foreach_get(old.ravel())
    # The pinned source is a byte sRGB PNG. Blender's Image.pixels hands
    # us normalized stored values here; gamma-encoding again wrongly pales dye.
    assert not im.is_float and im.colorspace_settings.name=='sRGB'
    srgb=np.clip(old[:,:,:3],0,1)
    R,G,B=srgb.transpose(2,0,1)
    # Preserve UV stitching and woven pigment variation. Desaturate/darken
    # the preexisting gold ink of the yoke/hood/lap/fold islands, not hardware.
    gold=np.clip((G-B-.014)*19.,0.,1.)*np.clip((G-.19)*8.,0.,1.)
    linen=dye('8E263B')
    factor=np.clip(R/linen[0],.35,1.42)
    red=dye('792738')[None,None,:]*(factor**1.03)[...,None]
    antique=srgb*np.array([.67,.65,.71],dtype='f')[None,None,:]
    edit=red*(1-gold[...,None])+antique*gold[...,None]
    copy=srgb.copy()
    cut=((np.arange(w)[None,:]/w)>.557)
    copy[:]=np.where(cut[...,None],edit,srgb)
    n.image=M.save_image('K_Front_Burgundy_Atlas',M.rgba(np.clip(copy,0,1)),str(out),'sRGB')
    nm=principal(mat).inputs['Normal'].links[0].from_node
    assert nm.type=='NORMAL_MAP'
    nm.inputs['Strength'].default_value=.23 # retain stitched relief, no sheen
    return mat

def connected_components(me,mat_index):
    groups=defaultdict(set)
    for p in me.polygons:
        if p.material_index!=mat_index:continue
        ids=set(p.vertices)
        for i in ids:groups[i].update(ids-{i})
    sets=[]
    while groups:
        stack=[next(iter(groups))]
        a=set()
        while stack:
            p=stack.pop()
            if p in groups:
                stack.extend(groups.pop(p))
                a.add(p)
        sets.append(a)
    return sets

def cross_binding(mat):
    tag,old,name=S.SPLIT
    obj=bpy.data.objects[tag]; me=obj.data
    oldidx=next(k for k,m in enumerate(me.materials) if m.name==old)
    ids=set()
    # The crossing cords are two long connected tubes; the five fasteners
    # share the old brass material but are separate small components.
    groups=connected_components(me,oldidx)
    longsets=[v for v in groups if max(me.vertices[k].co.x for k in v)-min(me.vertices[k].co.x for k in v)>.065]
    assert len(longsets)==2 and len(groups)==7,[(len(c),max(me.vertices[k].co.x for k in c)-min(me.vertices[k].co.x for k in c)) for c in groups]
    ids.update(*longsets)
    newidx=len(me.materials)
    me.materials.append(mat)
    assigned=0
    for p in me.polygons:
        if p.material_index==oldidx and all(v in ids for v in p.vertices):
            p.material_index=newidx; assigned+=1
    assert assigned>100
    return assigned

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--glb-lock',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--fast',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert sha(a.baseline)==S.BASE_BLEND and sha(a.glb_lock)==S.BASE_GLB
    a.out.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(a.baseline.resolve()))
    assert bpy.app.version[0]==5
    dest=a.out/'packed'
    h=textile_seed()
    # Same weave source across the charcoal panel family, separate dyes
    # keep center placket and tapered tailoring readable under studio light.
    normals=M.save_image('K_Front_CharcoalWeaveNormal',M._normal_from_height(h,.00084),
                         str(dest),'Non-Color')
    opts={'Charcoal':('K_Charcoal','24252D',.20), 'Bodice':('K_Bodice','2F2B2E',.24),
          'BodiceCenter':('K_BodiceCenter','312C2E',.23),
          'BodiceSide':('K_BodiceSide','202126',.15)}
    mats={'WineOuter':wine(dest),
          'BoundEdging':flat('BoundEdging','K_Brass','997153',.82,.16),
          'CrossThread':flat('CrossThread','K_Brass','322B31',.92,.11),
          'TailoringThread':flat('TailoringThread','K_Leather','5E4941',.85,.14)}
    for n,(old,hex,contrast) in opts.items():
        m=clone(n,old);finish(m,hex,.89,.13)
        rgb=dye(hex)*np.clip(1+h*(4*contrast),.67,1.37)[...,None]
        texture(m,'Base Color').image=M.save_image('K_Front_'+n+'_Albedo',M.rgba(rgb),str(dest),'sRGB')
        nm=principal(m).inputs['Normal'].links[0].from_node
        assert nm.type=='NORMAL_MAP'
        nm.inputs['Strength'].default_value=.64
        nm.inputs['Color'].links[0].from_node.image=normals
        mats[n]=m
    for ob,table in S.DYE.items():
        mesh=bpy.data.objects[ob].data
        used=set()
        for i,m in enumerate(mesh.materials):
            if m.name in table:used.add(m.name);mesh.materials[i]=mats[table[m.name]]
        assert used==table.keys(),(ob,used)
    print('FRONT_TRIM_FACES',cross_binding(mats['CrossThread']),flush=True)
    for im in bpy.data.images:
        if im.name.startswith(S.PREFIX):assert im.packed_file is not None
    bpy.context.preferences.filepaths.save_version=0
    out=(a.out/'KAGARI_FRONT_MATCH.blend').resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    assert out.stat().st_size>1000000
    if not a.fast:
        glb=(a.out/'native_materials_only.glb').resolve()
        bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',export_animations=False,
            export_skins=True,export_apply=False,export_image_format='AUTO',use_visible=True)
        assert glb.stat().st_size>1000000
    print('FRONT_BUILD_OK',out.name,sha(out),flush=True)

if __name__=='__main__':main()
