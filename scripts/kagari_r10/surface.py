"""R10 cloak fabric and thorn crest for exact R9g, live Blender MCP only.

K_Cape_R2_Seamed material slot 0 is replaced. No geometry or UV or shape-key
touches. Three packed textures with original UV correspondence.
"""
from math import pi,tau
import bpy,numpy as np
assert not bpy.app.background and bpy.types.blendermcp_server.running
C=bpy.data.objects['K_Cape_R2_Seamed']
assert len(C.data.vertices)==1548 and len(C.data.polygons)==2940 and len(C.data.shape_keys.key_blocks)==10
assert len(C.data.materials)==1 and C.data.materials[0].name=='KGR_R7_WineTrain'
W,H=896,1152
U0,U1,V0,V1=.012,.555,.011,.988
# Blank margin for the unused part of the inherited atlas.
X0=0
X1=int((U1+.022)*W)
J,I=np.mgrid[0:H,X0:X1].astype(np.float32)
u=(I+.5)/W;v=(J+.5)/H
a=(u-U0)/(U1-U0);b=(v-V0)/(V1-V0)
x=(a-.5)*(.21+.452*np.maximum(.02,b)**.74)
y=b*1.155
rng=np.random.default_rng(22549)
rnd=rng.standard_normal(x.shape).astype(np.float32)
def C01(t):return np.clip(t,0,1)
def G(q,c,r):return np.exp(-((q-c)/r)**2)
def S(q,a,b):
 t=C01((q-a)/(b-a));return t*t*(3-2*t)
def wave(z):return np.sin(tau*z)
def cosw(z):return np.cos(tau*z)
def frac(z):return z-np.floor(z)
def put(p,r=.88):
 return C01(r*p)
# A yarn alternates on two biases; the direction turns on the compact chevron seams.
bow=.019*wave(6.6*x+5.1*y)+.008*wave(17*y-8*x)
xb=x+.00145*wave(36*x+15.1*y)+.00097*wave(11.7*x-y*91.3)
yb=y+.00096*wave(23.2*y-19.2*x)+.0015*wave(10.8*x-12.1*y)
strand=(abs(frac(70.4*xb+.06*wave(yb*39))*2-1)-.5)
herring1=cosw(170.8*yb+1.67*strand+.13*wave(x*159-y*33.1))
herring2=cosw(152.1*yb-1.37*strand+.13*wave(x*155+y*28.2))
bias=.47+.22*wave(31.2*y+79*x+.73*wave(12*y))
fib=wave(161.0*xb+78.0*yb+.26*wave(x*109.1+y*214.1))
tops=wave(143.0*xb-97.0*yb+.22*wave(129*y+49*x))
knots=.73*(bias*herring1+(1-bias)*herring2)+.20*fib*tops
threadbare=S(wave(23.1*x+17.8*y+1.2*wave(3.8*y))+.69*wave(31.1*y-12.4*x),.20,1.16)
heath=.037*wave(3.13*x+5.58*y+.26*wave(11.8*y))+.028*wave(12.14*x-5.63*y)+.018*wave(34.2*x+32.2*y)
t=1.+heath*.65+.154*knots+.041*rnd
# Oxblood yarn lightens warm across the tiny worn ridges, not multimetre strips.
base=np.zeros((*u.shape,3),np.float32)
base[:]=[105.,31.,43.]
base*=t[:,:,None]
base+=threadbare[:,:,None]*[7.8,5.9,3.8]
base+=put(knots,.8)[:,:,None]*[5.4,2.8,1.05]
rough=.798-.072*knots+.032*wave(x*7+y*19)+.031*rnd
rough=C01(rough)
mt=np.zeros_like(rough)
z=.051*knots+.017*fib+.007*rnd
# Real top weave remains light while the trim is warmer, dry and slightly polished.
sideD=np.minimum(u-U0,U1-u)
hemD=V1-v
d=np.minimum(sideD*1.24,hemD*.83)
roll=.54*G(d,.0016,.0022)+.32*G(d,.0050,.0031)
rolled=G(d,.0026,.0028)
seam_dark=G(d,.0069,.0017)
rim=roll*(.80+.19*wave(156*x+24*y))
dusk=G(d,.0134,.0023)
base*= (1-.30*seam_dark-.13*dusk+.23*rim)[:,:,None]
base+=rim[:,:,None]*[12.0,6.0,2.0]
rough-=rim*.108
z+=.25*rolled-.108*seam_dark
# Interrupted thread laid inside the doubled binding, narrower at shoulders.
switch=sideD*1.24<=hemD*.83
along=np.where(switch,147.7*b,85.1*a)
line0=np.where(switch,.0116,.0094)
line0+=.00045*wave(along*.26)+.00025*wave(along*.87)
uDash=frac(along+.11*wave(along*.49))
variation=.89+.09*wave(along*.221)
stitch=G(d,line0,.00114*variation)*S(uDash,.13,.21)*(1-S(uDash,.66,.76))
inner=G(d,line0+.0035,.00066)*S(uDash,.19,.31)*(1-S(uDash,.69,.80))
shade=G(d,line0-.00108,.00102)*S(uDash,.10,.25)*(1-S(uDash,.75,.91))
bound=1.-S(b,1.000,1.006)
stitch*=bound;inner*=bound
base*= (1.-.17*shade)[:,:,None]
gold=np.asarray([170,119,82],dtype=np.float32)
stC=gold[None,None,:]*(1.+.125*wave(2414*yb+3164*xb)+.06*rnd)[:,:,None]
mix=C01(.91*stitch+.21*inner)
base=base*(1.-mix[:,:,None])+stC*mix[:,:,None]
z+=.23*stitch+.073*inner-.062*shade
rough-=.163*stitch
# Centre crest: original Kagari lance-thorn heraldry, with carved open elbows
# and embroidered texture, not a flat metallic decal.
cx=(a-.501)*.504
cy=(b-.287)*1.282
pick=(abs(cx)<.116)&(abs(cy)<.169)
xx=abs(cx[pick]);yy=cy[pick]
sdf=np.ones_like(xx)
def stroke(nodes):
 for (x0,y0,r0),(x1,y1,r1) in zip(nodes,nodes[1:]):
  vx=x1-x0;vy=y1-y0
  k=C01(((xx-x0)*vx+(yy-y0)*vy)/(vx*vx+vy*vy))
  h=np.hypot(xx-x0-k*vx,yy-y0-k*vy)-(r0+(r1-r0)*k)
  np.minimum(sdf,h,out=sdf)
