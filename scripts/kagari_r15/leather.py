"""R15 tailored laced leather, layered belt and pouch craftsmanship.
Execute through live Blender MCP GUI only, on exact g13f (911441bc...).
Existing 40 texture/image indexes and lower garment primitive/material slots only.
No vertices, indices, weights, UV, clips or shape keys are edited here.
"""
from math import tau
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
expected={'K_Boots':(3750,3111),'K_BootWelts':(1618,1424),'K_Belt':(1172,1075),'K_Pouch':(382,297),'K_Hardware':(316,236),'K_LeatherRig':(814,784),'K_TrouserDetail':(1654,1344)}
O=bpy.data.objects
assert len(O['Armature'].data.bones)==65 and len(O['Armature'].animation_data.nla_tracks)==53
for n,(nv,nt) in expected.items():
 m=O[n].data
 assert len(m.vertices)==nv and len(m.polygons)==nt and not m.shape_keys
W=640;D=160
yy,xx=np.mgrid[0:D,0:D].astype('f')
u=(xx+.5-6.)/148.;v=(yy+.5-6.)/148.
def S(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)
def G(q,c,r):return np.exp(-((q-c)/r)**2)
def sat(x):return np.clip(x,0.,1.)
def cw(x):return np.cos(tau*x)
def sw(x):return np.sin(tau*x)
def dash(z,n,o=0.):
 return S(cw(n*z+o),.04,.46)*S(cw(n*z+o),.0,.37)
def elliptical(x,y,w,t):
 return np.hypot(x/w,y/t)
def path(j,x0,y0,x1,y1,w):
 vx=x1-x0;vy=y1-y0
 q=sat(((u-x0)*vx+(v-y0)*vy)/(vx*vx+vy*vy))
 d=np.hypot(u-x0-q*vx,v-y0-q*vy)
 np.maximum(j,np.exp(-(d/w)**2),out=j)
# Small-scale pressure marks and fine pebbled grain stay independent of seams.
seed=np.random.default_rng(1513693)
micro=seed.standard_normal((D,D)).astype('f')
grain=(.52*sw(18.3*u+13.29*v+.76*sw(u*6.5-v*8.4))*cw(9.7*u-14.9*v)+.26*cw(36.8*u+20.4*v)+.11*micro)
dust=.68*sw(2.3*u+4.1*v+.58*sw(6.*v))+.37*cw(5.71*u-7.7*v)
sets=[('KGR_R12_Cordovan_', 'KGR_R15_AnkleLeather_',{'K_Boots','K_BootWelts','K_Belt'},{0,1,2,3,5,7,8,9,11}),
      ('KGR_R9_Lower_', 'KGR_R15_SatchelAndRig_',{'K_Hardware','K_LeatherRig','K_Pouch','K_TrouserDetail'},{3,4,5,6,8,10,11})]
def unpack(im):
 a=np.empty(W*W*4,'f');im.pixels.foreach_get(a)
 return a.reshape(W,W,4)
def mod(shape):
 return np.zeros(shape,dtype='f')
