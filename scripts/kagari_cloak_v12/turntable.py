"""Matched eight-direction review capture from the actual packed Blender model."""
import argparse
from pathlib import Path
import sys
import bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_cloak_v11'),str(HERE.parent/'kagari')]
from render import setup,look
import kg_reference_pose as R

SHOTS={0:'front',45:'front_left',90:'left',135:'rear_left',180:'back',
       225:'rear_right',270:'right',315:'front_right'}

def stage(w,h,samples):
    sc,cam=setup(w,h,samples)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.045))
    plane=bpy.context.object
    plane.name="Neutral QA ground"
    g=bpy.data.materials.new("Neutral QA ground matte")
    g.use_nodes=True
    p=g.node_tree.nodes.get("Principled BSDF")
    p.inputs['Base Color'].default_value=(.115,.115,.115,1.)
    p.inputs['Roughness'].default_value=.95
    plane.data.materials.append(g)
    return sc,cam

def pose(name,frame):
    cape=bpy.data.objects['K_Cape'];arm=cape.parent
    keys=cape.data.shape_keys
    for bank in (arm.animation_data.nla_tracks,keys.animation_data.nla_tracks):
        for t in bank:t.is_solo=False;t.mute=True
    if name=='rest':
        for k in list(keys.key_blocks)[1:]:k.value=0.
        R.set_pose(arm,'Idle_Loop',stance=.153)
    else:
        for bank in (arm.animation_data.nla_tracks,keys.animation_data.nla_tracks):
            bank[name].mute=False
            bank[name].is_solo=True
        arm.data.pose_position='POSE'
        keys.animation_data.use_nla=True
        bpy.context.scene.frame_set(int(frame),subframe=frame-int(frame))
    bpy.context.view_layer.update()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--blend',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--clip',default='rest')
    p.add_argument('--frame',default=7.,type=float)
    p.add_argument('--angles',default='0,45,90,135,180,225,270,315')
    p.add_argument('--w',default=1920,type=int)
    p.add_argument('--h',default=1080,type=int)
    p.add_argument('--samples',default=24,type=int)
    p.add_argument('--workbench',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    a.out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(a.blend.resolve()))
    sc,cam=stage(a.w,a.h,a.samples)
    pose(a.clip,a.frame)
    if a.workbench:
        sc.render.engine='BLENDER_WORKBENCH'
        vp=sc.display.shading
        vp.light='STUDIO'
        vp.color_type='TEXTURE'
        vp.show_cavity=True
        vp.cavity_type='BOTH'
        vp.show_shadows=False
        vp.show_specular_highlight=False
        vp.background_type='WORLD'
        sc.world.color=(.145,.145,.145)
        sc.display.render_aa='FXAA'
    for n in [float(x) for x in a.angles.split(',')]:
        look(sc,cam,n,3.,.90,2.04)
        label=f"{int(n):03d}_{SHOTS[n]}" if n in SHOTS else f"{n:06.2f}".replace('.','_')
        dest=(a.out/(label+'.png')).resolve()
        sc.render.filepath=str(dest)
        assert bpy.ops.render.render(write_still=True)=={'FINISHED'} and dest.stat().st_size>1024
        print("V12_TURNTABLE_VIEW",a.clip,a.frame,n,flush=True)

if __name__=='__main__':main()