# Shaped vertical blade and small barbs, mirror-paired at the spine.
stroke([(0,-.131,.0003),(0,-.096,.0044),(0,-.075,.0048),(.0015,-.053,.0056),(.0015,-.027,.0062),(.0015,.009,.0074),(0,.044,.0061),(0,.086,.0031),(.0005,.105,.0029),(0,.136,.00012)])
stroke([(.001,-.104,.0012),(.007,-.087,.0023),(.014,-.084,.0004)])
stroke([(.003,-.072,.0021),(.010,-.067,.0023),(.016,-.073,.00155),(.017,-.065,.0006)])
stroke([(.002,-.058,.0018),(.011,-.051,.0036),(.021,-.048,.0033),(.024,-.038,.0017),(.029,-.030,.0012),(.032,-.033,.0004)])
stroke([(.022,-.045,.0016),(.029,-.050,.0007),(.029,-.056,.00025)])
# Broad cross arms pinch into open ornate spear tips.
stroke([(.004,-.004,.0058),(.015,-.0034,.0057),(.026,-.001,.0040),(.040,-.0005,.0040),(.055,.000,.0052),(.066,-.003,.0063),(.078,-.005,.0030),(.094,-.003,.00028)])
stroke([(.039,-.002,.0010),(.048,-.006,.0024),(.053,-.014,.0023),(.053,-.020,.0023),(.047,-.025,.0018),(.047,-.029,.0005)])
stroke([(.051,-.022,.0017),(.059,-.018,.0020),(.061,-.013,.0032),(.066,-.007,.0041),(.074,-.004,.0032)])
stroke([(.054,.004,.0021),(.057,.010,.0021),(.055,.018,.0017),(.051,.021,.0003)])
stroke([(.063,.000,.0013),(.069,.009,.0012),(.071,.018,.0011),(.067,.024,.00032)])
# Lower ogham / false barbs.
stroke([(.002,.015,.0047),(.012,.020,.0037),(.019,.022,.0020),(.029,.021,.0022),(.037,.030,.0017),(.030,.027,.00030)])
stroke([(.010,.038,.0016),(.019,.037,.0021),(.027,.043,.0016),(.029,.053,.0013),(.035,.061,.0016),(.044,.063,.00031)])
stroke([(.020,.044,.0013),(.016,.061,.0018),(.018,.071,.0022),(.023,.086,.0013),(.019,.101,.0003)])
stroke([(.005,.111,.0005),(.010,.085,.0014),(.012,.075,.0008)])
def hole(hx,hy,rx,ry):
 dist=(np.hypot((xx-hx)/rx,(yy-hy)/ry)-1.)*min(rx,ry)
 np.maximum(sdf,-dist,out=sdf)
