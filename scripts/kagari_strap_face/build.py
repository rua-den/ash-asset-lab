"""Scoped model repair on the exact owner-tested Kagari D Blender source."""
from collections import deque
import hashlib,json,math,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari'),str(HERE.parent/'kagari_goal_combat')]
import kg_common as C
import kg_materials as M
import author as A

BASE="ffac7cbd33e5e8715934a3a2b7fd7f1f45ffa7414ce8705280d359becfb88968"
FACE={'Superhero_Female','Eyes','Eyebrows'}

def components(o):
    links=[[] for v in o.data.vertices]
    for e in o.data.edges:
        a,b=e.vertices;links[a].append(b);links[b].append(a)
    done=set()
    for v in o.data.vertices:
        if v.index in done:continue
        group=[];q=deque([v.index]);done.add(v.index)
        while q:
            x=q.popleft();group.append(x)
            for y in links[x]:
                if y not in done:
                    done.add(y);q.append(y)
        yield sorted(group)

def repair_upper_ring(o,pelvis):
    # The leather belt/cuff geometry covers one upper right thigh. Lower
    # ring, buckles, trousers and boot rim are separate and stay exact.
    chosen=[]
    high_components=[]
    for ids in components(o):
        z=[o.data.vertices[i].co.z for i in ids]
        if min(z)>.78 and max(z)<.86:
            high_components.append(len(ids));chosen.extend(ids)
    assert sorted(high_components)==[58,107,111],high_components
    assert 89 in chosen and 90 in chosen
    names={g.index:g.name for g in o.vertex_groups}
    xleg=[i for i in chosen if any(names[q.group]=='thigh_l' and q.weight>.01 for q in o.data.vertices[i].groups)]
    assert len(xleg)>=4 and 89 in xleg and 90 not in xleg,xleg
    # Keep the leather, sewn lower and upper piping a coherent shell.
    # A uniform small pelvis share follows the *unchanged* upper buckle's
    # measured blend (~0.018), never the other leg.
    for g in o.vertex_groups:g.remove(chosen)
    o.vertex_groups['thigh_r'].add(chosen,1-pelvis,'REPLACE')
    if pelvis:o.vertex_groups['pelvis'].add(chosen,pelvis,'REPLACE')
    bpy.context.view_layer.update()
    return {'upper_ring_vertices':len(chosen),'corrected_opposite_leg_vertices':len(xleg),
            'upper_components':high_components,'allowed_skin':{'thigh_r':1-pelvis,'pelvis':pelvis},
            'lower_ring_vertices_unchanged':len(o.data.vertices)-len(chosen)}

def span(x,c,w):
    return math.exp(-((x-c)/w)**2)

def local_lid(co,strength):
    x=abs(co.x);z=co.z
    if co.y>-.049 or not .015<x<.057 or not 1.638<z<1.676:return 0.
    width=C.smoothstep(.015,.026,x)*C.smoothstep(.057,.044,x)
    upper=span(z,1.6625,.0048)
    lower=span(z,1.649,.0037)
    raise_outer=C.smoothstep(.034,.052,x)
    return strength*width*(-.00175*upper+.00068*lower+.00072*raise_outer*upper)

def edit_head(strength):
    stats={}
    for n in sorted(FACE):
        o=bpy.data.objects[n]
        before=[v.co.copy()for v in o.data.vertices]
        if n=='Superhero_Female':
            for v in o.data.vertices:
                co=v.co
                if co.y>-.049 or not 1.525<co.z<1.692 or abs(co.x)>.074:continue
                z=co.z;x=abs(co.x)
                co.z+=local_lid(co,strength)
                # Slightly bring out the infraorbital and cheek plane,
                # keeping the nose, jaw contour and head silhouette.
                cheek=span(x,.045,.020)*span(z,1.610,.014)
                co.y-=strength*.00235*cheek
                mouth=span(x,0,.029)*span(z,1.575,.009)
                if co.y<-.073 and x<.045 and 1.556<z<1.598:
                    co.y+=strength*.00165*mouth
                    co.x*=1+strength*.030*mouth
                    co.z-=strength*.00075*span(x,.024,.009)*span(z,1.579,.007)
        elif n=='Eyebrows':
            for v in o.data.vertices:
                co=v.co
                x=abs(co.x)
                if co.z>1.669:
                    # Lower the inside of the true brow, leave the middle
                    # ridge and pull down the old needle-like far ends.
                    co.z-=strength*(.0027*span(x,.017,.017)+.0015*C.smoothstep(.040,.062,x))
                    co.y+=strength*.00052*span(x,.025,.020)
                else:
                    # The same source mesh contains lashes and waterline.
                    co.z+=local_lid(co,strength)*.95
        else:
            for v in o.data.vertices:
                co=v.co
                s=1 if co.x>0 else -1
                mid=Vector((s*.033475,-.0566,1.65605))
                yaw=Matrix.Rotation(math.radians(-s*.90*strength),3,'Z')
                pitch=Matrix.Rotation(math.radians(-1.65*strength),3,'X')
                v.co=mid+yaw@pitch@(co-mid)
                v.co.y+=strength*.00032*max(0,(-.055-v.co.y)/.018)
        o.data.update()
        spans=[(a-v.co).length for a,v in zip(before,o.data.vertices)]
        stats[n]={'changed_vertices':sum(x>1e-7 for x in spans),'max_disp_m':max(spans)}
    return stats

