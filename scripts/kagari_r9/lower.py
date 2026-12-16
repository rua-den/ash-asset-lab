"""Kagari R9 light PBR tailor pass. Exact R8g GLB through live Blender MCP (lower meshes equal R7).
Edits localized to seven non-morph meshes. Original UV slots and weights retained.
"""
import bpy, math
import numpy as np
from mathutils import Vector
assert not bpy.app.background and bpy.types.blendermcp_server.running
O=bpy.data.objects
names=('K_Boots','K_BootWelts','K_Belt','K_Pouch','K_Hardware','K_LeatherRig','K_TrouserDetail')
assert [len(O[n].data.vertices)for n in names]==[3442,1532,1134,382,316,785,1638]
assert len(O['Armature'].data.bones)==65
assert not bpy.data.materials.get('KGR_R9_Lower_Leather')
rng=np.random.default_rng(77109)
tau=math.tau
# One packed shared atlas per channel. 160px per tile, twelve hand-tailored regions.
ss=160
pad=6
L=ss*4
res=ss-2*pad
Base=np.ones((L,L,4),dtype=np.float32)
Orm=np.ones_like(Base)
Nor=np.ones_like(Base)
Nor[:,:,:3]=(.5,.5,1.)
a,b=np.mgrid[0:ss,0:ss].astype(np.float32)
v=(a+.5-pad)/res;u=(b+.5-pad)/res
def soft(x):return np.clip(x,0.,1.)
def G(x,c,s): return np.exp(-((x-c)/s)**2)
def wig(u,v):return np.sin(tau*(u*4.7+v*3.1))+.51*np.cos(tau*(u*9.3+v*1.9))
def dash(u,v,f,count,width):
 return G(v,f,width)*soft(4*np.cos(tau*(count*u+v*.17))+.5)
def noise(u,v):
 return np.sin(tau*(u*21+v*3)+.97*np.sin(tau*(u*5-v*7)))*np.sin(tau*(v*28-u*5)+.6*np.cos(tau*(u*8+v*6)))
