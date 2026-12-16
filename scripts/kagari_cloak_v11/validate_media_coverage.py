"""Check reused media did not change between the rendered fit and frozen fit.

Blender-based byte signature over the actual source geometry, materials,
camera-relevant objects, source body animation, and showcased cloak actions.
Run with two BLEND files. This is not a visual similarity test.
"""
import argparse
from pathlib import Path
import sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from audit import digest,fcurves,locked,tree_shader,val

VIEWS=("Idle_Loop","Jog_Fwd_Loop","Sprint_Loop")

def signature(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    ob=bpy.data.objects["K_Cape"]
    keys=ob.data.shape_keys
    arm=ob.parent
    mats={m.name:tree_shader(m) for m in ob.data.materials if m}
    faces=[(val(p.vertices),p.use_smooth,p.material_index) for p in ob.data.polygons]
    uv={u.name:[val(x.vector) for x in u.uv] for u in ob.data.uv_layers}
    coords={k.name:[val(x.co) for x in k.data] for k in keys.key_blocks}
    shape_rest=[k.value for k in keys.key_blocks]
    camera_source=[(o.name,o.type,val(o.matrix_world),o.hide_render)
                   for o in bpy.context.scene.objects]
    weights=[[(g.group,g.weight) for g in v.groups]for v in ob.data.vertices]
    controls={}
    for name in VIEWS:
        t=keys.animation_data.nla_tracks[name]
        strip,=t.strips
        controls[name]=[strip.frame_start,strip.frame_end,strip.action_frame_start,
                        strip.action_frame_end,strip.influence,
                        strip.blend_type,strip.extrapolation,strip.scale,strip.repeat,
                        fcurves(strip.action)]
    return digest([locked(arm),mats,faces,uv,coords,shape_rest,camera_source,weights,controls])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("rendered_source",type=Path)
    ap.add_argument("candidate",type=Path)
    p=ap.parse_args(sys.argv[sys.argv.index("--")+1:])
    rendered=signature(p.rendered_source)
    candidate=signature(p.candidate)
    assert rendered==candidate,(rendered,candidate)
    print("DETERMINISTIC_SHOWCASE_DATA_MATCH",candidate,flush=True)

if __name__=="__main__":main()
