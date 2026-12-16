from pathlib import Path
import sys,bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_goal_combat'))
sys.path.insert(1,str(HERE.parent/'kagari_r1'))
from author import stage
from studio import studio,aim
def main(out):
    out.mkdir()
    scene,arm,cam=studio(32)
    scene.cycles.use_denoising=True
    cape=bpy.data.objects['K_Cape']
    for view,name in (('feet','boots'),('waist','harness')):
        stage(arm,cape,'Idle_Loop',1)
        aim(scene,cam,view,824)
        scene.render.filepath=str(out.resolve()/(name+'.png'))
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
if __name__=='__main__':main(Path(sys.argv[sys.argv.index('--')+1]))
