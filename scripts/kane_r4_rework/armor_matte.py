"""Tune only real armor material nodes, with an independent neutral-light validation pass."""
import bpy,sys,json,hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);lab=args[1];grade=args[2] if len(args)>2 else 'base'
assert grade in ('base','split')
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import finish
s=bpy.context.scene
source=s.get('Rework milestone')
assert source in ('GoalCanon','GoalArmorSealFair','GoalArmorDistalFair'),source
P=root/'work'
record=json.loads((P/'goal-pbr-jawcloth.json').read_text())
# Source masks at the common Goal cameras showed dark-blue sheen plus dimmer bronze trim.
# Coefficients operate on the existing material response, not the composition or the light rig.
factors={
'Blue steel':('Kane_Blue_steel',[1.23,1.07,.902],.476),
'Iron':('Kane_Iron',[1.12,1.05,.959],.465),
'Obsidian':('Kane_Obsidian',[1.14,1.035,.949],.472),
'Gilt':('Kane_Gilt',[1.19,1.165,1.16],.465),
'Light gold':('Kane_Light_gold',[1.19,1.175,1.075],.40),
'Bronze':('Kane_Bronze',[1.13,1.15,1.112],.46),
'Edge':('Kane_Edge',[1.18,1.14,1.11],.38),
}
if grade=='split':
 factors={
  'Blue steel':('Kane_Blue_steel',[1.26,1.01,.765],.506),
  'Iron':('Kane_Iron',[1.165,1.09,.943],.473),
  'Obsidian':('Kane_Obsidian',[1.255,1.12,.96],.476),
  'Gilt':('Kane_Gilt',[1.145,1.137,1.061],.469),
  'Light gold':('Kane_Light_gold',[1.178,.993,.838],.407),
  'Bronze':('Kane_Bronze',[1.15,1.169,1.138],.460),
  'Edge':('Kane_Edge',[1.167,1.12,1.094],.382),
 }
changes={}
for k,(pal,fac,rough) in factors.items():
 mat=bpy.data.materials['Kane • '+k];nt=mat.node_tree;links=nt.links.new;nodes=nt.nodes
 T=list(n for n in nodes if n.type=='BSDF_PRINCIPLED');assert T,mat.name
 for n in T:
  C=n.inputs['Base Color'];old=C.links[0].from_socket if C.is_linked else None
  t=nodes.new('ShaderNodeMixRGB');t.name='Art Goal • graphite and muted trim';t.blend_type='MULTIPLY';t.inputs[0].default_value=1.
  if old is not None:links(old,t.inputs[1])
  else:t.inputs[1].default_value=C.default_value
  t.inputs[2].default_value=(*fac,1.);links(t.outputs[0],C)
  R=n.inputs['Roughness']
  if R.is_linked:
   m=nodes.new('ShaderNodeMath');m.operation='MAXIMUM';m.inputs[1].default_value=rough;links(R.links[0].from_socket,m.inputs[0]);links(m.outputs[0],R)
  else:R.default_value=rough
 oldv=record[pal].copy()
 record[pal]={'factor':[min(1.,a*b) for a,b in zip(oldv['factor'],fac)],'roughness':rough}
 changes[mat.name]={'principled_nodes':len(T),'blend_multiply':fac,'original_runtime_pbr':oldv,'new_runtime_pbr':record[pal]}
(P/('goal-pbr-armor-matte-'+grade+'.json')).write_text(json.dumps(record,indent=2))
finish(root,lab,{'source':source,'grade':grade,'scope':'Existing material values only; no camera/light/geometry/pose/original keys touched. Goal artwork not mapped onto model.','nodes':changes},'Kane-R3-Body-Back.png')
