"""Blender mesh drape + broad cloth reflectance independently of lights, bones, or brooch."""
import bpy,sys,numpy as np,json
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);lab=args[1]
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
s=bpy.context.scene;assert s.get('Rework milestone') in ('GoalJaw','GoalJawSoft','GoalJawBalanced','GoalJawCloser','GoalJawShelf','GoalJawCorner','GoalRefine')
o=bpy.data.objects['04 • Oath scarf'];v=base(o);N=len(v);x,y,z=v.T
cloth_keys={'R4 • Oxblood','Kane • Oxblood','Kane • Wine'}
seams=np.zeros(N,bool);cl=np.zeros(N,bool)
for p in o.data.polygons:
 c=o.data.materials[p.material_index].name in cloth_keys
 for ix in p.vertices:
  if c:cl[ix]=True
  else:seams[ix]=True
adj=[set() for i in range(N)]
for e in o.data.edges:
 a,b=e.vertices
 if not (cl[a] and cl[b]):continue
 adj[a].add(b);adj[b].add(a)
q=v.copy();g0=(.48+.38*g(z,1.521,.051))*sm(1.470,1.515,z)
g0=np.clip(g0,0,1);locked=~cl|seams
for _ in range(3):
 delta=np.zeros(v.shape)
 for i,ng in enumerate(adj):
  if locked[i] or len(ng)<3:continue
  vv=q[np.array(sorted(ng))];delta[i]=vv.mean(0)-q[i]
 delta*=.29*g0[:,None]
 q+=np.clip(delta,-.00195,.00195)
# Let the top fold on the illustrated high side read down into the next fold, rather than a thick separate flange.
d=q-v;loft=sm(1.508,1.589,z)*g(x,.078,.050)*g(y,-.038,.050)*cl*~seams
d[:,2]-=.0084*loft;d[:,0]-=.0041*loft;d[:,1]-=.0024*loft
# Shorten edge glow along the folded drape front, no amplitude change to the brooch sprites/geometry.
patch=g(x,-.077,.061)*g(z,1.534,.035)*sm(.015,-.045,y)*cl
attr(o,'RW.GoalClothSoft',patch)
for p in o.data.polygons:
 if o.data.materials[p.material_index].name in cloth_keys:p.use_smooth=True
apply(o,d)
palette_source=root/'work/checkpoint-refine-pbr.json'
if not palette_source.exists():palette_source=root/'work/goal-pbr.json'
palette=json.loads(palette_source.read_text())
receipts={}
def rough(nt,sk,mat):
 prior=sk.links[0].from_socket if sk.is_linked else None
 if prior:
  mult=nt.nodes.new('ShaderNodeMapRange');mult.clamp=True;mn,mx=(.805,.925) if mat=='R4 • Oxblood' else (.79,.902)
  mult.inputs[3].default_value=mn;mult.inputs[4].default_value=mx;nt.links.new(prior,mult.inputs[0]);nt.links.new(mult.outputs[0],sk)
 else:sk.default_value=.856
def local_tone(nt,inp,strength):
 if not inp.is_linked:return
 old=inp.links[0].from_socket; nodes=nt.nodes;lk=nt.links.new
 a=nodes.new('ShaderNodeAttribute');a.attribute_name='RW.GoalClothSoft'
 M=nodes.new('ShaderNodeMath');M.operation='MULTIPLY';M.inputs[1].default_value=strength
 lx=nodes.new('ShaderNodeMixRGB');lx.blend_type='MULTIPLY';lx.inputs[2].default_value=(.71,.55,.45,1.)
 lx.name='Goal wool flash held by real folds'
 lk(a.outputs['Fac'],M.inputs[0]);lk(M.outputs[0],lx.inputs[0]);lk(old,lx.inputs[1]);lk(lx.outputs[0],inp)
for name in cloth_keys:
 mat=bpy.data.materials.get(name)
 if not mat or not mat.node_tree:continue
 nt=mat.node_tree;changed={}
 for b in list(nt.nodes):
  if b.type=='BSDF_PRINCIPLED':
   for label0,val in [('Specular IOR Level',.23),('Sheen Weight',.091),('Coat Weight',.035)]:
    f=b.inputs.get(label0)
    if f and not f.is_linked:
     prior=float(f.default_value); applied=min(prior,float(val));changed[label0]=[prior,applied];f.default_value=applied
   rough(nt,b.inputs['Roughness'],name)
   local_tone(nt,b.inputs['Base Color'],.65)
  elif b.type=='BUMP':
   k=b.inputs['Strength'];changed['existing_weave_bump']=float(k.default_value);k.default_value=min(k.default_value,.21) if not k.is_linked else k.default_value
  elif b.type=='EMISSION':
   local_tone(nt,b.inputs['Color'],.63)
 receipts[name]=changed
for k in ['Kane_Oxblood','Kane_Wine']:
 t=palette.get(k)
 if t:
  t['factor']=[min(1.,a*b) for a,b in zip(t['factor'],[.97,.90,.86])];t['roughness']=.852
(root/'work/goal-pbr-jawcloth.json').write_text(json.dumps(palette,indent=2))
finish(root,lab,{'phase':'Native scarf folds and separately authored wool response at fixed lights','mesh':modstats(d),'protected_non_cloth_brooch_vertices':int(locked.sum()),'smoothing_connected_original_cloth_edges':int((cl&~seams).sum()),'shade':receipts},'Kane-R3-Head-Front.png')