r=rng.normal(size=u.shape).astype(np.float32)
w=wig(u,v)
n=noise(u,v)
grain=.11*r+.23*n+.19*w
domains={
 0:((49,34,30),.46,.0), 1:((55,38,32),.42,.0), 2:((30,22,20),.79,.0), 3:((53,37,30),.48,.0),
 4:((53,36,28),.46,.0), 5:((146,110,66),.46,.77), 6:((40,35,36),.87,.0), 7:((92,55,39),.57,.0),
 8:((36,24,21),.61,.0), 9:((39,27,24),.57,.0), 10:((48,39,41),.77,.0), 11:((172,129,75),.41,.7)
}
def atlas_tile(k):
 c,rough,metal=domains[k]
 # Shallow irregular leather crazing. Ridge and dark cut use distinct responses.
 p=u*21+.47*np.sin(tau*(v*16+.09*w))+.17*n
 q=v*17+.52*np.sin(tau*(u*14+.08*w))+.12*n
 cut=soft(1-abs(np.sin(math.pi*p))*8)*soft(.38+.75*np.cos(tau*q/5))
 cut+=.65*soft(1-abs(np.sin(math.pi*q))*7)*soft(.24+.67*np.sin(tau*p/4))
 grainv=(grain*.23+.039*np.sin(5.3*p-2.34*q)+.032*n+.07*r+.037*np.sin(tau*(9.22*u-17.6*v)+p*.3))
 roughv=rough+.059*w+.037*r
 wear=0.;shadow=0.;seam=0.;h=(.042*r+.080*n-.27*cut)*.27
 if k==0: # upright shaft and ankle flex; scars follow the bend.
  center=.5+.027*np.sin(7.0*v)+.006*np.sin(31*v)
  seam=G(u,center+.011,.0032)*soft(4*np.cos(tau*v*70)+.37)*soft(40*(v-.20))
  seam+=G(u,center-.011,.0032)*soft(4*np.cos(tau*v*71+.9)+.37)*soft(40*(v-.20))
  shadow+=.34*G(u,center,.010)
  wear+=.25*G(v,.91+.023*n,.017)+.26*G(u,center,.025)*soft(v+.31)
  for j in range(7):
   z=.26+.028*j+.013*np.cos(tau*(u*2+j*.23))+.009*np.sin(tau*(u*3+j*.13))
   wrinkle=G(v,z,.0051)*soft(.52+.63*np.cos(tau*(u+.09*j)))
   wear+=.125*wrinkle;shadow+=.18*G(v,z-.007,.006)*soft(.40+.65*np.cos(tau*(u+.09*j)))
   h-=wrinkle*.09
  wear+=.18*G(v,.25,.095)*G(u,.19,.17)
 if k==1: # toe-cap sweep, hand-applied scuffs and toe stitching.
  cap=.262+.112*((u-.53)*2)**2+.009*np.sin(12*u)
  seam+=dash(u,v,cap+.012,22,.0051)
  wear+=.20*G(v,cap,.023)+.35*G(v,.18,.13)*G(u,.61,.4)
  shadow+=.30*G(v,cap-.009,.008)
  for j in range(3):
   t=.43+j*.042+.095*(u-.54)**2+.011*np.sin(u*10+j)
   crease=G(v,t,.006)*G(u,.52,.33)
   shadow+=.20*crease;wear+=.15*G(v,t+.012,.007)*G(u,.52,.29);h-=.08*crease
 if k==2: # heel and fore-foot relief formed into the sole, not painted orange.
  lat=abs(u-.5)
  fore=soft((.49-v)*50); aft=soft((v-.673)*50)
  lugs=soft(10*(abs(np.sin(tau*(u*3+.08*np.sin(tau*v*5))))-.23))
  lugs*=soft(11*(abs(np.sin(tau*(v*5.4+.16*np.abs(u-.5))))-.29))
  splits=soft(10*(G(u,.50,.31)-.11))
  lugs*=splits*soft(fore+aft)
  h+=lugs*.33
  shadow+=.43*(1-lugs)
  wear+=.22*lugs
 if k==3 or k==9: # burnished straps with selvedge and incised stitch rows.
  edge=np.minimum(abs(v-.10),abs(v-.90))
  seam+=.69*(dash(u,v,.145,56,.011)+dash(u,v,.855,56,.011))
  wear+=.19*G(edge,.004,.019)+.09*G(edge,.049,.034)
  shadow+=.33*G(edge,.029,.016)
  h+= .12*G(edge,.006,.022)
 if k==4: # satchel: rolled flap edge and cushion panel perimeter.
  arc=.56-.08*(1-((u-.5)*2)**2)
  edge=np.minimum(abs(u-.069),abs(u-.936))
  seam+=G(edge,0,.009)*soft(4*np.cos(2*pi*v*26)+.35)
  seam+=dash(u,v,arc,25,.0085)+dash(u,v,.092,25,.0085)
  shadow+=.34*G(v,arc+.017,.012)+.22*G(edge,-.009,.012)
  wear+=.32*G(v,arc-.005,.026)+.24*G(edge,0.,.044)
  wear+=.17*G(v,.11,.11)*G(u,.62,.25)
  roughv-=.12*G(v,arc,.09)
 if k==5 or k==11: # tarnished brass with long directional burnisher marks.
  scoring=soft(.5+.25*np.sin(tau*(u*89+v*11+w))+.21*r)
  ox=soft(.23+.35*np.sin(tau*(u*4.5-v*2.9)+w)+.38*n+.11*r)
  shadow+=.49*ox
  wear+=.19*(1-ox)+.14*scoring
  roughv+=.15*ox
  h+=.05*scoring-.17*ox
  grainv*=.42
 if k in (6,10):
  twill=np.sin(tau*(46*u+55*v)+.76*np.sin(tau*78*v))*np.sin(tau*(77*u-26*v))
  grainv*=.42
  grainv+=.095*twill
  h=.15*twill+.016*r
  wear+=.075*wig(v,u)
 if k==7 or k==8:
  seam+=dash(u,v,.87,49,.015)
  wear+=.32*G(v,.90,.055)+.26*G(v,.15,.025)
  h+=.09*G(v,.90,.037)
  shadow+=.34*G(v,.70,.11)
 rgb=np.array(c,dtype=np.float32)[None,None,:]*(1+grainv[:,:,None]+np.asarray(wear)[:,:,None]-.43*cut[:,:,None]-np.asarray(shadow)[:,:,None]) if not np.isscalar(wear) and not np.isscalar(shadow) else np.array(c,dtype=np.float32)[None,None,:]*(1+(grainv+wear-.43*cut-shadow)[:,:,None])
 st=np.clip(np.broadcast_to(seam,u.shape)*.45,0.,.64)
 rgb=rgb*(1-st)[:,:,None]+np.array((151,102,61),dtype=np.float32)[None,None,:]*st[:,:,None]
 roughv-=np.asarray(wear)*.14
 hv,hu=np.gradient(h.astype(np.float32));gain=2.15 if k!=2 else 8.8
 N=np.stack((-hu*gain,-hv*gain,np.ones_like(hv)),axis=-1)
 N*=.5/np.linalg.norm(N,axis=-1,keepdims=True)
 x=(k%4)*ss;y=(k//4)*ss
 area=np.s_[y:y+ss,x:x+ss]
 Base[area][:,:,:3]=np.clip(np.round(rgb)/255.,0.,1.)
 Orm[area][:,:,0]=np.round(soft(1.0-.42*np.asarray(shadow))*51.)/51.
 Orm[area][:,:,1]=np.round(np.clip(roughv,.25,.94)*77.)/77.
 Orm[area][:,:,2]=metal
 Nor[area][:,:,:3]=np.round((N+.5)*93.)/93.
from math import pi,atan2,cos,sin,floor
for i in domains:atlas_tile(i)
def image(n,buf,color):
 img=bpy.data.images.new(n,L,L,alpha=False,float_buffer=False)
 img.colorspace_settings.name=color
 img.pixels.foreach_set(buf.ravel());img.update();img.pack()
 return img
al=image('KGR_R9_Lower_Albedo',Base,'sRGB');orm=image('KGR_R9_Lower_ORM',Orm,'Non-Color');nor=image('KGR_R9_Lower_Normal',Nor,'Non-Color')
def material(name):
 m=bpy.data.materials.new('KGR_R9_Lower_'+name);m.use_nodes=True
 nd=m.node_tree.nodes;lk=m.node_tree.links
 p=next(n for n in nd if n.type=='BSDF_PRINCIPLED')
 p.inputs['Specular IOR Level'].default_value=.38
 def src(img,pos):
  n=nd.new('ShaderNodeTexImage');n.image=img;n.location=pos
  n.extension='EXTEND'
  return n
 c=src(al,(-650,340));out=src(orm,(-650,20));normal=src(nor,(-650,-320))
 o=nd.new('ShaderNodeSeparateColor');o.location=(-400,20)
 n=nd.new('ShaderNodeNormalMap');n.location=(-390,-300);n.inputs['Strength'].default_value=.59
 lk.new(c.outputs['Color'],p.inputs['Base Color'])
 lk.new(out.outputs['Color'],o.inputs['Color'])
 lk.new(o.outputs['Green'],p.inputs['Roughness'])
 lk.new(o.outputs['Blue'],p.inputs['Metallic'])
 lk.new(normal.outputs['Color'],n.inputs['Color'])
 lk.new(n.outputs['Normal'],p.inputs['Normal'])
 nd.active=c
 return m
default=material('Leather')
metal_mat=default.copy();metal_mat.name='KGR_R9_Lower_Brass'
sole_mat=default.copy();sole_mat.name='KGR_R9_Lower_SolesAndCloth'
def tile(k,u,v):
 x=(k%4)*ss;y=(k//4)*ss
 return ((x+pad+res*u)/L,(y+pad+res*v)/L)
def frac(x): return x-floor(x)
def lim(x):return max(0.,min(1.,x))
def center(o,p):
 x,y,z=p;side=1 if x>0 else -1
 return side
def cyc(a):
 lo=min(a);hi=max(a)
 return (lo,hi)if hi-lo>.5 else None
def remap(ob):
 me=ob.data;uv=me.uv_layers.active.data;mat=[m.name.split('KGR_R7_')[-1]for m in me.materials]
 for poly in me.polygons:
  seq=poly.loop_indices
  x,y,z=poly.center
  nx,ny,nz=poly.normal
  m=mat[poly.material_index]
  side=1 if x>0 else -1
  code=3
  if m=='OldBrass':code=5
  elif m=='BrassHighlight':code=11
  elif m=='BlindSole':code=8
  elif m=='Cord':code=7
  elif ob.name=='K_TrouserDetail':code=10 if m=='FoldLip'else 6
  if ob.name=='K_Boots':
   if m=='BlindSole' and z<.082 and nz<-.52:code=2
   elif m=='BlindSole' and z<.078:code=8
   elif m=='BlindSole' and z>.30:code=9
   elif z<.184:code=1
   else:code=0
  elif ob.name=='K_Pouch' and code in (3,7):code=4
  elif ob.name=='K_BootWelts'and code==3:code=9
  elif ob.name=='K_Belt'and m=='Burnish':code=7
  out=[]
  for li in seq:
   p=me.vertices[me.loops[li].vertex_index].co
   px,py,pz=p
   ax=px-side*.111
   u,v=uv[li].uv[:]
   if code==0:
    u=frac(.5+atan2(ax,-(py-.074))/(2*pi));v=lim(pz/.497)
   elif code==1:
    # Continuous unfolded toe patch and sides; the only upper seam is under the existing ankle belt.
    u=lim(.5+atan2(ax/.069,max(.015,pz-.015)/.104)*.31)
    v=lim(.88*(py+.161)/.323+.12*pz/.189)
   elif code==2:
    u=lim(.5+ax/.145);v=lim((py+.161)/.323)
   elif code==4:
    u=lim(.5+(-.48*(px-.162)+.877*(py+.106))/.088)
    v=lim((pz-.933)/.140)
   elif code in (3,7,8,9) and ob.name=='K_BootWelts':
    u=frac(.5+atan2(ax,-(py-.076))/(2*pi))
    v=lim(.5+(pz-(.453 if z>.32 else .193))/.038)
    if z<.16:u=lim(.5+ax/.095);v=lim((py+.14)/.18)
   elif code in (3,7,8,9) and ob.name=='K_Boots':
    u=frac(.5+atan2(ax,-(py-.034))/(2*pi))
    v=lim((pz+.033)/.092)
    if z>.30:v=lim((pz-.429)/.070)
   elif code in (3,7,8,9) and ob.name=='K_LeatherRig':
    co=atan2(px+.09,-(py-.025))
    u=frac(.5+co/(2*pi))
    v=lim(.5+(pz-(.805 if z>.76 else .706)-(.008 if z>.76 else .006)*sin(co))/.030)
   elif code in (3,7,8,9) and ob.name=='K_Belt' and z>1.05:
    co=atan2(px,-py)
    u=frac(.5+co/(2*pi))
    v=lim(.5+(pz-1.078-.029*(1-cos(co))*.5-.019*abs(sin(co)))/.043)
   else:
    a0=uv[seq[0]].uv
    u=lim(frac(a0.x*.55+.48)+(u-a0.x)*.55)
    v=lim(frac(a0.y*.53+.46)+(v-a0.y)*.53)
   out.append((u,v))
  if code in (0,3,7,8,9) and cyc([x for x,_ in out]):
   if max(x for x,_ in out)>.9 and min(x for x,_ in out)<.10:
    out=[(1.,y) if x<.1 else (x,y)for x,y in out]if sum(x>.5 for x,_ in out)>1 else [(0.,y)if x>.9 else (x,y)for x,y in out]
  for li,(u,v)in zip(seq,out):uv[li].uv=tile(code,u,v)
 # Preserve dedicated material slots without mutating the shared R7 slots.
 # A distinct local copy per slot keeps export cardinality stable.
 for i,mm in enumerate(mat):
  me.materials[i]=metal_mat if mm in ('OldBrass','BrassHighlight') else sole_mat if mm=='BlindSole' or ob.name=='K_TrouserDetail' else default
 me.update()
 print(ob.name,len(me.vertices),len(me.polygons),len(me.materials))

from mathutils.bvhtree import BVHTree
boot=O['K_Boots']
# A tapered sole edge and subtler differentiated toe tip without increasing
# heel/toe envelope, touching bind, or moving the planted underside.
sole=set(i for p in boot.data.polygons if p.material_index==1 for i in p.vertices if p.center.z<.083)
mates={tuple(round(k,5)for k in boot.data.vertices[j].co)for j in sole}
count=0
for vtx in boot.data.vertices:
 p=vtx.co
 x,y,z=p
 side=1 if x>0 else -1
 c=side*.111
 if z<.092:
  amp=max(0.,1-abs((z-.034)/.057))
  if tuple(round(k,5)for k in p) in mates:
   p.x=c+(x-c)*(1-.047*amp)
   if y<-.094:p.y=y+.0031*amp
  else:
   # A little more round on the anatomical left, the other worn flatter.
   if y<-.099:p.y=y+(.0019 if x>0 else .0032)*amp
 elif .093<z<.175 and y<.05:
  taper=math.exp(-((z-.141)/.028)**2)
  d=Vector((x-c,y-.071,0.)).normalized()
  p-=d*(.0024*taper*max(0.,.36+.65*cos(z*261-34*x+22*y)))
  count+=1
boot.data.update()
wel=O['K_BootWelts']
# Re-bed the existing toe seam on the actual skinned boot's rest silhouette.
tri=[p.vertices[:]for p in boot.data.polygons if p.material_index!=1]
tree=BVHTree.FromPolygons([v.co for v in boot.data.vertices],tri,all_triangles=True)
for vtx in wel.data.vertices:
 x,y,z=vtx.co
 if -.12<y<-.053 and z<.130:
  pt,_,_,_=tree.ray_cast(Vector((x,y,.16)),Vector((0,0,-1)),.14)
  if pt is not None and abs(pt.z-z)<.009:
   vtx.co.z=pt.z+.0016
wel.data.update()
# Tiny squared/flattened stamping on the existing buckle rims (not studs).
for name,matid,zones in [('K_Belt',3,[(0.,1.08,-.116)]),('K_BootWelts',2,[(.146,.192,.022),(-.145,.192,.021)])]:
 obj=O[name]
 ids={i for p in obj.data.polygons if p.material_index==matid for i in p.vertices}
 for i in ids:
  pt=obj.data.vertices[i].co
  for x,z,y in zones:
   dx=pt.x-x;dz=pt.z-z;dy=pt.y-y
   if abs(dx)<.034 and abs(dz)<.028 and abs(dy)<.027:
    # Keep the inside wall/heel contact behind, sharpen bright outer lip.
    pt.z=z+dz*1.024
    if dy<0.:pt.y=y+dy*1.03
    break
 obj.data.update()

for name in names:
 remap(O[name])
bpy.context.view_layer.update()
print('R9 F atlas, boot sole/toe seam and buckle edge fitting; no shared material or animation edits.')
