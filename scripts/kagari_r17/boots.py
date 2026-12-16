"""R17 antique boot leather surface edition, exact g16e and live Blender MCP.
Changes only boot-only regions in the three existing R15 same-slot atlases.
No picture of the Goal is embedded, no shared belt pixels, geometry or rig edits.
"""
import bpy,numpy as np
from math import tau
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
O=bpy.data.objects
assert len(O['Armature'].data.bones)==65 and len(O['Armature'].animation_data.nla_tracks)==53
expected={'K_Boots':(3750,3111),'K_BootWelts':(1618,1424),'K_Belt':(1172,1075)}
for n,(v,p) in expected.items():
 q=O[n].data
 assert len(q.vertices)==v and len(q.polygons)==p and not q.shape_keys
stem='KGR_R15_AnkleLeather_'
new='KGR_R17_BurnishedBoot_'
mats={m for m in bpy.data.materials if m.name.startswith(stem)}
uses={o.name for o in bpy.context.scene.objects if o.type=='MESH' and any(m in mats for m in o.data.materials)}
assert uses==set(expected),uses
def U(ob):
 return {int(4*t.uv.x)+4*int(4*t.uv.y) for t in ob.data.uv_layers.active.data}
bootTiles=U(O['K_Boots'])|U(O['K_BootWelts'])
beltTiles=U(O['K_Belt'])
assert beltTiles=={3,5,7,8,11},beltTiles
assert bootTiles-beltTiles=={0,1,2,9},bootTiles-beltTiles
keys=('Albedo','Normal','ORM')
W=640
old=[bpy.data.images[stem+k]for k in keys]
assert all(tuple(m.size)==(W,W)for m in old)
def read(im):
 p=np.empty(W*W*4,'f')
 im.pixels.foreach_get(p);return p.reshape(W,W,4)
B,N,R=map(read,old)
D=160
iy,ix=np.mgrid[0:D,0:D].astype('f')
u=(ix+.5-6.)/148.;v=(iy+.5-6.)/148.
def S(t,a,b):
 x=np.clip((t-a)/(b-a),0.,1.);return x*x*(3.-2.*x)
