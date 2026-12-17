# Repair the far-side R4 projection seam and double-ear pigment exposed by the eight-view check.
import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
if bpy.context.scene.get('Rework milestone')!='Nape':raise ValueError('Nape expected')
face=bpy.data.objects['16 • Kane face'];vv=base(face);q=vv.copy()
def islands(o):
 n=len(o.data.vertices);par=list(range(n))
 def find(a):
  while par[a]!=a:par[a]=par[par[a]];a=par[a]
  return a
 for e in o.data.edges:
  a,b=e.vertices;par[find(a)]=find(b)
 by={}
 for j in range(n):by.setdefault(find(j),[]).append(j)
 return [np.array(x) for x in sorted(by.values(),key=lambda v:v[0])]
components=islands(face);sk=set(max(components,key=len));earidx=[v for v in components if len(v)==266];assert len(earidx)==2
bvh=BVHTree.FromPolygons([Vector(v) for v in vv],[list(p.vertices) for p in face.data.polygons if p.vertices[0] in sk])
def head(sg,y,z):
 h=bvh.ray_cast(Vector((sg*.22,y,z)),Vector((-sg,0,0)),.24)
 if h[0] is None:return .068
 return abs(h[0].x)
ear_w=np.zeros(len(vv),'f4')
for ix in earidx:
 sg=1 if vv[ix,0].mean()>0 else -1;center_y=.0042 if sg>0 else .0024;center_z=1.6894 if sg>0 else 1.6878
 rings=ix[:-2].reshape(11,24);rho=[.08,.20,.34,.47,.60,.74,.87,1,.88,.46,.08];elev=[.0019,.0020,.0036,.0044,.0049,.0046,.0091,.0067,.0018,-.0013,-.0022]
 for n in range(11):
  for k in range(24):
   phi=k*math.tau/24;s,c=math.sin(phi),math.cos(phi);a=rho[n]
   y=center_y+a*(.0199*c*(.83+.17*s)+.0057*s);z=center_z+a*(.0284*s-.0018*c)
   anti=.0027*math.exp(-.5*((n-4.9)/1.25)**2)*(.5+.5*math.cos(phi-1.1))
   trag=.0038*math.exp(-.5*((n-5.1)/1.32)**2)*math.exp(-.5*((math.cos(phi)+1)/.20)**2)
   lobe=.0020*max(0,-s)**2*math.exp(-.5*((n-6)/2.1)**2)
   x=sg*(head(sg,y,z)+elev[n]+anti+trag+lobe);q[rings[n,k]]=(x,y,z)
 q[ix[-2]]=(sg*(head(sg,center_y,center_z)+.0019),center_y,center_z);q[ix[-1]]=(sg*(head(sg,center_y,center_z)-.0022),center_y,center_z)
 ear_w[ix]=1.
apply(face,q-vv)
def texture_file(nt,p,name,uvname):
 im=bpy.data.images.get(name)
 if im is None:im=bpy.data.images.load(str(p));im.name=name;im.pack();im.filepath='//'+p.name
 uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map=uvname;t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.label=name;nt.links.new(uv.outputs['UV'],t.inputs[0]);return t.outputs[0]
def original_img(nt,name,uvname):
 uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map=uvname;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images[name];nt.links.new(uv.outputs[0],t.inputs[0]);return t.outputs[0]
def attribute(nt,nm):n=nt.nodes.new('ShaderNodeAttribute');n.attribute_name=nm;return n.outputs['Fac']
def mix(nt,a,b,fac):
 n=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(fac,n.inputs[0]);nt.links.new(a,n.inputs[1]);nt.links.new(b,n.inputs[2]);return n.outputs[0]
def clean_surface(nt,pig,weight,rgh,shine,light,tag):
 n=nt.nodes;link=nt.links.new;surf=n['Material Output'].inputs['Surface'];old=surf.links[0].from_socket
 bs=n.new('ShaderNodeBsdfPrincipled');bs.name=tag;link(pig,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=rgh;bs.inputs['Specular IOR Level'].default_value=shine
 em=n.new('ShaderNodeEmission');em.inputs['Strength'].default_value=.92;link(pig,em.inputs[0]);lt=n.new('ShaderNodeMixShader');lt.inputs[0].default_value=light;link(bs.outputs[0],lt.inputs[1]);link(em.outputs[0],lt.inputs[2]);m=n.new('ShaderNodeMixShader');link(weight,m.inputs[0]);link(old,m.inputs[1]);link(lt.outputs[0],m.inputs[2]);link(m.outputs[0],surf)
x,y,z=q.T;uv=np.column_stack((.5+(y+.015)/.322,.5+(z-1.690)/.322));image_uv(face,'RW | lateral glaze',uv)
# Replace the OLD projected ear on nearby skull, not just its bright center: the real ear only gets detail on its own surface.
weight=sm(.033,.072,np.abs(x-.001))*sm(-.080,-.043,y)*sm(.062,.030,y)*sm(1.568,1.610,z)*sm(1.750,1.714,z)
weight=np.maximum(weight,ear_w);attr(face,'RW.Temple.Clean',weight);attr(face,'RW.Ear.Exclusive',.85*ear_w)
mt=bpy.data.materials['R4 • Complexion'].node_tree;pig=texture_file(mt,root/'work/Owner-Temples-Clean.png','OWNER PATCH | clean lateral skin','RW | lateral glaze');ear_t=original_img(mt,'Kane-R3-Head-Side.png','RW | lateral glaze')
pig=mix(mt,pig,ear_t,attribute(mt,'RW.Ear.Exclusive'));clean_surface(mt,pig,attribute(mt,'RW.Temple.Clean'),.64,.12,.35,'RW | featureless temple and actual pinna')
nt=bpy.data.materials['R4 • Ash hair'].node_tree
for nm in ('17 • Ash hair','18 • Hair strands','20 • Loose hair'):
 ob=bpy.data.objects[nm];v=base(ob);x,y,z=v.T;side=sm(.021,.073,np.abs(x-.001));mid=sm(-.108,-.075,y)*(1-sm(.021,.087,y));w=.98*side*mid*sm(1.585,1.626,z)
 # The real silver forelock on his right belongs to the front; no mirrored scar or second silver flash.
 silver=(x<-.015)*sm(-.043,-.105,y)*g(z,1.758,.039);w*=1-.84*silver;attr(ob,'RW.Hair.SideClean',w)
pig=texture_file(nt,root/'work/Owner-Side-HairPigment.png','OWNER DETAIL | masked side fibre pigment','RW Profile fibre tint')
clean_surface(nt,pig,attribute(nt,'RW.Hair.SideClean'),.59,.115,.34,'RW | clean temple fibres')
rep={'stage':'Temples','native_ear_vertices_reshaped':int(sum(len(x) for x in earidx)),'sculpt':modstats(q-vv),'principle':'Only actual ear triangles receive the ear drawing. Featureless skin donor outside ear removes duplicate archived projection. Sides use hair-only protected pigment; no mirrored character markings.'}
finish(root,'Temples',rep,'Kane-R3-Head-Side.png')
