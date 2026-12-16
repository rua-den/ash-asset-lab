"""Render exact quiet/front/three-quarter portraits plus owner-matching jump still."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_goal_combat'),str(HERE.parent/'kagari_r1')]
from author import stage
from studio import studio,aim

def run(dest):
    dest.mkdir()
    sc,arm,cam=studio(28)
    sc.cycles.use_denoising=True
    cap=bpy.data.objects['K_Cape']
    for name,view,clip,f in (('face-front','frontface','Idle_Loop',1.),('face-threeq','face','Idle_Loop',1.),
                            ('owner-jump','front','Jump_Start',9.5)):
        stage(arm,cap,clip,f)
        aim(sc,cam,view,750)
        if clip=='Idle_Loop':
            cam.data.ortho_scale=.395
        else:
            look=V((0,-.035,.67))
            cam.location=look+V((0,-4,.09))
            cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.ortho_scale=1.33
            sc.render.resolution_x=720
        sc.render.filepath=str((dest/(name+'.png')).resolve())
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        print("DF_BLENDER_STILL",name,flush=True)

if __name__=='__main__':run(Path(sys.argv[sys.argv.index('--')+1]))