def G(t,c,r):return np.exp(-((t-c)/r)**2)
def sw(t):return np.sin(tau*t)
def cw(t):return np.cos(tau*t)
def dash(x,count,phase=0.):return S(cw(x*count+phase),.03,.59)
def zero():return np.zeros_like(u)
def sat(x):return np.clip(x,0.,1.)
x=(u-.5)
# Leather scale across pebbles and larger burnished panels; no full-wrap spec line.
pigment=.43*sw(3.1*u-5.7*v+.47*sw(5.8*v))+ .23*cw(5.36*u+6.29*v)+.17*sw(11.53*u+7.92*v)
grain=.53*sw(19.7*u+13.3*v+.59*sw(u*5.75-v*9.24))*cw(13.58*u-11.16*v)+.26*cw(39.6*u+17.3*v)
scar=G(sw(5.2*u+23.8*v+.051*sw(8.5*u)),.0,.137)*S(pigment,.31,.71)
for k in sorted(bootTiles-beltTiles):
 x0=(k%4)*D;y0=(k//4)*D
 area=np.s_[y0:y0+D,x0:x0+D]
 c=B[area][:,:,:3].copy()
 h=zero();power=zero();shade=zero();slick=zero();ash=zero();sew=zero()
 def pleat(path,width,env,hand=1.):
  # Base valley and one broad folded shoulder, with a narrower turned lip.
  # Explicitly avoid a perfectly periodic pattern of horizontal scratch lines.
  global h,power,shade,slick
  crest=G(v,path,width)*env
  tucked=G(v,path-.0125,width*.72)*env
  slope=G(v,path+.012,width*1.92)*env
  before=G(v,path-.022,width*1.19)*env
  rib=G(v,path+.0085,width*.62)*env
  h+=hand*(.278*crest-.157*tucked+.115*slope-.094*before)
  power+=hand*(.24*crest+.16*rib)
  shade+=hand*(.312*tucked+.095*before)
  slick+=hand*(.089*crest+.040*rib)
 if k==0:
  # Ankle pressure spreads into the calf shell with three differing sweeps.
  z0=.406+.062*sw(.95*u+.27)+.017*sw(2.5*u+.81)
  pleat(z0,.014,G(u,.61,.301)*(.63+.35*G(u,.40,.25)),.95)
  z1=.476+.060*sw(.97*u+.92)+.020*sw(2.22*u+.07)
  pleat(z1,.015,G(u,.37,.214)+.28*G(u,.74,.25),.84)
  z2=.534+.061*sw(1.43*u+.57)-.018*cw(3.65*u+.2)
  pleat(z2,.016,G(u,.524,.24)*(.68+.24*sw(u*2.2)),.52)
  # New stroke along already existing central shaft seam: narrow saddle-hole
  # embroidery and a skived guard, not a new bright/bulky pad or a stripe.
  body=S(v,.45,.555)*S(v,.941,.779)
  spine=.495+.011*sw(2.11*v)+.006*cw(3.62*v+.16)
  for q,offset in ((0,-.021),(1,.023)):
   grooves=G(u,spine+offset,.0047)*body
   roll=G(u,spine+offset*1.31,.0064)*body
   thread=G(u,spine+offset*1.68,.0037)*body*dash(v,29.,offset*9.)
   shade+=.247*grooves;power+=.204*roll;h+=.105*roll-.07*grooves
   h+=.062*thread;sew+=.68*thread
  base=.825+.020*sw(1.8*u+.12)+.011*sw(3.51*u+.84)
  cap=G(v,base,.013)
  join=G(v,base-.0106,.0075)
  line=G(v,base+.0172,.0050)*dash(u,37.5,.08)
  h+=.129*cap-.068*join+.055*line
  shade+=.247*join;sew+=.68*line;power+=.19*cap
  ash+=.27*scar*(.45+.55*G(u,.60,.31))
  target=.676+.024*pigment+.040*G(v,.842,.10)
  tone=(.797,.826,.871)
 if k==1:
  # Four nonparallel leather gathers below the buckle. These controlled
  # arcs are thick across the sides and peter out at the laced tongue.
  tongue=G(u,.50,.088)*S(v,.381,.441)*S(v,.615,.552)
  z0=.518+.17*x+.039*sw(u*1.4+.28)+.015*cw(u*3.2)
  z1=.582-.137*x+.068*sw(u*1.16+.66)+.019*sw(3.07*u+.27)
  z2=.648+.129*x+.053*sw(u*1.21+.41)+.019*sw(3.7*u+.66)
  z3=.722-.13*x+.067*sw(u*1.44+.84)+.011*cw(4.1*u)
  pleat(z0,.0146,(.84*G(u,.301,.17)+.72*G(u,.686,.158))*(1.-.64*tongue),.93)
  pleat(z1,.0163,(.84*G(u,.33,.126)+.93*G(u,.665,.151))*(1.-.52*tongue),1.09)
  pleat(z2,.0176,.96*G(u,.444,.206)+.37*G(u,.712,.16),1.)
  pleat(z3,.0146,.48*G(u,.358,.23)+.36*G(u,.734,.151),.71)
  # A laid cap wraps the squared toe, ending with a slim double stitched
  # welt. Preserve the quieter lace work of the existing mid vamp.
  toe=.257+.116*(2.*(u-.518))**2+.010*sw(1.95*u+.24)
  lip=G(v,toe,.0127)
  fold=G(v,toe-.012,.0066)
  row=G(v,toe+.0157,.0048)*dash(u,25.4,.12)
  hint=G(v,toe+.0230,.0030)*dash(u,25.4,.31)
  pigmentToe=G(v,.123,.116)*G(u,.501,.345)
  shadowSide=(G(u,.19,.117)+G(u,.811,.119))*G(v,.181,.147)
  h+=.157*lip-.094*fold+.068*row+.03*hint
  power+=.219*lip+.103*pigmentToe*sat(.64+.51*pigment)
  shade+=.282*fold+.21*shadowSide
  sew+=.79*row+.27*hint
  # Rubbed patches, short scratches and a dark mildewed tendon above the heel.
  ash+=.34*scar*G(v,.125,.098)+.18*G(u,.6,.38)*G(v,.803,.132)*sat(.4+.7*pigment)
  target=.694+.021*pigment-.049*pigmentToe+.018*shadowSide
  tone=(.786,.802,.846)
 if k==2:
  fore=S(v,.593,.441);Heel=S(v,.634,.763)
  curv=G(u,.085,.026)+G(u,.913,.026)
  bevely=G(v,.094,.022)+G(v,.912,.037)
  tread1=S(cw(u*3.8+.24*sw(v*2.8)),-.21,.34)
  tread2=S(cw(8.76*v+.52*(u-.52)**2),-.09,.51)
  relief=(fore*.88+Heel)*tread1*tread2*S(u,0.,.16)*S(u,1.,.86)
  heelstep=G(v,.743+.042*cw(u*1.38),.022)*Heel
  h+=.245*relief+.147*curv+.105*bevely+.081*heelstep
  shade+=.176*(1.-sat(relief+.73*curv))+.098*G(v,.60,.074)
  power+=.243*relief+.184*curv+.19*heelstep
  ash+=.155*scar*relief
  target=.791+.086*relief+.027*pigment-.065*heelstep
  tone=(.899,.91,.92)
 if k==9:
  # Folded leather binding and button-hole arches on already existing straps.
  for j,e0 in enumerate((.18,.791)):
   e0+=.013*sw(1.97*u+.22*j)+.005*sw(4.2*u+.63*j)
   sink=G(v,e0,.017);edge=G(v,e0+(.036 if j==0 else -.037),.016)
   stitch=G(v,e0+(.061 if j==0 else -.058),.009)*dash(u,36.8,.17*j)
   h+=.124*edge-.086*sink+.071*stitch
   power+=.192*edge;shade+=.231*sink;sew+=.69*stitch;slick+=.06*edge
  target=.634+.033*pigment
  tone=(.864,.88,.918)
 c*=np.array(tone,dtype='f')
 c=c*(1.+power-shade+.043*grain)[...,None]
 c+= np.array([.035,.026,.019],'f')*ash[...,None]+np.array([.022,.016,.011],'f')*power[...,None]
 mix=sat(.61*sew)[...,None]
 c=c*(1.-mix)+np.asarray([.428,.321,.221],'f')*mix
 B[area][:,:,:3]=np.round(np.clip(c,0.,1.)*255.)/255.
 # Tangent normal composition as slopes. Existing fine grains recede under
 # the physically wider fold profile; shader strength remains unchanged.
 src=N[area][:,:,:3].copy()*2.-1.
 dv,du=np.gradient(h)
 gain=5.15 if k==1 else (4.82 if k==0 else 3.7)
 q=np.stack((.66*src[:,:,0]-du*gain,.66*src[:,:,1]-dv*gain,np.maximum(.42,src[:,:,2])),axis=-1)
 q/=np.linalg.norm(q,axis=-1,keepdims=True)
 N[area][:,:,:3]=np.round((.5+q*.5)*132.)/132.
 R[area][:,:,0]=np.clip(R[area][:,:,0]*(1.-.33*shade),.55,1.)
 r0=R[area][:,:,1].copy()
 antique=np.clip(np.round((target-slick+.021*scar)*119.)/119.,.52,.938)
 # Limited side-light from rubbed fold shoulders only; no tint/normal changes.
 sidelight=.12+.064*(G(u,.292,.15)+G(u,.706,.154))+.106*S(slick,.037,.102)
 regain=sidelight if k in (0,1,9) else 0.
 R[area][:,:,1]=np.clip(np.round((antique+(r0-antique)*regain)*119.)/119.,.52,.938)
 # Existing metallic, shared border texels, and all unused domains are unchanged.
imgMap={}
for k,o,p in zip(keys,old,(B,N,R)):
 newImg=bpy.data.images.new(new+k,W,W,alpha=False,float_buffer=False)
 newImg.colorspace_settings.name=o.colorspace_settings.name
 newImg.pixels.foreach_set(p.ravel());newImg.update();newImg.pack()
 imgMap[o.name]=newImg
 print('R17 same atlas views',o.name,o.packed_file.size,newImg.name,newImg.packed_file.size)
for mat in mats:
 for node in mat.node_tree.nodes:
  if node.type=='TEX_IMAGE' and node.image and node.image.name in imgMap:
   node.image=imgMap[node.image.name]
   if node.image.name.endswith('Albedo'):mat.node_tree.nodes.active=node
 mat.name=new+mat.name.removeprefix(stem)
for t in old:
 assert not t.users
 bpy.data.images.remove(t)
bpy.context.view_layer.update()
print('R17 weathered calf, diagonal ankle gathers, toe cap and welt, belt-used islands unchanged',sorted(beltTiles))
