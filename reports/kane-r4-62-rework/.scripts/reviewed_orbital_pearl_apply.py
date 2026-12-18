"""Apply a reviewed Kane face-only patch in Blender 5.0.1; hand off the .npz beside this file.
blender -b --disable-autoexec -t 2 INPUT.blend -P apply_face_deltas.py -- PATCH.npz OUTPUT.blend
Fail closed if another editor touched face positions, indices or topology. Never edits the existing .blend in place.
"""
import bpy,sys,numpy as np,hashlib
from pathlib import Path
patch,output=map(lambda a:Path(a).resolve(),sys.argv[sys.argv.index('--')+1:])
source=Path(bpy.data.filepath).resolve()
if output.exists() or output==source: raise ValueError('Refusing to overwrite the source or existing output.')
assert bpy.app.version[:3]==(5,0,1)
f=bpy.data.objects['16 • Kane face'];data=f.data; npz=np.load(patch,allow_pickle=False)
def coords(c):
 a=np.empty(3*len(c),dtype='f4');c.foreach_get('co',a);return a.reshape(-1,3)
def write(c,a):c.foreach_set('co',np.ascontiguousarray(a,'f4').reshape(-1))
old=coords(data.shape_keys.key_blocks[0].data);I=npz['idx'];d=npz['delta'];assert len(old)==15382
assert hashlib.sha256(old.tobytes()).hexdigest()==str(npz['base_sha']), 'Face coordinates differ from the exact JawPinned head; do not merge silently.'
assert np.array_equal(npz['E'],np.array([e.vertices[:] for e in data.edges]))
assert np.array_equal(old[I],npz['old']) and np.isfinite(d).all()
expected=np.concatenate([np.arange(i,i+20) for i in (12549,12569,14686,14706)])
assert np.array_equal(I,expected)
assert [k.name for k in data.shape_keys.key_blocks[1:]]==['Blink.R','Brow Lift.R','Blink.L','Brow Lift.L','Half Smile']
for k in data.shape_keys.key_blocks:
 a=coords(k.data);a[I]=a[I]+d;write(k.data,a)
new=coords(data.shape_keys.key_blocks[0].data);write(data.vertices,new);data.update()
# Lead controls final milestone and export; no changes to cameras, scene labels, rig, lights, materials, actions or other objects.
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=False)
print('Applied and saved',len(I),'scoped original corneal vertices;',output)
