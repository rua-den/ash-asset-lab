"""Sculpt eyes/socket seating against both registered owner cameras without new geometry."""
from pathlib import Path
import sys,bpy,hashlib,numpy as np
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);name=A[1];depth=float(A[2])*.001;hood=float(A[3])*.001
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
s=bpy.context.scene;assert s.get('Rework milestone')=='GoalBrowClean'
for v in ('Front','Side'):
 c=bpy.data.objects['RW Goal | Face '+v];m=c.data.background_images[0];assert m.image.packed_file and np.isclose(m.alpha,.38)
o=bpy.data.objects['16 • Kane face'];V=base(o);x,y,z=V.T;D=np.zeros_like(V);N=len(V)
def group(n):
 a=np.zeros(len(V),'f4');idx=o.vertex_groups[n].index
 for q in o.data.vertices:
  for w in q.groups:
   if w.group==idx:a[q.index]=w.weight;break
 return a
# Pupil and specular bead translate in profile together. No repaint/no eyeball scale/shifting gaze.
part=np.zeros(len(V),bool)
for f in o.data.polygons:
 if o.data.materials[f.material_index].name in ('R4 • Amber','Kane • Glint'):part[[*f.vertices]]=True
D[part,1]=-depth
for side,xc,zc in [('R',-.0314,1.7064),('L',.0354,1.7070)]:
 a0=sm(-.034,-.068,y)*g(x,xc,.0215)*g(z,zc,.0185)*sm(.012,.020,abs(x))*sm(.069,.058,abs(x))
 L=group('Edit | Lids.'+side);G=group('Edit | Eye.'+side)
 blend=(L*.62+G*.48).clip(0,1)
 target=np.maximum(a0*.40,blend*a0*.92)
 D[~part,1]-=depth*target[~part]
 # Reinstate the slightly hooded Goal fold over the top rim. Keep bridge, scar and lower cheek stable.
 hoodshape=g(x,xc,.0145)*g(z,zc+.0056,.0046)*sm(-.057,-.081,y)*sm(.014,.022,abs(x))*(.30+.70*L)
 D[~part,2]-=hood*hoodshape[~part]
assert len(V)==15382 and 1550<part.sum()<1900
morphshas={k.name:hashlib.sha256(np.ascontiguousarray((getcoords(k.data)-V),dtype='f4').tobytes()).hexdigest() for k in o.data.shape_keys.key_blocks[1:]}
apply(o,D)
finish(R,name,{'scope':'Real orbital sculpt: paired amber iris/glint shift anteriad in profile, native upper and lower orbit skin following; mild natural hood pilot; no material/camera/rig/clip edits.','eye_iris_glint_native_vertex_count':int(part.sum()),'iris_shift_y_mm':depth*1000,'upper_lid_max_control_mm':hood*1000,'geometry':modstats(D),'unchanged_source_morph_names':list(morphshas)},'Kane-R3-Head-Side.png')
