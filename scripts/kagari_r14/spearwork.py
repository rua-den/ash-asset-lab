"""Kagari R14 cloak textile and Spearwork. Replay through live Blender MCP only.
Exact R12e / unchanged cape of R13. Single existing cape material, same 3 images
and 9 morphs; no coordinates, indices, UVs, joints, animation or skin changes.
Design study from owner's Goal V1.2 standing rear and running rear 3/4.
"""
from math import tau
import bisect
import bpy,numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
C=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.name.startswith('K_Cape_R2_Seamed'))
M=C.data.materials[0]
K=tuple(k.name for k in C.data.shape_keys.key_blocks)[1:]
assert K==('AirLoad','LongLagPos','LongLagNeg','CurlPos','CurlNeg','BrakeLift','V12_UpperGuard','V12_ReachingGuard','V12_FastCurtain')
assert len(C.data.vertices)==1548 and len(C.data.polygons)==2940
assert len(C.data.materials)==1 and M.name=='KGR_R10_WovenThorn' and M.users==1
W,H=832,1088
U0,U1,V0,V1=.012,.555,.011,.988
X1=int((U1+.021)*W)
J,I=np.mgrid[0:H,0:X1].astype('f')
u=(I+.5)/W;v=(J+.5)/H
a=(u-U0)/(U1-U0);b=(v-V0)/(V1-V0)
def sat(t):return np.clip(t,0.,1.)
def G(q,c,r):return np.exp(-((q-c)/r)**2)
def S(x,l,h):
 t=sat((x-l)/(h-l));return t*t*(3.-2.*t)
def wave(z):return np.sin(tau*z)
def cw(z):return np.cos(tau*z)
def frac(z):return z-np.floor(z)
# Project the actual cape base surface into the same UV chart only for
# a small occlusion bias. Flute centers are measured, not printed pinstripes;
# the true silhouette, folds and nine actions remain responsible for motion.
U,V=108,145
mesh=C.data
loops=mesh.uv_layers.active.data
Q=np.asarray([[*(loops[k.index].uv[:]),mesh.vertices[k.vertex_index].co.y]for k in mesh.loops],dtype='f')
Q[:,:2]=(Q[:,:2]-[U0,V0])*[(U-1)/(U1-U0),(V-1)/(V1-V0)]
Rz=np.full((V,U),np.nan,dtype='f')
for f in mesh.polygons:
 t=Q[np.asarray(f.loop_indices)]
 p0,p1,p2=t
 begin=np.maximum(0,np.floor(t[:,:2].min(axis=0)).astype(int))
 end=np.minimum([U-1,V-1],np.ceil(t[:,:2].max(axis=0)).astype(int))
 if np.any(end<begin):continue
 Uu,Vv=np.meshgrid(np.arange(begin[0],end[0]+1),np.arange(begin[1],end[1]+1))
 d0=p1-p0;d1=p2-p0
 determinant=d0[0]*d1[1]-d0[1]*d1[0]
 if abs(determinant)<1e-10:continue
 dx=Uu-p0[0];dy=Vv-p0[1]
 x=(dx*d1[1]-dy*d1[0])/determinant
 y=(dy*d0[0]-dx*d0[1])/determinant
 ok=(x>=-1e-5)&(y>=-1e-5)&(x+y<=1.00001)
 Rz[Vv[ok],Uu[ok]]=p0[2]+d0[2]*x[ok]+d1[2]*y[ok]
for row in Rz:
 good=np.where(np.isfinite(row))[0]
 if len(good):row[:]=np.interp(np.arange(U),good,row[good])
for row in Rz.T:
 good=np.where(np.isfinite(row))[0]
 if len(good):row[:]=np.interp(np.arange(V),good,row[good])
assert np.isfinite(Rz).all()
def blur(A,axis,width):
 xx=np.arange(-width,width+1,dtype='f')
 g=np.exp(-((xx/(width*.47))**2));g/=g.sum()
 pads=[(0,0)]*A.ndim;pads[axis]=(width,width)
 z=np.pad(A,pads,mode='edge')
 return np.apply_along_axis(lambda s: np.convolve(s,g,mode='valid'),axis,z)
