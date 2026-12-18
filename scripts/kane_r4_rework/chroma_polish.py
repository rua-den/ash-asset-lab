"""Tighten the actual nape shell and set complexion/graphite/antique-metal cloth values independently of lights."""
import sys,bpy,numpy as np,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);stage=argv[1] if len(argv)>1 else 'GoalLook'
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
assert bpy.context.scene.get('Rework milestone')=='GoalHairDetail'
hair=bpy.data.objects['17 • Ash hair'];face=bpy.data.objects['16 • Kane face'];scarf=bpy.data.objects['04 • Oath scarf']
def first_island(o):
 edges={}
 for e in o.data.edges:
  a,b=e.vertices;edges.setdefault(a,[]).append(b);edges.setdefault(b,[]).append(a)
 todo=[0];done={0}
 while todo:
  v=todo.pop()
  for a in edges[v]:
   if a not in done:done.add(a);todo.append(a)
 return np.array(sorted(done))
v=base(hair);p=v.copy();cap=first_island(hair);assert len(cap)==1154
a=v[cap];x,y,z=a.T
# Select only the upper-neck and mastoid hair-cap; the actual upper ear opening and the long forelock are left alone.
patch=sm(.012,.043,y)*g(y,.057,.032)*g(z,1.659,.027)*sm(.024,.063,np.abs(x))
p[cap,0]+=(np.sign(x)*(.0050+.0011*(x<0))*patch)
p[cap,2]-=.0106*patch;p[cap,1]-=.0032*patch
sv=base(face);gg=face.vertex_groups['Edit | Skull'].index
vid={t.index for t in face.data.vertices if any(m.group==gg for m in t.groups)}
B=BVHTree.FromPolygons([Vector(t) for t in sv],[list(q.vertices) for q in face.data.polygons if q.vertices[0] in vid])
held=0
for k,w in zip(cap,patch):
 if w<.14:continue
 g0=p[k];sg=-1 if g0[0]<0 else 1
 hit=B.ray_cast(Vector((sg*.19,g0[1],g0[2])),Vector((-sg,0,0)),.20)[0]
 if hit and abs(g0[0])<abs(hit.x)+.0031:
  p[k,0]=sg*(abs(hit.x)+.0031);held+=1
apply(hair,p-v)
# Keep same skinned cloth rig; ease the hard R4 high point away from the jaw and let the far folds drape softly.
q=base(scarf);x,y,z=q.T;d=np.zeros_like(q);sel=sm(1.471,1.574,z)*sm(.025,-.074,y)
d[:,2]-=(.0092*g(x,-.072,.064)+.0045*g(x,.061,.055))*sel
d[:,1]-=.0044*g(x,0,.09)*g(z,1.52,.037)*sm(.028,-.085,y)
apply(scarf,d)
# True mesh pigment path: no new plate is ever a material input. Preserve the artist's silver group.
def group(ob,n):
 g0=ob.vertex_groups[n].index;w=np.zeros(len(ob.data.vertices),'f4')
 for t in ob.data.vertices:
  for f in t.groups:
   if f.group==g0:w[t.index]=f.weight;break
 return w
silver=group(hair,'Edit | Silver forelock.R');assert np.max(silver)>.5
hv=base(hair);kdt=KDTree(len(hv))
for idx,p0 in enumerate(hv):kdt.insert(p0,idx)
kdt.balance()
def nv(outpos,direct):
 x,y,z=outpos.T
 # Preserve the inherited positive group; lighter interior wrap helps a continuous lock in both front and opposite view.
 return np.clip(direct,0,1)*sm(-.013,-.038,x)*sm(-.015,-.067,y)*sm(1.816,1.775,z)*sm(1.676,1.716,z)
fibre=bpy.data.objects['18 • Hair strands'];wv=bpy.data.objects['20 • Loose hair']
S={}
for ob in (hair,fibre,wv):
 co=base(ob)
 if ob==hair: weights=silver
 else:
  weights=np.zeros(len(co),'f4')
  for i,x0 in enumerate(co):
   pt,j,dis=kdt.find(x0);weights[i]=silver[j]*max(0,1-dis/.0075)
 w=nv(co,weights);attr(ob,'RW.GoalSilver',w);S[ob.name]=int((w>.11).sum())
def tint(nt,s,coef,tag):
 lk=nt.links.new
 if s.is_linked:
  n=nt.nodes.new('ShaderNodeMixRGB');n.name=tag;n.label=tag;n.blend_type='MULTIPLY';n.inputs[0].default_value=1
  v=s.links[0].from_socket;lk(v,n.inputs[1]);n.inputs[2].default_value=(*coef,1.);lk(n.outputs[0],s)
 else:
  c=list(s.default_value);s.default_value=(*(max(0.,min(1.,a*b)) for a,b in zip(c[:3],coef)),c[-1])
