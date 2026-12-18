"""Native cap-only fibre glaze, calibrated against the official back artwork. No changes to lights or geometry."""
import sys,bpy,numpy as np
from pathlib import Path
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1];amt=float(A[2])
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
s=bpy.context.scene;assert s.get('Rework milestone')=='GoalEyeHood'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='f2798c571376f15aac970baeaa329ee3870f784135ec9b97171a1ae40acc83b0'
cam=bpy.data.objects['RW Goal detail | Back from Body-Back'];bg=cam.data.background_images[0]
assert bg.image.packed_file and abs(bg.alpha-.38)<1.e-6
o=bpy.data.objects['17 • Ash hair'];V=base(o);par=list(range(len(V)))
def f(a):
 while a!=par[a]:par[a]=par[par[a]];a=par[a]
 return a
for e in o.data.edges:i,j=e.vertices;par[f(i)]=f(j)
# Real native connected cap, never a card, no reflectance correction on forehead or the neighbouring loose tubes.
ix=np.array([i for i in range(len(V)) if f(i)==f(0)])
assert len(ix)==1154
x,y,z=V[ix].T;q=np.arctan2(x,.02+y);zz=(z-1.633)/.077
stripe=(.5+.5*np.cos(8.76*q + 10.7*zz + .71*np.sin(4.7*q)))**1.65
zone=(sm(.019,.066,y)*sm(1.604,1.642,z)*sm(1.750,1.680,z)*sm(.129,.050,abs(x)))
a=np.zeros(len(V),'f4');a[ix]=(amt*zone*(.51+.38*stripe)).clip(0,.92)
attr(o,'RW.NapeLustre',a)
mat=bpy.data.materials['R4 • Ash hair'];T=mat.node_tree
N=T.nodes;L=T.links.new
C=N.new('ShaderNodeAttribute');C.attribute_name='RW.NapeLustre';C.name='RW | native underlayer only, owner cue'
replaced=[]
for n in list(N):
 label={'BSDF_PRINCIPLED':'Base Color','EMISSION':'Color'}.get(n.type)
 if label is None:continue
 dest=n.inputs[label]
 if not dest.is_linked:continue
 old=dest.links[0].from_socket
 M=N.new('ShaderNodeMixRGB');M.name='Ash / undercoat glaze in native hair flow';M.blend_type='ADD';M.use_clamp=False
 M.inputs[2].default_value=(.026,.0225,.0247,1.)
 L(C.outputs['Fac'],M.inputs[0]);L(old,M.inputs[1]);L(M.outputs[0],dest);replaced.append(n.name)
assert replaced,'No pre-existing ash material inputs were found'
assert np.array_equal(V,base(o))
finish(R,tag,{'scope':'Material-only after sculpt-only test was blocked; physically scoped posterior native cap attribute only. Body-Back official crop and actual opposed look-around considered separately.', 'double_check':'Geometry, cameras, light rig, hairline guides and other materials unchanged.', 'goal_view':'Rw rear crop, unchanged image; human/audited dark patch not glamour light','mesh':o.name,'exact_supported_cap_vertex_count':len(ix),'painted_real_vertices_0_01':int((a>.01).sum()),'maximum_coverage':float(a.max()),'strength':amt,'linear_add_colour_rgb':[.026,.0225,.0247],'nodes':replaced},'Kane-R3-Body-Back.png')