r=blur(blur(Rz,0,7),1,4)
s=blur(r,1,16)-r
s=blur(s,0,6)
def up(vv):
 uf=np.clip(a*(U-1),0,U-1.0001);vf=np.clip(b*(V-1),0,V-1.0001)
 i0=uf.astype(int);j0=vf.astype(int);i1=i0+1;j1=j0+1
 du=uf-i0;dv=vf-j0
 return (vv[j0,i0]*(1.-du)+vv[j0,i1]*du)*(1.-dv)+(vv[j1,i0]*(1.-du)+vv[j1,i1]*du)*dv
shade=S(up(s),.0021,.041)*S(b,.13,.44)
ridge=S(-up(s),.005,.036)*S(b,.13,.46)
# Each of two weaving systems is phase-correct in the inherited UVs.
# Slightly broken herringbone passes across, with separately colored strands.
rnd=np.random.default_rng(146209)
fuzz=rnd.standard_normal(x:=u.shape).astype('f')
x=(a-.5)*(.21+.452*np.maximum(.02,b)**.74)
y=b*1.155
xx=x+.00145*wave(36*x+15.1*y)+.00097*wave(11.7*x-y*64.3)
yy=y+.0008*wave(23.2*y-19.2*x)+.0011*wave(10.8*x-12.1*y)
zig=(np.abs(frac(66.7*xx+.062*wave(yy*33))*2.-1.)-.5)
r1=cw(140.8*yy+2.13*zig+.132*wave(x*89-y*29.1))
r2=cw(131.1*yy-1.6*zig+.164*wave(x*94+y*28.2))
bias=.54+.185*wave(27.2*y+69.3*x+.6*wave(8.8*y))
warp=wave(153.4*xx+64.3*yy+.26*wave(x*108.6+y*99.1))
weft=wave(132.5*xx-78.1*yy+.27*wave(36.2*y+49*x))
weave=.75*(bias*r1+(1.-bias)*r2)+.26*warp*weft
slub=S(wave(19.1*x+18.8*y+.9*wave(3.8*y))+.70*wave(29.8*y-12.4*x),.27,1.26)
mottle=.047*wave(3.13*x+4.58*y+.31*wave(9.8*y))+.023*wave(10.14*x-5.63*y)+.017*wave(30.2*x+31.2*y)
shoulder=.115*G(b,.043,.063)+.044*G(b,.122,.16)
base=np.zeros((*u.shape,3),'f');base[:]=[95.,27.,35.]
base*= (1.+mottle+.177*weave+.026*fuzz-.232*shade+.072*ridge-shoulder)[...,None]
base+=slub[...,None]*[7.0,4.9,2.8]
base+=sat(weave*.48)[...,None]*[4.9,2.3,1.20]
rough=.853-.060*weave+.020*wave(x*6.8+y*17.6)+.018*fuzz+.032*shade
metal=np.zeros_like(rough)
z=.058*weave+.012*warp+.006*fuzz
# Existing dimensions and stitch placement of hem border.
lateral=np.minimum(u-U0,U1-u)
bottom=V1-v
d=np.minimum(lateral*1.24,bottom*.83)
braid=.52*G(d,.0017,.0023)+.38*G(d,.0050,.0029)
rolled=G(d,.0028,.0026)
smoke=G(d,.0070,.0020)
dusk=G(d,.0141,.0024)
base*=(1.-.29*smoke-.12*dusk+.23*braid)[...,None]
base+=braid[...,None]*[13.,7.4,3.6]
rough-=braid*.071
z+=.21*rolled-.091*smoke
which=lateral*1.24<=bottom*.83
trail=np.where(which,146.4*b,85.1*a)
e0=np.where(which,.0116,.0096)
e0+=.00038*wave(trail*.263)+.00026*wave(trail*.871)
q=frac(trail+.10*wave(trail*.45))
stitch=G(d,e0,.00103)*S(q,.12,.215)*(1-S(q,.66,.76))
inside=G(d,e0+.00336,.00073)*S(q,.18,.31)*(1-S(q,.69,.80))
bound=1.-S(b,1.000,1.006)
stitch*=bound;inside*=bound
shadeStitch=G(d,e0-.0019,.00104)*S(q,.085,.23)*(1-S(q,.744,.89))
base*=(1.-.16*shadeStitch)[...,None]
gTone=np.array([164.,108.,72.],'f')*(1.+.077*wave(270*yy+169*xx)+.051*fuzz)[...,None]
mix=sat(.91*stitch+.285*inside)
base=base*(1.-mix[...,None])+gTone*mix[...,None]
z+=.19*stitch+.083*inside-.052*shadeStitch
rough-=.118*stitch
# Hand-laid art: high lance, soft F-shaped top curls; thin open lower tendrils;
# hollow plectrum tips instead of block or unbroken cross terminals.
X=(a-.4995)*.469
Y=(b-.2775)*1.304
sel=(abs(X)<.104)&(abs(Y)<.200)
xs=X[sel];ys=Y[sel]
# Small left/right layout differences intentionally mimic worn needlework.
sg=np.where(xs>0.,1.,-1.)
px=np.abs(xs-.0008*np.sin(18.*ys+.32))
py=ys+.0018*sg*S(px,.006,.034)*np.sin(11.6*ys+.2)
px*=1.+.011*sg+.018*np.sin(13.*py)
sdf=np.ones_like(px)
def stroke(nodes):
 for (x0,y0,r0),(x1,y1,r1) in zip(nodes,nodes[1:]):
  vx=x1-x0;vy=y1-y0
  t=sat(((px-x0)*vx+(py-y0)*vy)/(vx*vx+vy*vy))
  h=np.hypot(px-x0-t*vx,py-y0-t*vy)-(r0+(r1-r0)*t)
  np.minimum(sdf,h,out=sdf)