def renderAtlas(atlas,newmat,objects,expectedTiles):
 mats={m for n in objects for m in O[n].data.materials}
 users={o.name for o in bpy.context.scene.objects if o.type=='MESH' and any(m in mats for m in o.data.materials)}
 assert users==objects,(atlas,users)
 found=set()
 for name in objects:
  t=O[name].data.uv_layers.active.data
  found.update(int(4*p.uv.x)+4*int(4*p.uv.y) for p in t)
 assert found==expectedTiles,(atlas,found)
 keys=('Albedo','Normal','ORM')
 images=[bpy.data.images[atlas+k]for k in keys]
 assert all(tuple(im.size)==(W,W) for im in images)
 B,N,R=[unpack(im)for im in images]
 targets=({0,1,2,3,5,7,8,9,11} if 'Cordovan' in atlas else {3,4,5,6,10,11})
 for k in targets:
  x=(k%4)*D;y=(k//4)*D
  a=np.s_[y:y+D,x:x+D]
  c=B[a][:,:,:3].copy()
  h=mod(u.shape);shadow=mod(u.shape);wear=mod(u.shape);rough=mod(u.shape)
  st=mod(u.shape);lace=mod(u.shape);beaten=mod(u.shape);eye=mod(u.shape)
  if k==0:
   # Lower side of the two-piece calf guard darkens under the rolled sleeve.
   rim=.808+.014*sw(1.71*u+.13)+.007*sw(3.61*u-.37)
   join=G(v,rim,.010)
   stitch=G(v,rim+.012,.0043)*dash(u,36)
   h+=join*.086+stitch*.044
   st+=.58*stitch
   shadow+=.149*G(v,rim-.009,.007)
   rough+=.056*S(v,.78,.90)
   c*= np.asarray([.93,.939,.956],dtype='f')
   # Additional side stitching and an old crease line before the buckle.
   along=S(v,.42,.57)*S(v,.958,.823)
   for a0,b0 in ((.424,.4),(.575,.54)):
    fence=a0+.012*sw(v*1.59+b0)+.017*(v-.64)
    leather=G(u,fence,.0057)*along
    stitch=G(u,fence+.0097,.0034)*dash(v,38.,a0)*along
    wear+=.102*leather;shadow+=.143*G(u,fence-.0074,.0044)*along
    st+=.59*stitch; h+=.077*leather+.057*stitch
   for j in range(3):
    z=.432+.042*j+.015*sw(1.52*u+.24*j)+.013*sw(3.1*u-.31*j)
    a0=G(u,.35+.09*j,.22+.02*j)
    peak=G(v,z,.011+.002*j)*a0
    trough=G(v,z-.012,.0073)*a0
    h+=.127*peak-.069*trough
    wear+=.162*peak;shadow+=.164*trough
  if k==1:
   c*= np.asarray([.948,.942,.957],dtype='f')
   # Dark, inset tongue: three slim crossings lie near the instep, not shiny
   # white or metal, underneath the existing ankle strap.
   zone=S(v,.308,.421)*S(v,.701,.610)
   aL=.414+.020*sw(1.09*v+.16);aR=.586-.017*sw(.94*v+.18)
   panel=S(u,aL-.014,aL+.012)*S(u,aR+.016,aR-.013)*zone
   gutter=(G(u,aL,.0061)+G(u,aR,.0061))*zone
   lip=(G(u,aL-.0108,.0060)+G(u,aR+.0104,.0060))*zone
   st+=.41*(G(u,aL-.020,.0047)+G(u,aR+.020,.0046))*zone*dash(v,32)
   h+=.075*lip-.074*gutter
   shadow+=.098*panel+.22*gutter;wear+=.182*lip
   for j in range(3):
    yl=.445+.057*j+.006*sw(j*.399)
    xr=.550+.004*sw(j*.43)
    xl=.451+.007*sw(.32*j)
    hole=elliptical(u-xl,v-yl,.0122,.0108)
    hole2=elliptical(u-xr,v-yl-.006,.0122,.0108)
    eye+=.47*(G(hole,.83,.25)+G(hole2,.83,.25))
    shadow+=.25*(G(hole,0.,.65)+G(hole2,0.,.65))
    if j<2:
     path(lace,xl,yl,xr-.003,yl+.058,.0077)
     path(lace,xr,yl+.006,xl+.006,yl+.051,.0069)
   h+=.131*lace+.076*eye
   rough+=.037*panel-.089*lace
   for j in range(3):
    q=.452+.055*j+.142*(u-.58)**2+.021*sw(u*1.11+.194*j)
    e=(G(u,.345,.125)+.83*G(u,.653,.124))*(1.-.82*panel)
    carc=G(v,q,.0097)*e;slit=G(v,q+.009,.0063)*e
    h+=.128*carc-.082*slit
    wear+=.212*carc;shadow+=.194*slit
   # Smoother toe cap, rubbed burnish retained in the front from Goal V1.
   toe=G(u,.526,.26)*G(v,.134,.093)
   wear+=.154*toe*(.55+.36*dust);rough-=.067*toe
  if k==2:
   # Sole block row edges read better from rear swing.
   edges=G(u,.13,.032)+G(u,.866,.031)
   trail=G(v,.22,.031)+G(v,.76,.025)+G(v,.89,.020)
   grouping=S(cw(v*8.3+u*.11),-.13,.42)*S(cw(u*4.5),-.25,.46)
   h+=.11*trail*grouping+.08*edges
   wear+=.18*trail*grouping+.20*edges
   shadow+=.12*G(v,.611,.072)
  if k in (3,7,8,9):
   # Broad edge piping and lanced stitch holes make double harness distinct.
   p=v+.0051*sw(u*7.1)+.012*sw(u*2.18+.2)
   w0=.149 if k in (3,7) else .236
   w1=.844 if k in (3,7) else .779
   for r,j in ((w0,0),(w1,1)):
    cut=G(p,r,.019)
    roll=G(p,r+(.040 if j==0 else -.037),.014)
    seq=G(p,r+(.019 if j==0 else -.022),.009)*dash(u,34,0.24*j)
    shadow+=.246*cut
    wear+=.203*roll
    st+=.65*seq
    h+=.091*roll-.073*cut+.053*seq
   if k==3:
    rows=G(u,.258,.062)+G(u,.681,.066)
    rest=G(v,.52,.112)*rows
    bore=S(cw(u*37.3+.118),.873,.945)
    h-=.054*rest*bore
    shadow+=.268*rest*bore
    st+=.174*rest*S(cw(u*37.3+.215),.843,.974)
  if k==4:
   # The existing flatter pouch keeps the exact pose stability. A rolled flap
   # and separated pouch gusset give the front-owned face more leather depth.
   a0=.606-.111*(1-(2*u-1.)**2)+.021*sw(u*1.14+.12)
   f=G(v,a0,.014);slot=G(v,a0-.024,.014);rate=G(v,a0-.008,.083)
   seam=np.minimum(np.abs(u-.084),np.abs(u-.921))
   g=G(seam,0.,.015)
   lip=G(seam,.023,.014)
   scruff=G(v,.169,.143)*G(u,.54,.223)
   h+=.152*f-.104*slot+.084*lip
   wear+=.274*f+.190*lip+.144*scruff
   shadow+=.281*slot+.175*g+.101*rate
   rough+=.064*g-.073*f
   st+=.83*G(v,a0+.023,.0076)*dash(u,18,.22)
   st+=.77*G(seam,.026,.0087)*dash(v,25,.08)
   st+=.54*G(v,.117,.0102)*dash(u,22)
  if k in (5,11):
   # Soft aged highlight roll on cast brass; hairlines stay darker and matte.
   case=S(.52*dust+.40*grain,-.38,.81)
   rub=G(v,.34+.18*sw(u*2.4),.183)
   beaten+=.44*rub*(1-.40*case)
   shadow+=.131*case
   h+=.035*rub-.027*case
   rough+=.084*case-.055*rub
  if k in (6,10):
   # Matte trouser folds stay dark, no leather gloss on the separate trousers.
   c*=np.array([.886,.897,.861],'f')
   wear+=.065*grain
   rough+=.069
   shadow+=.083*G(v,.52,.228)*G(u,.495,.40)*S(dust,.012,.61)
  alphaSt=sat(.46*st)
  alphaLa=sat(.83*lace)
  alphaEye=sat(.55*eye)
  alphaMetal=sat(.49*beaten)
  c=c*(1.+wear-shadow)[...,None]+.028*wear[...,None]
  c=c*(1-alphaSt[...,None])+alphaSt[...,None]*np.asarray([.443,.302,.187],'f')
  c=c*(1-alphaLa[...,None])+alphaLa[...,None]*np.asarray([.248,.155,.111],'f')
  c=c*(1-alphaEye[...,None])+alphaEye[...,None]*np.asarray([.538,.349,.21],'f')
  c=c*(1-alphaMetal[...,None])+alphaMetal[...,None]*np.asarray([.599,.454,.296],'f')
  B[a][:,:,:3]=np.round(np.clip(c,0.,1.)*255.)/255.
  L=N[a][:,:,:3].copy()*2.-1
  h1,h2=np.gradient(h)
  g1=3.1 if k not in (1,4) else 4.15
  L[:,:,0]-=g1*h2;L[:,:,1]-=g1*h1;L[:,:,2]=np.maximum(.405,L[:,:,2])
  L/=np.linalg.norm(L,axis=-1,keepdims=True)
  N[a][:,:,:3]=np.round((.5+L*.5)*131.)/131.
  R[a][:,:,0]=np.clip(R[a][:,:,0]*(1.-.22*shadow),.62,1.)
  R[a][:,:,1]=np.clip(np.round((R[a][:,:,1]+rough)*106.)/106.,.26,.963)
  R[a][:,:,2]=np.maximum(R[a][:,:,2],eye*.11)
 replacements={}
 for t,old,pixels in zip(keys,images,(B,N,R)):
  oldsize=old.packed_file.size
  im=bpy.data.images.new(newmat+t,W,W,alpha=False,float_buffer=False)
  im.colorspace_settings.name=old.colorspace_settings.name
  im.pixels.foreach_set(pixels.ravel());im.update();im.pack()
  replacements[old.name]=im
  print('R15 atlas',old.name,im.name,oldsize,im.packed_file.size)
 for m in mats:
  assert m.name.startswith(atlas)
  for q in m.node_tree.nodes:
   if q.type=='TEX_IMAGE':
    old=q.image
    q.image=replacements[old.name]
    if q.image.name.endswith('Albedo'):m.node_tree.nodes.active=q
  m.name=newmat+m.name.removeprefix(atlas)
 for im in images:
  assert im.users==0,im.name
  bpy.data.images.remove(im)
for spec in sets:renderAtlas(*spec)
bpy.context.view_layer.update()
print('R15 handcrafted lower leather: all original garment slots, UV, geometry, joint binding and motion retained')