hole(.011,-.009,.0023,.0026)
hole(.061,-.008,.0020,.0020)
hole(.066,.005,.0019,.0027)
hole(.017,.037,.0013,.0014)
# Thread structure (alternating horizontal braid and diagonal fill),
# dark needle holes, hand-faded edges, plus a small double edge relief.
msk=C01((.00125-sdf)/.0023)
giltgrain=.78+.14*wave(1221*yy+.21*wave(xx*235))+.11*wave(1819*xx-1184*yy)+.07*rng.standard_normal(xx.shape).astype(np.float32)
needle=.36*G(yy,-.009,.108)*G(xx,.00036,.00148)+.10*G(yy,.056,.060)*G(xx,.002,.001)
stain=.24*S(wave(27.5*xx+24.5*yy)+.5*wave(62.7*yy),.46,1.31)
aging=np.clip(.98+giltgrain*.14-needle-stain,.55,1.18)
bevel=G(sdf,-.00075,.00072)
shadowC=G(sdf,.00136,.00118)*(.29+.19*wave(228*yy+167*xx))
emb=np.asarray((163,110,65),np.float32)[None,:]*(aging+.103*bevel+.10*wave(1745*yy-403*xx))[:,None]
region=base[pick]*(1.-shadowC[:,None])
base[pick]=region*(1.-msk[:,None])+emb*msk[:,None]
rough[pick]-=msk*(.139+.070*bevel)
mt[pick]=msk*.078
z[pick]+=msk*(.33+.06*wave(457*yy-273*xx))+.10*bevel-.07*shadowC
# Inherited UVs project only the left part of this atlas. Large unused margin
# is filled with the same neutrality; no glTF side effects.
def rgba():
 q=np.ones((H,W,4),np.float32)
 return q
B=rgba();B[:,:,:3]=np.asarray([.40,.12,.16],np.float32)
B[:,:X1,:3]=np.clip(np.round(base)/255.,0.,1.)
R=rgba();R[:,:,:3]=(1.,.80,0.)
R[:,:X1,1]=np.clip(np.round(rough*104.)/104.,.49,.91)
R[:,:X1,2]=np.clip(np.round(mt*80.)/80.,0.,.12)
N=rgba();N[:,:,:3]=(.5,.5,1.)
gz,gx=np.gradient(z)
T=np.stack((-gx*1.11,-gz*1.11,np.ones_like(gz)),axis=-1)
T*=.5/np.linalg.norm(T,axis=-1,keepdims=True)
N[:,:X1,:3]=np.round((T+.5)*128.)/128.
def img(s,q,col):
 n=bpy.data.images.new('KGR_R10_Cape_'+s,W,H,alpha=False,float_buffer=False)
 n.colorspace_settings.name=col
 n.pixels.foreach_set(q.ravel());n.update();n.pack();return n
A=img('OxBloodWeave',B,'sRGB')
O=img('RoughnessAndThread',R,'Non-Color')
D=img('YarnTopography',N,'Non-Color')
M=bpy.data.materials.new('KGR_R10_WovenThorn')
M.use_nodes=True;M.use_backface_culling=False
n=M.node_tree.nodes
lk=M.node_tree.links
p=next(node for node in n if node.type=='BSDF_PRINCIPLED')
p.inputs['Specular IOR Level'].default_value=.255
def tex(i,y):
 t=n.new('ShaderNodeTexImage');t.image=i;t.extension='EXTEND';t.location=(-680,y)
 return t
ti=tex(A,350);orm=tex(O,55);normal=tex(D,-235)
r=n.new('ShaderNodeSeparateColor');r.location=(-430,55)
k=n.new('ShaderNodeNormalMap');k.inputs['Strength'].default_value=.58;k.location=(-415,-235)
lk.new(ti.outputs['Color'],p.inputs['Base Color'])
lk.new(orm.outputs['Color'],r.inputs['Color'])
lk.new(r.outputs['Green'],p.inputs['Roughness'])
lk.new(r.outputs['Blue'],p.inputs['Metallic'])
lk.new(normal.outputs['Color'],k.inputs['Color'])
lk.new(k.outputs['Normal'],p.inputs['Normal'])
n.active=ti
C.data.materials[0]=M
bpy.context.view_layer.update()
print('R10 cloak atlas:',C.name,len(C.data.vertices),len(C.data.polygons),M.name,
 [x.size[:]for x in (A,O,D)],'UV and geometry identical')
