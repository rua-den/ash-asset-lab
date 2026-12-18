"""Apply the independently reviewed glint-only delta on the byte-exact stable face. No camera or pose modifications."""
import sys,bpy,hashlib,runpy,numpy as np
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1]
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert bpy.context.scene['Rework milestone']=='GoalJawPinned'
assert sha(Path(bpy.data.filepath))=='2781d1d5ae186ac21651261287cf9c4837e2d34b680ed96c6fb510b0304bf1b8'
c=R/'studio/reviewed_orbital_pearl_apply.py';P=R/'work/reviewed-face-delta-OrbitalPearl.npz'
assert sha(P)=='72feed3aaab66cb51be5cdb4b48757e460f2eed60b04f32466d45815d305dbfa'
F=bpy.data.objects['16 • Kane face'];x=base(F);orig={}
for o in bpy.context.scene.objects:
 if o.type=='MESH' and o.name[:2].isdigit():orig[o.name]=base(o)
uv={u.name:hashlib.sha256(np.asarray([tuple(t.uv) for t in u.data],dtype='f4').tobytes()).hexdigest() for u in F.data.uv_layers}
mid=R/'work/orbital-pearl-intermediate.blend';assert not mid.exists()
args=sys.argv;sys.argv=[str(c),'--',str(P),str(mid)]
try:runpy.run_path(str(c),run_name='__main__')
finally:sys.argv=args
z=base(F);D=z-x;IDX=np.flatnonzero(np.any(z!=x,axis=1))
assert np.array_equal(IDX,np.concatenate([np.arange(i,i+20) for i in (12549,12569,14686,14706)]))
assert all(np.array_equal(base(bpy.data.objects[k]),v) for k,v in orig.items() if k!=F.name)
assert uv=={u.name:hashlib.sha256(np.asarray([tuple(t.uv) for t in u.data],dtype='f4').tobytes()).hexdigest() for u in F.data.uv_layers}
finish(R,tag,{'scope':'Exact independently reviewed corneal glint seating only. Neither iris nor lid, projection UV, makeup, hair, jaw/neck, costume, rig, light or any animation is touched.',
 'exact_authorized_source_patch_sha256':sha(P),'applicator_sha256':sha(c),'native_face_basis_sha256':hashlib.sha256(z.tobytes()).hexdigest(),
 'coordinates_changed':list(map(int,IDX)),'native_mesh_guards':len(orig)-1,'movement':modstats(D)},'Kane-R3-Head-Front.png')
mid.unlink()
