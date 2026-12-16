"""Build fit-only revision from the owner-preferred exact K V2."""
from pathlib import Path
import sys,json,hashlib,bpy
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_goal_combat'),str(HERE.parent/'kagari')]
import author as A
import legs
import mantle
BASE_BLEND='c4ba5ebd862b82116065465a807139b94b37d32cdbe4ae6fd04d761e6f9922b9'
BASE_MANIFEST='89775c20f861358866b77f143cbe48ae94f497e784c3a3b53e8d3bcb329bca33'
def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('baseline',type=Path);p.add_argument('manifest',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--skip-legs',action='store_true');p.add_argument('--skip-mantle',action='store_true')
    p.add_argument('--native',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for f,h in [(a.baseline,BASE_BLEND),(a.manifest,BASE_MANIFEST)]:
        assert hashlib.sha256(f.read_bytes()).hexdigest()==h
    out=a.out.resolve();out.mkdir(parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(a.baseline.resolve()))
    arm=bpy.data.objects['Armature'];cap=bpy.data.objects['K_Cape']
    manifest=json.loads(a.manifest.read_text())
    res={}
    if not a.skip_mantle:res['mantle']=mantle.build(arm)
    if not a.skip_legs:res['legs']=legs.bake(arm,cap,manifest)
    A.stage(arm,cap,'Idle_Loop',1)
    txt=bpy.data.texts.new('KAGARI REBUILD — ASSET LAB')
    txt.write('''K V2 rollback as requested. New short-mantle pattern and lower-body support/extension pass. Original 45 actions and canonical armature retained. Lab-only test, no gameplay. Review using exact new GLB and motion.json.''')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'KAGARI_SHOULDER_LEG.blend'),compress=True)
    (out/'fit.json').write_text(json.dumps(res,indent=2)+'\n')
    (out/'motion.json').write_text(json.dumps(manifest,indent=2)+'\n')
    if a.native:A.native(arm,cap,out/'native.glb')
if __name__=='__main__':main()
