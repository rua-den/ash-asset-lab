import sys,bpy,json,hashlib
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]);sys.path.insert(0,str(Path(__file__).resolve().parent))
from reference_lab import apply_references
source=bpy.data.filepath;report=apply_references();bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s['Rework milestone']='Registered';p=root/'delivery/Kane-R4-Registered.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
(root/'work/register.json').write_text(json.dumps({'input':hashlib.sha256(Path(source).read_bytes()).hexdigest(),'reference':report,'output':hashlib.sha256(p.read_bytes()).hexdigest()},indent=2));print('Registered cameras and scene empties',len(report))
