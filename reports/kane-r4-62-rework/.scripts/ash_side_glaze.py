"""Tone down large selected ash-hair plates without changing geometry, cameras, lights, or texture artist sources."""
from pathlib import Path
import hashlib,sys,json,bpy,numpy as np
A=sys.argv[sys.argv.index('--')+1:];R=Path(A[0]);tag=A[1];strength=float(A[2])
sys.path.insert(0,str(R/'studio'));from common import *
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
S={'GoalSideSweepArc':'4cfdd238db454e79fe8642a0978f79f04cb0d28a580c1670a2ed6f8ee0fc131c',
   'GoalCrownSweep':'c15887831cfb2c0ba60cfe73348c5553440e7e3090d57aa7a34d55651ebc9dd7'}
assert sha==S[bpy.context.scene.get('Rework milestone')]
assert .65<=strength<=1.15
o=bpy.data.objects['17 • Ash hair'];V=base(o);root=np.arange(len(V))
def f(o):
 while o!=root[o]:root[o]=root[root[o]];o=root[o]
 return o
for e in o.data.edges:
 a,b=e.vertices;root[f(a)]=f(b)
D={}
for i in range(len(V)):D.setdefault(f(i),[]).append(i)
G=[np.asarray(q) for q in sorted(D.values(),key=lambda i:i[0])];assert len(G)==153
# The main mass over the un-silvered profile is warm over large areas; keep lower nape and separate signed silver lock pixel/mesh exact.
groups={17:.88,18:.90,20:.74,29:.67,30:.70,44:1.,45:.94,70:.90,97:.63,98:.62,100:.56,102:.55,104:.42}
w=np.zeros(len(V),'f4');FF=np.array([float(v) for v in A[3].split(",")] if len(A)>3 else [.55,.77,.93]); assert np.all((FF>=.23)&(FF<=1.))
for k,v in groups.items():
 i=G[k];a,b,c=V[i].T
 weight=sm(.016,.043,a)*sm(-.044,.019,b)*sm(1.648,1.712,c)
 assert i.shape[0] in (92,102,162)
 rr=np.linspace(0,1,(len(i)-2)//10)
 weight[:-2]*=np.repeat(sm(0,.26,rr)*sm(1,.72,rr),10)
 weight[-2:]=0
 w[i]=np.minimum(1,strength*v*weight)
assert np.count_nonzero(w>.15)>450 and np.all(w[V[:,0]<.016]==0)
field='RW.Ash.QuietBronze';attr(o,field,w)
nt=bpy.data.materials['R4 • Ash hair'].node_tree;N=nt.nodes;L=nt.links.new
g=N.new('ShaderNodeAttribute');g.name='RW | rear copper-brown local reduction';g.attribute_name=field;g.label='Curved ash plates only; not silver or light'
mapping={}
for n in list(N):
 if n.type not in ('BSDF_PRINCIPLED','EMISSION'):continue
 q=n.inputs['Base Color' if n.type=='BSDF_PRINCIPLED' else 'Color']
 if not q.is_linked: continue
 plug=q.links[0].from_socket; key=(plug.node.name, plug.name)
 if key not in mapping:
  m=N.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.name='RW | ash side-scoped albedo '+str(len(mapping));m.label='Use evaluated native surface field, preserve same original color image'
  L(g.outputs['Fac'],m.inputs[0]);L(plug,m.inputs[1]);m.inputs[2].default_value=(*FF,1)
  mapping[key]=m.outputs[0]
 L(mapping[key],q)
assert 3<=len(mapping)<=6
# Exact candidate RGB multiplier for a color-only runtime bridge if art gate passes. Nothing outside 17 is saved.
F=1-w[:,None]*(1-FF[None,:]);json_fields={'base_native_sha256':sha,'same_original_texture_nodes':True,
 'scope':'Sole point-domain tint on the +X ash-hair originals. No lighting/cameras, topology, eye, face, brow, wisps, skin, fixtures or pigmented image changes. Subtle warm glints retained; native emission color also follows this surface field.',
 'original_hair_groups':groups,'shader_branches_changed':tuple(x[0] for x in mapping),'point_count':int((w>0).sum()),'max_weight':float(w.max()),'full_strength_linear_rgb_factor':FF.tolist()}
np.savez_compressed(R/'work'/f'ash-glaze-{tag}.npz',v=V,w=w,linear_rgb_factor=F.astype('f4'))
finish(R,tag,json_fields,'Kane-R3-Head-Side.png')
print(json_fields)
