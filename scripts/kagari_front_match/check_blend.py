"""Independent Blender fingerprint: exact geometry/skin/clip lock and bounded slots."""
import argparse
import hashlib,json
from pathlib import Path
import sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
from scope import BASE_BLEND, DYE, PREFIX, SPLIT
from audit import digest, fcurves, tree_shader, val

def scan(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    objects={}
    mats={}
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        me=ob.data
        if me.shape_keys:
            sk=me.shape_keys
            keys=[(x.name,x.slider_min,x.slider_max,x.value,[val(y.co) for y in x.data]) for x in sk.key_blocks]
            morph_data={t.name:[(s.frame_start,s.frame_end,s.action_frame_start,s.action_frame_end,
                      s.scale,s.repeat,s.influence,s.extrapolation,s.blend_type,fcurves(s.action))
                     for s in t.strips] for t in sk.animation_data.nla_tracks}
        else:keys=None;morph_data=None
        geom=[ob.parent.name if ob.parent else None,val(ob.matrix_local),val(ob.matrix_world),
              ob.hide_render,[(m.name,m.type,m.show_viewport,m.show_render,
                              m.object.name if getattr(m,'object',None) else None)for m in ob.modifiers],
              [val(v.co) for v in me.vertices],[(val(p.vertices),p.use_smooth) for p in me.polygons],
              [(val(e.vertices),e.use_edge_sharp) for e in me.edges],
              [val(n.vector) for n in me.corner_normals],
              {a.name:[val(u.vector) for u in a.uv]for a in me.uv_layers},
              [[(v.group,v.weight) for v in row.groups]for row in me.vertices],
              [g.name for g in ob.vertex_groups],keys,morph_data]
        names=[m.name if m else None for m in me.materials]
        labels=[names[p.material_index] if p.material_index<len(names) else None for p in me.polygons]
        objects[ob.name]={'geometry':digest(geom),'surface_labels':labels}
        for m in me.materials:
            if m and m.name not in mats:mats[m.name]=digest(tree_shader(m))
    arm=bpy.data.objects['K_Cape'].parent
    bones={b.name:(b.parent.name if b.parent else None,val(b.matrix_local),val(b.head_local),
            val(b.tail_local),b.use_deform) for b in arm.data.bones}
    clips={t.name:[(s.frame_start,s.frame_end,s.action_frame_start,s.action_frame_end,
                    s.scale,s.repeat,s.influence,s.extrapolation,s.blend_type,fcurves(s.action))
                   for s in t.strips] for t in arm.animation_data.nla_tracks}
    packed={m.name for m in bpy.data.images if m.packed_file}
    return objects,mats,digest(bones),digest(clips),packed,len(bones),len(clips)

def run(base,new,out):
    sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
    assert sha(base)==BASE_BLEND
    b,bm,bb,bc,bp,nb,nc=scan(base)
    q,qm,qb,qc,qp,qnb,qnc=scan(new)
    assert bb==qb and bc==qc and nb==qnb==65 and nc==qnc==45
    assert set(b)==set(q) and all(b[k]['geometry']==q[k]['geometry'] for k in b)
    assert all(qm[k]==v for k,v in bm.items() if k in qm)
    assert set(qm)-set(bm)=={PREFIX+k for a in DYE.values() for k in a.values()}|{PREFIX+SPLIT[-1]}
    expected_n=0
    remaps={}
    for model in b:
        changed={}
        for older,newer in zip(b[model]['surface_labels'],q[model]['surface_labels']):
            if older==newer:continue
            if (model,older,newer)==(SPLIT[0],SPLIT[1],PREFIX+SPLIT[2]):
                expected_n+=1
            else:assert newer==PREFIX+DYE[model][older],(model,older,newer)
            label=older+' ➝ '+newer
            changed[label]=changed.get(label,0)+1
        if changed:remaps[model]=changed
    assert expected_n>100
    assert set(remaps)==set(DYE)
    assert len(qp-bp)==6 and qp>=bp,qp-bp
    data={'bpy':bpy.app.version_string,'baseline_sha256':sha(base),'candidate_sha256':sha(new),
          'objects_geometry_locked':len(b), 'all_existing_skin_and_action_curves_locked':True,
          'cloak_geometry_skin_materials_and_morph_curves_locked':True,
          'protected_shared_textures_and_hardware_labels_locked':True,
          'original_material_count':len(bm),'new_packed_textures':sorted(qp-bp),
          'changes':remaps,'bones':nb,'body_clips':nc}
    out.write_text(json.dumps(data,indent=2)+'\n')
    print('FRONT_BLEND_LOCK_OK',data['candidate_sha256'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('baseline','candidate','out'):p.add_argument(name,type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    run(a.baseline,a.candidate,a.out)
