"""Matched baseline/revised Blender studio stills; no color grading."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector as V
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_r1')]
from author import stage
from studio import studio,aim
def run(out):
    out.mkdir()
    sc,arm,cam=studio(28)
    sc.cycles.use_denoising=True
    cap=bpy.data.objects['K_Cape']
    views=[('front','front','Idle_Loop',1),('threeq','threeq','Idle_Loop',1),
           ('close','frontface','Idle_Loop',1),('torso','torso','Idle_Loop',1),
           ('sprint','side','Sprint_Loop',8)]
    for name,camera,clip,frame in views:
        stage(arm,cap,clip,frame)
        aim(sc,cam,camera,824)
        if name=='sprint':
            old=cam.location.copy()
            target=V((0,.08,.88))
            sc.render.resolution_x=1240;sc.render.resolution_y=824
            cam.location=V((4.05,.08,.98))
            cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.ortho_scale=2.52
        elif name in ('front','threeq'):
            sc.render.resolution_x=628
            cam.data.ortho_scale=2.03
        sc.render.filepath=str((out/(name+'.png')).resolve())
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        print('KGR_RENDER',name,flush=True)
if __name__=='__main__':run(Path(sys.argv[sys.argv.index('--')+1]))
