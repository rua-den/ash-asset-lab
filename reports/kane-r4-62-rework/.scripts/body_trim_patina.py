"""Native unhelmeted costume metal: separate antique highlight grade from the actual geometry and camera."""
import bpy,sys,json
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];P=Path(a[0]);stage=a[1];strength=float(a[2]);s=bpy.context.scene
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import finish
assert s.get('Rework milestone')=='GoalEarWindowSoft'
assert .25<=strength<=1.45
assert all(bpy.data.objects['RW Goal | Body '+k].data.background_images[0].image.packed_file for k in ('Front','Side','Back'))
S={ 'Kane • Gilt':([1.17,1.30,1.30],-.022),
    'Kane • Light gold':([1.12,1.29,1.24],-.018),
    'Kane • Bronze':([1.125,1.225,1.19],-.017),
    'Kane • Edge':([1.06,1.105,1.08],-.008)}
D={};stats={}
for orig,(mul,dr) in S.items():
 m=bpy.data.materials[orig];t=m.copy();t.name=orig+' · body trim patina'
 nt=t.node_tree;nodes=nt.nodes;links=nt.links.new;gain=[1.+(x-1)*strength for x in mul];offset=dr*strength
 for shader in [v for v in nodes if v.type=='BSDF_PRINCIPLED']:
  bc=shader.inputs['Base Color'];left=bc.links[0].from_socket if bc.is_linked else None
  mix=nodes.new('ShaderNodeMixRGB');mix.name='RW seam-worn antique copper • canonical body';mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(*gain,1)
  if left is None:mix.inputs[1].default_value=bc.default_value
  else:links(left,mix.inputs[1])
  links(mix.outputs[0],bc)
  ro=shader.inputs['Roughness']
  if ro.is_linked:
   left=ro.links[0].from_socket;n=nodes.new('ShaderNodeMath');n.operation='ADD';n.use_clamp=True;n.name='RW light polishing, not a light rig';n.inputs[1].default_value=offset;links(left,n.inputs[0]);links(n.outputs[0],ro)
  else:ro.default_value=max(0.,ro.default_value+offset)
 D[orig]=t;stats[orig]={'new_native_name':t.name,'multiplier':gain,'roughness_delta':offset,'slots':{}}
for o in s.objects:
 if o.type!='MESH' or not o.name[:2].isdigit() or not 2<=int(o.name[:2])<=15:continue
 for i,slot in enumerate(o.material_slots):
  m=slot.material
  if m is None or m.name not in D:continue
  stats[m.name]['slots'][o.name]=i;slot.material=D[m.name]
for t in stats.values():assert len(t['slots'])>=6
h=bpy.data.objects['01 • Vesper helm'];assert all(slot.material.name not in {x.name for x in D.values()} for slot in h.material_slots)
finish(P,stage,{'purpose':'Native antique trim grade on real armor materials only. Same original geometry, UV, cameras, forces, weights, nape, hair, helmet slots and lighting. RGB coefficients are a material trial, not a change to the 2D Goal.', 'grade':strength,'native_nodes':stats},'Kane-R3-Body-Side.png')
