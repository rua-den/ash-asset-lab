"""Narrow material tier on exact Goal Combat V2 K. No geometry or animation edits."""
from pathlib import Path
import argparse,hashlib,json,sys
import bpy,numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari'),str(HERE)]
from kg_materials import save_image,_periodic_noise
from scope_v3 import SCOPED,BASE_BLEND,PREFIX

def bsdf(m):
    node,=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
    return node

def stamp_variant(variant,px):
    r,g,b=px.transpose(2,0,1)
    h,w=r.shape
    v,u=np.ogrid[:h,:w]
    tight=(np.sin(.87*u+.38*v)*np.sin(.255*u-1.25*v))
    grain=.62*tight+.38*np.sin(.63*u-.71*v)
    slow=.62*np.sin(.012*u+np.sin(.0213*v))+.38*np.cos(.023*v-1.22*np.sin(.018*u))
    fade=(.54*r+.27*g+.19*b)
    median=max(float(np.median(fade)),.009)
    fibre=(fade/median-1.)
    if variant in ('GraphiteLiner','TwillLinerEdge'):
        # A dyed graphite shell, not a global change to the cream hand wraps.
        # Reuse the original linen fibre pattern and retain two subdued rows
        # of stitching on the physically separate original edge islands.
        tint=np.asarray((.213,.206,.199) if variant=='GraphiteLiner' else (.277,.254,.225),'f')
        field=1.+.40*np.clip(fibre,-.62,.7)+.034*grain+.021*slow
        return tint[None,None,:]*field[...,None]
    params={
        'BodicePanel':((1.12,1.081,1.04),.036,.024),
        'BiasSidePanel':((.87,.876,.89),.020,.014),
        'WarmPlacket':((1.11,1.075,1.045),.036,.026),
        'DryThread':((1.17,1.101,.998),.022,.051),
        'BurnishedAnkle':((1.08,1.057,1.034),.074,.092),
        'DarkerShaft':((.855,.862,.874),.075,.064),
        'SaddleWelt':((1.27,1.188,1.104),.060,.086),
        'WornHarness':((1.10,1.067,1.006),.066,.079),
    }
    c,a,b=params[variant]
    # Small-amplitude rubbed grain, directional in the existing UV layout;
    # keep the exact genuine boot seam, straps, sole and brass primitives.
    rub=np.maximum(0.,.65*slow+.54*np.cos(.052*v+.45*np.sin(u*.091))-.099)
    q=(np.asarray(c,'f')[None,None,:])*px
    q=q*(1.+(grain*a+rub*b))[...,None]
    q+=np.asarray((.028,.015,.009),'f')[None,None,:]*(rub*b*.45)[...,None]
    return q

def output(args):
    dest=args.out
    mat_edits={}
    for obj,slots in SCOPED.items():
        o=bpy.data.objects[obj]
        stats={}
        for old,label in slots.items():
            i,=[i for i,m in enumerate(o.data.materials)if m.name==old]
            m=o.data.materials[i].copy()
            m.name=PREFIX+label
            n=bsdf(m)
            c=n.inputs['Base Color'];link=c.links[0].from_node if c.is_linked else None
            if link:
                assert link.type=='TEX_IMAGE'
                im=link.image
                w,h=im.size
                raw=np.empty((h,w,4),dtype='f');im.pixels.foreach_get(raw.ravel())
                assert im.colorspace_settings.name=='sRGB' and not im.is_float
                old_med=[round(float(np.median(raw[:,:,i])),4) for i in range(3)]
                raw[:,:,:3]=np.clip(stamp_variant(label,raw[:,:,:3]),0,1)
                stats[label]={'media':'baked RGB PNG','face_count':sum(f.material_index==i for f in o.data.polygons),
                   'input_median_sRGB':old_med,'output_median_sRGB':[round(float(np.median(raw[:,:,i])),4)for i in range(3)]}
                link.image=save_image(m.name+'_Albedo',raw,str(dest/'packed'),'sRGB')
            else:
                # Tiny trim primitives may have no source texture. Keep the
                # base procedural gain, retaining their existing roughness.
                from kg_common import hex_lin
                col={'DryThread':'#66483f','TwillLinerEdge':'#463e37'}
                assert label in col,(obj,old,label)
                c.default_value=hex_lin(col[label])
                stats[label]={'media':'constant dye','face_count':sum(f.material_index==i for f in o.data.polygons)}
            o.data.materials[i]=m
        mat_edits[obj]=stats
    bpy.context.preferences.filepaths.save_version=0
    text=bpy.data.texts.new('KAGARI MATERIAL TIER — GRAPHITE & AGED SEAMS')
    text.write('Fitted geometric K unchanged. This tier changes selected liner, tailored panels and old leather finishes, not skin, rig or motion.')
    f=dest/'KAGARI_GOAL_COMBAT_V3.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
    (dest/'material-selection.json').write_text(json.dumps(mat_edits,indent=2)+'\n')
    assert bpy.ops.export_scene.gltf(filepath=str(dest/'materials-only.glb'),export_format='GLB',
        export_animations=False,export_skins=True,export_apply=False,export_morph=True,
        export_image_format='AUTO',use_visible=True)=={'FINISHED'}
    print('KGR_V3_MATERIAL_TIER',json.dumps(mat_edits),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('before',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert bpy.app.version[:3]==(5,0,1) and hashlib.sha256(a.before.read_bytes()).hexdigest()==BASE_BLEND
    a.out=a.out.resolve();a.out.mkdir(parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(a.before.resolve()))
    output(a)