def cut(x0,y0,wx,wy):
 h=(np.hypot((px-x0)/wx,(py-y0)/wy)-1)*min(wx,wy)
 np.maximum(sdf,-h,out=sdf)
stroke([(0,-.173,.00014),(0,-.149,.0019),(0,-.130,.00330),(.0006,-.116,.0056),(0,-.106,.00435),(.0003,-.093,.00515),(0,-.083,.0060),(0,-.071,.00373),(0,-.049,.0046),(0,-.023,.00504),(0,-.002,.00728),(.0006,.017,.0053),(.001,.042,.00383),(.0004,.065,.0032),(0,.099,.00316),(0,.129,.00383),(0,.144,.00265),(0,.161,.0018),(0,.186,.00016)])
stroke([(.0008,-.113,.00115),(.006,-.108,.00125),(.0082,-.110,.00016)])
stroke([(.001,-.084,.0018),(.0048,-.084,.00211),(.0077,-.077,.0012),(.0104,-.073,.00014)])
stroke([(.0026,-.067,.0018),(.010,-.059,.00158),(.017,-.056,.0026),(.023,-.054,.00225),(.028,-.048,.00180),(.0295,-.039,.00165),(.033,-.032,.00143),(.0385,-.031,.00018)])
stroke([(.018,-.055,.0011),(.024,-.055,.0015),(.026,-.048,.00106),(.026,-.043,.00022)])
stroke([(.026,-.041,.00149),(.022,-.036,.00126),(.021,-.031,.0002)])
# Side forks carve a narrow open-ended central arm.
stroke([(.003,-.004,.00472),(.015,-.0010,.00406),(.029,-.0019,.00360),(.040,-.0028,.00325),(.052,-.0036,.00277),(.064,-.0027,.00245),(.068,-.0028,.00426),(.077,-.0025,.00281),(.084,-.0037,.00021)])
stroke([(.063,-.003,.0015),(.058,-.011,.00159),(.055,-.020,.00199),(.051,-.026,.00192),(.047,-.030,.00146),(.043,-.028,.00032)])
stroke([(.056,-.020,.00116),(.050,-.022,.00162),(.047,-.018,.00065),(.045,-.014,.00013)])
stroke([(.073,-.001,.0020),(.069,.0045,.0021),(.066,.009,.0021),(.064,.015,.00131),(.061,.021,.00028)])
stroke([(.061,.004,.0011),(.056,.008,.00147),(.051,.008,.00098),(.048,.012,.00013)])
stroke([(.039,.0015,.0009),(.036,.0058,.00112),(.034,.0104,.0011),(.032,.0138,.00014)])
# Opposed long thorns, naturally weathered at their terminal needle tips.
stroke([(.051,.009,.0011),(.047,.013,.00120),(.043,.022,.00108),(.042,.030,.00179),(.040,.039,.00194),(.036,.052,.00146),(.032,.067,.00125),(.027,.087,.00171),(.023,.100,.00159),(.019,.116,.00126),(.016,.134,.00115),(.014,.148,.00033)])
stroke([(.041,.029,.0010),(.044,.034,.00167),(.046,.040,.00132),(.045,.043,.00018)])
stroke([(.038,.041,.0015),(.039,.046,.00180),(.045,.050,.00161),(.044,.057,.00016)])
stroke([(.037,.046,.00105),(.034,.044,.00092),(.033,.039,.00015)])
stroke([(.028,.086,.00131),(.028,.093,.00171),(.032,.098,.00151),(.030,.102,.00020)])
stroke([(.025,.095,.00115),(.021,.101,.00122),(.018,.107,.00011)])
stroke([(.021,.108,.0015),(.021,.115,.00105),(.024,.119,.00015)])
stroke([(.003,.146,.00103),(.0067,.146,.00116),(.0082,.150,.00013)])
cut(.0687,-.0067,.00137,.00162)
cut(.0662,.0010,.00154,.00119)
cut(.0739,-.0027,.00140,.00113)
cut(.0532,-.0200,.00112,.00138)
cut(.0380,.0471,.00163,.00221)
cut(.0274,.0928,.00129,.00173)
cut(.0117,-.0105,.00163,.00140)
cut(.0001,-.137,.00092,.0094)
# Gold is a low-sheen dull thread, broken and dark in the actual fold valleys.
alpha=sat((.00100-sdf)/.00189)
nib=G(sdf,-.0005,.00065)
needle=.30*G(py,-.004,.178)*G(px,.00074,.00094)+.15*G(py,.019,.124)*G(px,.0031,.00075)
wear=S(wave(18.7*px+23.9*py)+.63*wave(48.6*py-3.9*px),.47,1.4)
cross=.09*wave(318*py+148*px+.28*wave(119*px))+.065*wave(214*py-180*px)+.036*fuzz[sel]
emb=np.array([163.,116.,75.],'f')*(.934+cross-.18*wear-.196*shade[sel]-needle+.101*nib)[:,None]
holeNoise=S(wave(102*py+111*px)*wave(146*py-138*px),.74,.975)
alpha*=.954-.142*wear-.15*holeNoise
drop=G(sdf,.00112,.00127)*(.15+.12*wave(156*py+120*px))
base[sel]=base[sel]*((1.-alpha)*(1.-drop))[:,None]+emb*alpha[:,None]
rough[sel]-=alpha*(.131+.055*nib)
metal[sel]=alpha*.054
z[sel]+=alpha*(.283+.035*wave(233*py-168*px))+.083*nib-.059*drop
def rgba(t):
 q=np.ones((H,W,4),'f');q[:,:,:3]=t
 return q
