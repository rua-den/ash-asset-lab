"""R25 whole-face de-lit pigment lookdev. Blender MCP live only; exact R21 geometry/normal retained."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background
sc=bpy.context.scene;assert sc.name=='R21N1_exact'
O=sc.objects['Superhero_Female'];M=O.data
A=sc.objects['Armature']
assert len(M.polygons)==10894 and len(M.vertices)==6141 and len(M.materials)==1 and M.materials[0].name=='KGR_R18_HandsAndFace'
assert len(A.data.bones)==65 and len(A.animation_data.nla_tracks)==53
def store_identity():
    d=hashlib.sha256()
    for _,v in [('pos',[tuple(x.co)for x in M.vertices]),('corners',[tuple(x.vector)for x in M.corner_normals]),
                ('tris',[p.vertices[:]for p in M.polygons]),('uv',[[tuple(q.uv)for q in c.data]for c in M.uv_layers]),
                ('weights',[[(g.group,g.weight)for g in v.groups]for v in M.vertices])]:
        if not isinstance(v,np.ndarray): d.update(json.dumps(v,separators=(',',':')).encode())
        else:d.update(v.tobytes())
    return d.hexdigest()
geom0=store_identity()
old=np.asarray([tuple(v.co*1000.)for v in M.vertices])
F=[p.vertices[:]for p in M.polygons]
uv=np.asarray([tuple(q.uv)for q in M.uv_layers.active.data])*2048.
uv[:,1]=2048.-uv[:,1]
Uv=[uv[list(p.loop_indices)]for p in M.polygons]
X,Y,Z=old.T
mask3=(np.abs(X)<65.5)&(Y<-24.)&(Z>1546.7)&(Z<1743.2)
pre={i for i,t in enumerate(F)if all(mask3[j]for j in t)}
# Only this known primary portrait UV island. Any off-island physical
# face triangles stay in the explicit forbidden set and 3-px guard.
allow={i for i in pre if np.all((Uv[i][:,0]>139.)&(Uv[i][:,0]<693.)&(Uv[i][:,1]>200.)&(Uv[i][:,1]<690.))}
assert len(allow)>2500
Q=np.concatenate([Uv[i]for i in sorted(allow)])
x0,y0=np.floor(Q.min(0)-5.).astype(int);x1,y1=np.ceil(Q.max(0)+5.).astype(int)
assert int((x1-x0)*(y1-y0))<310000 and 128<x0<x1<707 and 188<y0<y1<705,(x0,y0,x1,y1)
rows,cols=y1-y0,x1-x0
owner=np.full((rows,cols),-1,np.int32);other=np.zeros((rows,cols),bool);overlap=np.zeros_like(other)
pos=np.zeros((rows,cols,3),np.float64)
def raster(i):
 u=Uv[i]
 sx,sy=np.maximum(np.floor(u.min(0)).astype(int),(x0,y0));tx,ty=np.minimum(np.ceil(u.max(0)).astype(int)+1,(x1,y1))
 if sx>=tx or sy>=ty:return None
 J=np.column_stack((u[1]-u[0],u[2]-u[0]))
 if abs(np.linalg.det(J))<1.e-8:return None
 y,x=np.mgrid[sy:ty,sx:tx]
 q=np.column_stack((x.ravel()+.5-u[0,0],y.ravel()+.5-u[0,1]))@np.linalg.inv(J).T
 B=np.column_stack((1.-q.sum(1),q));on=np.all(B>=-1.e-6,axis=1)
 return y.ravel()[on]-y0,x.ravel()[on]-x0,B[on]
for i in range(len(F)):
 if i in allow:continue
 R=raster(i)
 if R:
    j,k,_=R;other[j,k]=True
for i in sorted(allow):
 R=raster(i)
 if R:
    j,k,v=R;p=v@old[list(F[i])]
    overlap[j,k]|=(owner[j,k]>=0)&(np.linalg.norm(pos[j,k]-p,axis=1)>.34)
    owner[j,k]=i;pos[j,k]=p
def grow(m,n):
 q=np.pad(m,n);r=m.copy()
 for j in range(2*n+1):
    for k in range(2*n+1):
      if (j-n)**2+(k-n)**2<=n*n:r|=q[j:j+rows,k:k+cols]
 return r
occupied=owner>=0
eligible=occupied&~grow(~occupied|other|overlap,3)
assert 39000<int(eligible.sum())<290001
node=next(n for n in M.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'and n.image.name=='KGR_R18_PortraitWithHandsColor')
source=node.image
assert source.colorspace_settings.name=='sRGB' and source.size[:]==(2048,2048)
def read(im):
 w,h=im.size[:];A=np.empty((h,w,4),np.float32)
 im.pixels.foreach_get(A.ravel());return A[::-1].copy()
native=read(source)
base=native[y0:y1,x0:x1,:3].copy()
def sr2lin(q):return np.where(q<=.04045,q/12.92,((q+.055)/1.055)**2.4)
def lin2sr(q):return np.where(q<=.0031308,q*12.92,1.055*np.maximum(q,0.)**(1./2.4)-.055)
p=sr2lin(base.astype(np.float64))
PY=np.sum(p*np.asarray([.2126,.7152,.0722]),axis=2)
logY=np.log(np.maximum(.005,PY))
logA=np.log(np.maximum(p[:,:,0],.004)/np.maximum(p[:,:,1],.004))
logB=np.log(np.maximum(p[:,:,2],.004)/np.maximum(p[:,:,1],.004))
x,y,z=pos.transpose(2,0,1);ax=np.abs(x)
ay,au=np.mgrid[y0:y1,x0:x1]
def S(a,b,u):
    u=np.clip((u-a)/(b-a),0.,1.);return u*u*(3.-2.*u)
def G(a,k):return np.exp(-(a/k)**2)
d=z-(1590.10+.16*np.cos(np.pi*x/18.)-.10*np.exp(-(x/3.)**2))
# Native features untouched or softly protected. Exact scar core itself is
# left intact; inherited dark freckles/pore detail are retained as residual
# instead of blurred/cloned from a target image.
scar_t=np.clip((ay-399.)/72.,0.,1.)
scar_x=274.9-48.8*scar_t-8.67*np.sin(scar_t*np.pi*.95)+.91*np.sin(scar_t*15.5)+.29*np.sin(scar_t*32.)-12.5*S(.39,.96,scar_t)
scar_soft=G(au-scar_x,7.6)*S(392.,400.,ay)*S(483.,470.,ay)
scar_exact=(np.abs(au-scar_x)<=5.7)&(ay>=398)&(ay<=473)
eyeliner=G(ax-31.5,21.5)*G(z-1657.,11.2)
brow=G(ax-32.0,24.)*G(z-1673.,8.8)
orbit=np.minimum(1.,.90*eyeliner+.66*brow)
nostril=G(ax-9.2,5.6)*G(z-1615.35,3.5)
lipcenter=S(18.7,12.25,ax)*G(d,3.15)
seal=S(18.2,12.1,ax)*G(d,.85)
# A tissue field is fitted only to native healthy skin anchors, away
# from shadows/lashes, pigmented scar, nostril and lip. Coordinates are
# fixed source mesh points, pooled across both sides with a robust fit.
patchfront=S(-62.,-81.,y)
tissue=(eligible&(patchfront>.1)&(orbit<.17)&(nostril<.12)&(lipcenter<.15)&(scar_soft<.25)
        &(z>1554.)&(z<1710.)&(ax<50.0))
tissue&=(PY>.097)&(PY<.56)
assert int(tissue.sum())>9000
def fieldvars(x,z):
    u=x/46.;v=(z-1616.0)/68.
    return np.stack([u*0.+1.,v,v*v,v**3,u*u,u**4,u*u*v,u*u*v*v],axis=-1)
XX=fieldvars(ax,z);twin=XX[tissue]
def robust(q):
 f=q[tissue];h=np.ones_like(f)
 beta=np.linalg.lstsq(twin,f,rcond=None)[0]
 for repeat in range(5):
    r=f-twin@beta
    a=np.maximum(.035,np.median(np.abs(r-np.median(r)))*1.4826)
    h=np.minimum(1., (1.32*a)/np.maximum(np.abs(r),1.e-8))
    h*=np.where(r<-.20,.53,1.)
    beta=np.linalg.lstsq(twin*np.sqrt(h[:,None]),f*np.sqrt(h),rcond=None)[0]
 return XX@beta, beta.tolist()
E0,beta=robust(logY)
CA,ba=robust(logA)
CB,bb=robust(logB)
def smooth_tab(image,σ):
 n=int(np.ceil(2.9*σ))
 u=np.arange(-n,n+1);w=np.exp(-.5*(u/σ)**2);w/=w.sum()
 q=np.pad(image,((0,0),(n,n)),mode='edge')
 q=np.apply_along_axis(lambda row:np.convolve(row,w,mode='valid'),1,q)
 q=np.pad(q,((n,n),(0,0)),mode='edge')
 return np.apply_along_axis(lambda row:np.convolve(row,w,mode='valid'),0,q)
weights=occupied.astype(float)*np.where(scar_exact,.08,1.0)
den=np.maximum(.001,smooth_tab(weights,12.80))
Ls=smooth_tab(logY*weights,12.80)/den
As=smooth_tab(logA*weights,12.80)/den
Bs=smooth_tab(logB*weights,12.80)/den
# Reference chroma only measured as differences among actual sampled swatches.
# No image pixels, detailed contours, pointwise color targets or luminance are
# transferred from this differently lit illustration.
gp=Path(R25_GOAL).resolve()
assert hashlib.sha256(gp.read_bytes()).hexdigest()=='e2d9cf1e223f30049abd7cd5125944d2d232748d0fe9d04cd5c946bc1eadb484'
ref=bpy.data.images.load(str(gp.resolve()),check_existing=False)
refpix=read(ref)
def op(q):
 r,g,b=sr2lin(np.asarray(q)[:3]);return np.log(max(.003,r)/max(.003,g)),np.log(max(.003,b)/max(.003,g))
def sq(x,y):
 a=refpix[y-5:y+6,x-5:x+6,:3]
 return np.array(op(np.median(a.reshape(-1,3),axis=0)))
goal0=np.median([sq(x,y)for x,y in ((330,427),(465,435),(306,510),(495,513),(395,570))],axis=0)
goalup=np.median([sq(x,y)for x,y in ((374,526),(395,521),(416,529))],axis=0)
goallo=np.median([sq(x,y)for x,y in ((376,544),(395,547),(414,543))],axis=0)
bpy.data.images.remove(ref)
del refpix
goal_lip_relative=.5*(goalup+goallo)-goal0
base_med=np.array([float(np.median(logA[tissue])),float(np.median(logB[tissue]))])
native_lip=(lipcenter>.70)&eligible
cur_lip=np.array([np.median(logA[native_lip]),np.median(logB[native_lip])])-base_med
# Limit relative chroma shifts to less than a tenth in log-opponent scale.
# Target value is an aggregate preference, not absolute pigment matching.
rel_shift=np.clip(.19*(goal_lip_relative-cur_lip),-.075,.060)
warmer=(.25+.75*G(ax-25.,21.))*G(z-1591.,37.)
# De-lit skin regularization uses fitted plane instead of just lighting-
# pinned local dabs. Blend ratio in log space preserves exact native high
# frequencies because smooth values enter as offsets, not full replacements.
gate=eligible.astype(float)*S(1549.2,1561.,z)*S(1738.5,1708.0,z)*S(62.0,42.,ax)*S(-26.,-60.,y)
gate*=1.-.94*scar_soft
gate[scar_exact]=0.
gate*=1.-.81*orbit
gate*=1.-.78*nostril
lift=(E0-Ls)*(.48+.25*warmer)
# Remove stationary dark cheeks and alar/philtrum rails, not geometry. Prevent
# bleaching deep lashes and physical mouth shadow; preserve lips' darker
# intrinsic reflectance while cleaning broad, displaced edge smudges.
lift=np.clip(lift,-.145,.52)
rails=G(ax-5.1,3.4)*G(z-1601.4,5.9)
old_corners=G(ax-19.2,5.8)*G(d+.12,4.0)*(1.-.88*lipcenter)
lift+=.17*rails*np.clip((E0-Ls)/.42,0.,1.)
lift+=.135*old_corners*np.clip((E0-Ls)/.45,0.,1.)
lift*=1.-.86*lipcenter
lift*=1.-.91*seal
# Mild global natural dusk on excessively warm skin, but no target luminosity
# map. Border and genuine dark tissues are braked well before image limits.
lift-=.032*(1.-.60*lipcenter)
na=(CA-As)*(.25+.25*warmer)-.067*warmer+.015
nb=(CB-Bs)*(.25+.20*warmer)+.041*warmer-.008
na=np.clip(na,-.15,.140);nb=np.clip(nb,-.14,.135)
na=na*(1.-.77*lipcenter)+rel_shift[0]*.58*lipcenter
nb=nb*(1.-.77*lipcenter)+rel_shift[1]*.58*lipcenter
limit=1.-.56*seal
NA=logA+na*gate*limit;NB=logB+nb*gate*limit
Yout=np.exp(logY+lift*gate)
ra=np.exp(NA);rb=np.exp(NB)
g=Yout/(.2126*ra+.7152+.0722*rb)
out=lin2sr(np.clip(np.stack((ra*g,g,rb*g),axis=2),.0,1.))
native2=native.copy();native2[y0:y1,x0:x1,:3]=np.where((gate>0.)[:,:,None],out,base)
# Outside-face sampling, source alpha, direct scar core and image slots are
# assert-checked byte-equivalent after quantization. The actual scene file
# or repo is not modified; only current live GPU-less Blender scratch.
C=np.uint8(np.rint(np.clip(native2[::-1],0,1)*255.));B=np.uint8(np.rint(np.clip(native[::-1],0,1)*255.))
ch=np.any(C!=B,axis=2)
inside=np.zeros((2048,2048),bool);inside[y0:y1,x0:x1]=eligible&~scar_exact;inside=inside[::-1]
assert np.array_equal(C[:,:,3],B[:,:,3]) and not np.any(ch&~inside)
assert 5000<int(ch.sum())<290001
outim=bpy.data.images.new('KGR_R25_A_VisibleFaceDelit',width=2048,height=2048,alpha=True)
outim.colorspace_settings.name='sRGB'
raw=C.astype(np.float32);raw*=1./255.
outim.pixels.foreach_set(raw.ravel());outim.update();outim.file_format='PNG';outim.pack()
outim.pixels.foreach_get(raw.ravel())
assert np.array_equal(np.uint8(np.rint(np.clip(raw,0,1)*255.)),C)
node.image=outim
assert geom0==store_identity()
sc.name='R25_A';bpy.context.view_layer.update()
R={'baseline':'cea5dfcf3879be76942a227b727bec6e9966763138ae22843ae68496c2350134','source_normal_and_hand_unchanged':True,
   'protected_geometry_normal_uv_weight_sha256':geom0,'one_material':M.materials[0].name,'scene':sc.name,
   'roi_atlas_xyxy':list(map(int,(x0,y0,x1,y1))),'guard_texels':int(eligible.sum()),'off_island_tris_excluded':len(pre)-len(allow),'source_tissue_fit_samples':int(tissue.sum()),
   'uv_overlap_guard_texels':int(overlap.sum()),'source_scar_protected_core_pixels_exact':int((scar_exact&eligible).sum()),
   'changed_color_pixels':int(ch.sum()),'other_decoded_RGBA_exact':True,'alpha_all_exact':True,
   'only_image':outim.name,'image_sha256':hashlib.sha256(outim.packed_file.data).hexdigest(),
   'goal_reference_use':'Relative aggregate opponent-chroma differences between clean skin/vermilion only; no reference intensity, pixels, contours or projection.',
   'reference_skin_log_opp':goal0.tolist(),'relative_reference_lip_hue':goal_lip_relative.tolist(),
   'relative_native_lip_hue':cur_lip.tolist(),'applied_low_relative_chroma_adjustment':rel_shift.tolist(),
   'fit_low_frequency_native_log_luma':beta,'fit_native_R_G':ba,'fit_native_B_G':bb,'artifact':'live BlenderMCP scratch'}
Path(R25_RECEIPT).write_text(json.dumps(R,indent=2)+'\n')
print('R25 exact guarded de-lit surface',R)
