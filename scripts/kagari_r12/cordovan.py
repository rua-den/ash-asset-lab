"""Kagari R12 segmented boot leather and belt finishing.
Execute via Blender MCP GUI on exact integrated g11e (5750b411...).
Three shared textures on existing slots of K_Boots, K_BootWelts, K_Belt only.
No UV, mesh, skin, rig, animation or pouch changes.
"""
import math,bpy,numpy as np
from math import tau
assert not bpy.app.background and bpy.types.blendermcp_server.running
O=bpy.data.objects
assert [(len(O[n].data.vertices),len(O[n].data.polygons)) for n in ('K_Boots','K_BootWelts','K_Belt')]==[(3750,3111),(1618,1424),(1172,1075)]
A=bpy.data.objects['Armature']
assert len(A.data.bones)==65 and len(A.animation_data.nla_tracks)==53
channels=('Albedo','Normal','ORM')
old=[bpy.data.images['KGR_R9_Lower_'+name] for name in channels]
W=640; S=160
assert all(tuple(im.size)==(W,W) for im in old)
def pixels(im):
 dst=np.empty(W*W*4,np.float32);im.pixels.foreach_get(dst)
 return dst.reshape((W,W,4))
stacks=[pixels(im) for im in old]
B,N,R=stacks
# Locked UV template: only prepare tiles actually read by these three meshes.
# Other tiles are filled single-valued, keeping the packed atlas small.
used=set()
slot_names={n:[m.name for m in O[n].data.materials]for n in ('K_Boots','K_BootWelts','K_Belt')}
for name in slot_names:
 mesh=O[name].data
 uv=mesh.uv_layers.active.data
 used.update((int(q.uv[0]*4.)+4*int(q.uv[1]*4.)) for q in uv)
assert used=={0,1,2,3,5,7,8,9,11},used
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
# Official R9 atlas padding is 6 px around the 148 px unwrap domain.
u=(xx+.5-6.)/148.;v=(yy+.5-6.)/148.
rng=np.random.default_rng(782203)
micro=rng.standard_normal((S,S)).astype(np.float32)
def sat(x): return np.clip(x,0.,1.)
def G(x,c,w):return np.exp(-((x-c)/w)**2)
def smooth(a,b,x):
 t=sat((x-a)/(b-a))
 return t*t*(3.-2.*t)