B=rgba([.359,.10,.134]);B[:,:X1,:3]=np.clip(np.round(base)/255.,0.,1.)
O=rgba([1.,.853,0.])
O[:,:X1,1]=np.clip(np.round(rough*79.)/79.,.47,.95)
O[:,:X1,2]=np.clip(np.round(metal*71.)/71.,0.,.08)
N=rgba([.5,.5,1.])
dy,dx=np.gradient(z)
T=np.stack((-.99*dx,-.99*dy,np.ones_like(dx)),axis=-1)
T*=.5/np.linalg.norm(T,axis=-1,keepdims=True)
N[:,:X1,:3]=np.round((T+.5)*115.)/115.
old_to_new={
 'KGR_R10_Cape_OxBloodWeave':('KGR_R14_MerlotWeftB',B),
 'KGR_R10_Cape_RoughnessAndThread':('KGR_R14_SpearThreadORMB',O),
 'KGR_R10_Cape_YarnTopography':('KGR_R14_LoomReliefB',N),
}
sizes={}
for nd in M.node_tree.nodes:
 if nd.type=='TEX_IMAGE':
  old=nd.image
  name,arr=old_to_new[old.name]
  assert old.users==1
  sizes[old.name]=[old.packed_file.size]
  img=bpy.data.images.new(name,W,H,alpha=False,float_buffer=False)
  img.colorspace_settings.name=old.colorspace_settings.name
  img.pixels.foreach_set(arr.ravel());img.update();img.pack()
  nd.image=img
  sizes[old.name].append(img.packed_file.size)
  if name.endswith('WeftB'):M.node_tree.nodes.active=nd
  if old.users==0:bpy.data.images.remove(old)
 if nd.type=='NORMAL_MAP':nd.inputs['Strength'].default_value=.52
 if nd.type=='BSDF_PRINCIPLED':nd.inputs['Specular IOR Level'].default_value=.179
M.name='KGR_R14_MerlotSpearworkB'
bpy.context.view_layer.update()
print('R14 merlot silk, measured fold occlusion, spearwork:',C.name,C.data.name, W,H,sizes,'net',sum(n-o for o,n in sizes.values()))