def silver_tint(nt,inp,mixval):
 prior=inp.links[0].from_socket if inp.is_linked else None
 N=nt.nodes.new('ShaderNodeMixRGB');N.name='Kane Goal silver • silver-guide pigment only';N.blend_type='MIX'
 A=nt.nodes.new('ShaderNodeAttribute');A.attribute_name='RW.GoalSilver'
 M=nt.nodes.new('ShaderNodeMath');M.operation='MULTIPLY';M.inputs[1].default_value=mixval
 nt.links.new(A.outputs['Fac'],M.inputs[0]);nt.links.new(M.outputs[0],N.inputs[0])
 if prior is None:N.inputs[1].default_value=inp.default_value
 else:nt.links.new(prior,N.inputs[1])
 N.inputs[2].default_value=(.291,.323,.374,1.);nt.links.new(N.outputs[0],inp)
# Factors are in linear scene RGB and keyed by Unity/Godot counterpart when exported.
rules={
 'Kane • Blue steel':('Kane_Blue_steel',[.79,.86,.95],.448),
 'Kane • Iron':('Kane_Iron',[.88,.93,1.],.445),
 'Kane • Obsidian':('Kane_Obsidian',[.86,.93,.987],.446),
 'Kane • Gilt':('Kane_Gilt',[.79,.83,.91],.455),
 'Kane • Light gold':('Kane_Light_gold',[.76,.83,.92],.38),
 'Kane • Bronze':('Kane_Bronze',[.86,.85,.89],.44),
 'Kane • Edge':('Kane_Edge',[.74,.81,.9],.36),
 'Kane • Oxblood':('Kane_Oxblood',[.98,.83,.78],.80),
 'R4 • Oxblood':('Kane_Oxblood',[.98,.83,.78],.80),
 'Kane • Wine':('Kane_Wine',[1.04,.88,.84],.80),
 'Kane • Vermilion':('Kane_Vermilion',[.91,.84,.81],.80),
 'R4 • Ash hair':('Kane_Ash',[.72,.79,.91],.454),
 'Kane • Ash hair':('Kane_Ash',[.72,.79,.91],.454),
 'R4 • Complexion':('Kane_Skin',[1.0,.99,.98],.59),
 'R4 • Amber':('Kane_Eyes',[1.01,.94,.85],.34),
}
done={}; engine_mat={}
for n,(target,coef,rough) in rules.items():
 mat=bpy.data.materials.get(n)
 if not mat or not mat.node_tree:continue
 nt=mat.node_tree;changed=0
 for b in list(nt.nodes):
  if b.type=='BSDF_PRINCIPLED':
   # Skin's subdued diffusion remains separate from the steel / hair correction.
   color=b.inputs['Base Color'];tint(nt,color,coef,"Goal | measured palette tint")
   if not b.inputs['Roughness'].is_linked:b.inputs['Roughness'].default_value=rough
   if n in {'R4 • Ash hair','Kane • Ash hair'}:
    silver_tint(nt,color,.26)
    if 'Anisotropic IOR Level' in b.inputs:b.inputs['Anisotropic IOR Level'].default_value=.29
    if b.inputs['Specular IOR Level'].default_value>.29:b.inputs['Specular IOR Level'].default_value=.29
   if 'Oxblood' in n or 'Wine' in n:
    si=b.inputs['Sheen Weight'];si.default_value=min(si.default_value,.185)
   changed+=1
  elif b.type=='EMISSION' and n in {'R4 • Ash hair','Kane • Ash hair','R4 • Amber'}:
   tint(nt,b.inputs['Color'],coef,"Goal | preserve pigment depth")
   if 'Ash hair' in n:silver_tint(nt,b.inputs['Color'],.27)
   changed+=1
 engine_mat[target]={'factor':coef,'roughness':rough}
 done[n]={'count':changed,'factor':coef,'roughness':rough}
(root/'work/goal-pbr.json').write_text(json.dumps(engine_mat,indent=2))
out={'foreground_silver_vertices_gt_0.11':S,'scalp_envelope_clearance_vertices_moved':held,'cap_change':modstats(p-v),'scarf_reformed':modstats(d),'material_changes':done,'lighting_unchanged':True,'basis':'original canonical paints + skinned surface geometry; opposite-angle optional aid only'}
finish(root,stage,out,'Kane-R3-Head-Front.png')