def image_array(im):
    w,h=im.size
    out=np.empty((h,w,4),dtype=np.float32)
    im.pixels.foreach_get(out.ravel())
    y,x=np.ogrid[:h,:w]
    return out,x/(w-1),y/(h-1)

def facemaps(dest,strength):
    eye=next(n for n in bpy.data.materials['MI_Eyes'].node_tree.nodes if n.type=='TEX_IMAGE')
    skin=next(n for n in bpy.data.materials['MI_Superhero_Female'].node_tree.nodes
              if n.type=='TEX_IMAGE' and n.image.name.startswith('R1_Complexion'))
    eye_array,u,v=image_array(eye.image)
    r,g,b=np.moveaxis(eye_array[...,:3],-1,0)
    rho=np.hypot((u-.503)*256,(v-.500)*256)
    disk=np.clip((29.-rho)/5.,0.,1.)
    gold=np.clip((r-b)*4.5,0.,1.)*disk
    high=np.clip((np.minimum(np.minimum(r,g),b)-.41)/.48,0.,1.)*disk
    r*=1-strength*(.29*gold+.070*high)
    g*=1-strength*(.20*gold+.070*high)
    b*=1-strength*.065*high
    b+=strength*.019*gold
    eye.image=M.save_image("Kagari_DF_BrownEye",eye_array,dest,"sRGB")
    skin_px,u,v=image_array(skin.image)
    def uv(x,y,w,h):return np.exp(-(((u-x)/w)**2+((v-y)/h)**2))
    shadow=sum(uv(x,y,.020,.007)for x,y in ((.133,.831),(.233,.831)))
    bottom=sum(uv(x,y,.016,.006)for x,y in ((.134,.814),(.234,.814)))
    cheek=uv(.126,.759,.015,.015)+uv(.241,.759,.015,.015)
    lip=uv(.184,.723,.013,.007)
    mask=np.clip(.115*shadow+.034*bottom+.030*cheek,0,.18)*strength
    skin_px[...,:3]*=(1-mask[...,None]*np.array((.94,1.02,1.14)))
    skin_px[...,0]+=strength*(.038*lip+.016*cheek)
    skin_px[...,1]*=1-strength*.050*lip
    skin_px[...,2]*=1-strength*.016*lip
    np.clip(skin_px,0.,1.,out=skin_px)
    skin.image=M.save_image("Kagari_DF_FacialAlbedo",skin_px,dest,"sRGB")
    return {'base_color_only':['MI_Eyes','MI_Superhero_Female'],'original_maps_packed':True}

def apply():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('baseline',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--strength',type=float,default=1.)
    p.add_argument('--upper-ring-pelvis',type=float,default=.018)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert bpy.app.version[:3]==(5,0,1)
    assert hashlib.sha256(a.baseline.read_bytes()).hexdigest()==BASE
    assert .5<=a.strength<=1.65 and 0<=a.upper_ring_pelvis<=.3
    dest=a.out.resolve()
    dest.mkdir(parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(a.baseline.resolve()))
    arm=bpy.data.objects['Armature'];cap=bpy.data.objects['K_Cape']
    receipt={'strap':repair_upper_ring(bpy.data.objects['K_LeatherRig'],a.upper_ring_pelvis)}
    receipt['face_geometry']=edit_head(a.strength)
    receipt['appearance_maps']=facemaps(dest,a.strength)
    receipt['face_strength']=a.strength
    A.stage(arm,cap,'Idle_Loop',1)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/'KAGARI_STRAP_FACE.blend'),compress=True)
    (dest/'authoring.json').write_text(json.dumps(receipt,indent=2)+'\n')
    # Native mesh delta only; original D animation bytes and metadata are
    # separately grafted without resampling or in-place re-export.
    result=bpy.ops.export_scene.gltf(filepath=str(dest/'native.glb'),export_format='GLB',
        export_apply=False,export_skins=True,export_animations=False,export_morph=True,
        export_morph_normal=True,export_image_format='AUTO',export_texcoords=True,use_visible=True,use_selection=False)
    assert 'FINISHED' in result and (dest/'native.glb').stat().st_size>1_000_000
    print('KAGARI_DF_AUTHORING',json.dumps(receipt),flush=True)

if __name__=='__main__':apply()