def dash(x,n,j=0.):return smooth(-.05,.48,np.cos(tau*(n*x+j)))**1.5
def periodic_dist(x,p):return np.abs(np.remainder(x-p+.5,1.)-.5)
shale=(np.sin(tau*(2.32*u+3.22*v))+.47*np.cos(tau*(5.73*u-8.37*v))+.19*np.sin(tau*(13.3*u+16.4*v)))
freckle=np.sin(tau*(12.2*u+8.9*v)+.82*np.sin(tau*(4.2*u-6.67*v)))*np.cos(tau*(13.3*u-9.7*v))
for k in range(16):
 y=(k//4)*S;x=(k%4)*S;a=np.s_[y:y+S,x:x+S]
 if k not in used:
  B[a][:,:,:3]=(.183,.126,.109);N[a][:,:,:3]=(.5,.5,1.);R[a][:,:,:3]=(1.,.57,0.)
  continue
 h=np.zeros_like(u); shine=np.zeros_like(u);shade=np.zeros_like(u);rough=np.zeros_like(u);seam=np.zeros_like(u)
 def fold(q,w,e,hgain=1.,shgain=1.):
  global h,shine,shade,rough
  arc=G(v,q,w)*e;valley=G(v,q-.012,w*.67)*e
  shadow=G(v,q+.010,w*1.35)*e
  h+=hgain*(.102*arc-.055*valley-.010*shadow)
  shine+=shgain*.27*arc;shade+=shgain*(.28*valley+.12*shadow)
  rough-=.095*rough*arc+.075*arc
 if k==0:
  # Tension drapes off the buckle, leaving three hooked rolls under a long calf panel.
  face=G(periodic_dist(u,.51),0.,.29)
  strain=G(periodic_dist(u,.53),0.,.415)
  for j in range(4):
   q=.397+.033*j+.011*np.sin(tau*(1.27*u+.16*j))+.013*np.sin(tau*(2.7*u+.15*j))+.006*np.sin(tau*(5.2*u-.29*j))
   envelope=strain*(.46+.51*G(periodic_dist(u,.37+.07*j),0.,.185))
   fold(q,.009+.0015*j,envelope,.96-.10*j,.96-.10*j)
  for j in range(2):
   q=.405+.059*j+.022*np.cos(tau*(2.12*u+.45*j))
   e=G(np.minimum(np.abs(u),np.abs(1-u)),0.,.19)*.70
   fold(q,.013,e, .74,.64)
  vertical=smooth(.43,.57,v)*smooth(.967,.88,v)
  for p,j in ((.311,0),(.699,1),(.025,2)):
   line=periodic_dist(u,p+.010*np.sin(v*7+j)+.018*(v-.60))
   cord=G(line,0.,.0065)*vertical
   trim=G(line,.011,.0040)*vertical
   ss=G(line,.018,.0037)*vertical*dash(v,31,.24*j)
   h+=.083*cord-.039*trim+.031*ss
   seam+=.69*ss
   shade+=.22*trim
   shine+=.21*cord
  shine+=.135*face*(.53+.28*shale)*G(v,.77,.21)
  shade+=.15*(1.-face)*G(v,.66,.28)
  rough+=.047*G(v,.65,.26)-.045*face*G(v,.82,.21)
 if k==1:
  # Fan creases across flexing vamp, separate rolled toe binding and scored wear.
  for j in range(4):
   q=.474+.049*j+.072*(2*u-1.)**2+.027*np.sin(tau*(u*.68+.325*j))+.009*np.sin(tau*(3.2*u+.24*j))
   spread=G(u,.54-.04*j,.253+.026*j)*(.89+.10*freckle)
   fold(q,.0095+.0012*j,spread,1.05-.13*j,.98-.10*j)
  cap=.251+.123*(2.*(u-.53))**2+.012*np.sin(11.*u)
  roll=G(v,cap+.004,.010)
  welt=G(v,cap-.010,.006)
  stitch=G(v,cap+.020,.004)*dash(u,23)
  h+=.096*roll-.069*welt+.038*stitch
  seam+=.56*stitch
  shine+=.26*roll+.175*G(v,.18,.097)*G(u,.59,.32)*(.52+.36*shale+.16*micro)
  shade+=.25*welt
  rough-=.098*G(v,.14,.115)*G(u,.40,.32)
 if k==2:
  # Broken raised tread, cleats and compression scuffs. Underside only.
  toe=G(v,.23,.30)*smooth(.64,.32,v)
  heel=G(v,.85,.150)*smooth(.61,.76,v)
  edge=smooth(.0,.135,u)*smooth(1.,.865,u)
  across=smooth(.03,.25,np.cos(tau*(u*4.0+(v-.5)*.26)))
  along=smooth(-.33,-.05,np.cos(tau*(v*8.0+.42*np.abs(u-.5)+.020*shale)))
  block=(toe*.98+heel)*edge*across*along
  rim=(G(u,.079,.027)+G(u,.921,.027))*smooth(.015,.10,v)*smooth(1.0,.91,v)
  h+=.25*block+.12*rim
  shine+=.22*block+.21*rim
  shade+=.20*(1.-sat(block+rim))
  rough+=.05*block
 if k in (8,9):
  # Welt stack and rolled calf lip: accent not bright orange.
  ridge=G(v,.655+.029*np.sin(tau*(3*u+.1)),.036)
  notch=G(v,.599+.023*np.sin(tau*3*u),.021)
  thread=G(v,.744+.009*np.sin(tau*u*2),.019)*dash(u,43,.28)
  h+=.122*ridge-.058*notch+.051*thread
  seam+=.55*thread
  shine+=.31*ridge; shade+=.28*notch
 if k in (3,7):
  # Skived brown belt edge and real saddle stitches, not all-over gloss.
  place=v-.013*np.sin(tau*(u*2.4))-.006*np.sin(tau*(u*8.3))
  for tail in (.137,.853):
   lip=G(place,tail,.013)
   track=G(place,tail+(.027 if tail<.5 else -.027),.013)
   thread=track*dash(u,42,.2)
   shade+=.22*lip;h+=.067*thread-.061*lip
   seam+=.49*thread;shine+=.16*track
  shine+=.077*freckle;rough+=.041*shale
 if k in (5,11):
  # Old cast brass with rubbed bevel and directional tool scores.
  ang=tau*(3.23*u+2.68*v)+.45*np.sin(tau*(9.2*u-5.3*v))
  tarn=smooth(-.22,.85,shale*.66+freckle*.37)
  crescent=G(v,.38+.14*np.sin(ang),.19)
  score=G(np.cos(tau*(u*38.5+v*7.5+.24*shale)),1.,.10)*tarn
  shine+=.24*crescent*(1-tarn*.58);shade+=.17*tarn+.072*score
  rough+=.104*tarn-.09*crescent*(1.-tarn)
  h-=.038*score
 source=B[a][:,:,:3].copy()
 tonal=(1.+shine-shade)[...,None]
 B[a][:,:,:3]=np.clip(source*tonal + shine[...,None]*np.array([.045,.037,.030],np.float32),0.,1.)
 mix=sat(seam*.52)[...,None]
 hue=np.array([.49,.342,.22],np.float32)
 B[a][:,:,:3]=B[a][:,:,:3]*(1-mix)+mix*hue
 oldv=N[a][:,:,:3].copy()*2.-1.
 hv,hu=np.gradient(h); strength=3.5 if k!=2 else 5.9
 nu=oldv[:,:,0]-hu*strength;nv=oldv[:,:,1]-hv*strength;nz=np.maximum(.39,oldv[:,:,2])
 n=np.stack([nu,nv,nz],axis=-1)
 N[a][:,:,:3]=(n/np.linalg.norm(n,axis=-1,keepdims=True))*.5+.5
 R[a][:,:,0]=np.clip(R[a][:,:,0]*(1.-.28*shade),0.67,1.)
 R[a][:,:,1]=np.clip(R[a][:,:,1]+rough,.25,.93)
 # Texture stores original metallic in blue. Nothing metalness-changed.
 B[a][:,:,:3]=np.round(B[a][:,:,:3]*255.)/255.
 N[a][:,:,:3]=np.round(N[a][:,:,:3]*149.)/149.
 R[a][:,:,0]=np.round(R[a][:,:,0]*63.)/63.
 R[a][:,:,1]=np.round(R[a][:,:,1]*107.)/107.
ims={}
for c,arr,z in zip(channels,stacks,old):
 img=bpy.data.images.new('KGR_R12_Cordovan_'+c,W,W,alpha=False,float_buffer=False)
 img.colorspace_settings.name=z.colorspace_settings.name
 img.pixels.foreach_set(arr.ravel());img.update();img.pack()
 ims[z.name]=img
print('Cordovan textures',[(x.name,x.packed_file.size)for x in ims.values()])
assert sum(x.packed_file.size for x in ims.values())<1700000
mats={}
stem='KGR_R9_Lower_'
for name in set(m for row in slot_names.values() for m in row):
 base=bpy.data.materials[name]
 new=base.copy();new.name='KGR_R12_Cordovan_'+name.removeprefix(stem)
 for node in new.node_tree.nodes:
  if node.type=='TEX_IMAGE' and node.image and node.image.name in ims:
   node.image=ims[node.image.name]
   if node.image.name.endswith('_Albedo'):new.node_tree.nodes.active=node
  # Scale from the restrained old micrograin to include broader rolled leather.
  if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.77
 mats[name]=new
for name,row in slot_names.items():
 for i,m in enumerate(row):O[name].data.materials[i]=mats[m]
bpy.context.view_layer.update()
print('R12 Cordovan finish (existing UV and slots):',slot_names)
