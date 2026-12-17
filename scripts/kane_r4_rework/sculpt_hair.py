# Stage 2: groom the existing head-weighted rings in their actual 3D rest space.
# Every section is moved with its neighbours. No cards, bones, materials or clips are swapped from a later Kane.
import sys,math,bpy,numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
if bpy.context.scene.get('Rework milestone')!='Face':raise ValueError('Start from face checkpoint')
hair=bpy.data.objects['17 • Ash hair'];strand=bpy.data.objects['18 • Hair strands'];wisp=bpy.data.objects['20 • Loose hair']
def islands(o):
    v=base(o);par=list(range(len(v)))
    def find(a):
        while par[a]!=a:
            par[a]=par[par[a]];a=par[a]
        return a
    for e in o.data.edges:
        a,b=e.vertices;par[find(a)]=find(b)
    by={}
    for j in range(len(v)):by.setdefault(find(j),[]).append(j)
    return [np.array(c) for c in sorted(by.values(),key=lambda t:t[0])]
v=base(hair);hh=islands(hair)
def field(v):
    x,y,z=v.T;a=np.abs(x);s=np.sign(x);d=np.zeros_like(v)
    crown=sm(1.680,1.820,z)
    d[:,2]+=.0185*crown+.0028*crown*g(x,.018,.043)*g(y,-.040,.048)
    d[:,0]+=s*.0090*sm(.032,.090,a)*sm(1.682,1.762,z)
    d[:,1]+=-.0068*sm(.043,.110,y)*sm(1.666,1.744,z)-.0032*sm(-.041,-.101,y)*sm(1.705,1.779,z)
    # Taper the nape down and into the neck. Long central rear blades and shorter side locks form an asymmetric V, not a straight hem.
    nape=sm(-.012,.066,y)*sm(1.745,1.639,z)
    d[:,2]-=nape*(.029+.008*g(a,.038,.035))
    d[:,1]-=nape*(.009+.014*sm(.060,.108,y));d[:,0]-=s*nape*.008
    # Ear windows: temple blades move forwards, mastoid blades sweep aft, top arc stays full.
    gate=sm(.048,.076,a)*g(y,-.008,.027)*g(z,1.689,.026)
    d[:,1]+=.032*gate*np.tanh((y+.010)/.008)
    d[:,2]+=.0087*gate*sm(-.033,.016,y)
    # Bring the central fringe back down toward the brow, preserving the double contour of the part.
    d[:,2]-=.0065*g(a,.025,.025)*g(y,-.1,.02)*g(z,1.741,.022)
    # A little extra fall over the temples to keep a fine sideburn rather than clipping the ear off.
    d[:,2]-=.009*sm(.039,.074,a)*g(y,-.055,.018)*sm(1.714,1.657,z)
    return d
glob=field(v);full=v+glob
sec=[]
for i,ix in enumerate(hh[1:],1):
    n=(len(ix)-2)//10
    if 10*n+2!=len(ix):continue  # tiny accessory detail, only the common grooming field applies
    rings=ix[:-2].reshape(n,10);org=v[rings];cur=full[rings];cen=cur.mean(1);p=org.mean((0,1));a=abs(p[0]);side=np.sign(p[0]);theta=2.399963*i
    t=np.linspace(0,1,n);w=sm(.38,1,t)
    # narrow blunt terminals, with tapered, heterogeneous S-lines rather than uniform zigzag noise
    shrink=1.-(.18+.18*(.5+.5*math.sin(theta)))*w
    flex=np.zeros((n,3));amp=.0026+.0025*(.5+.5*math.cos(theta*.63))
    flex[:,0]=amp*np.sin(math.pi*t)*np.sin(theta+.6*t)+.0024*t*t*np.sin(theta+1.1)
    flex[:,1]=amp*np.sin(math.pi*t)*np.cos(theta+.8*t)+.0021*t*t*np.cos(theta)
    low=sm(1.750,1.680,cen[:,2]);back=sm(-.015,.04,p[1]);under=back*low
    flex[:,2]=-.0092*under*w*(.55+.45*math.sin(theta))-.003*w*sm(-.06,-.091,p[1])*g(a,.04,.03)
    rot=(.15+.15*math.cos(theta))*np.sin(1.9*t)*t*side
    off=cur-cen[:,None,:];a0=off[:,:,0].copy();a1=off[:,:,1].copy()
    off[:,:,0]=a0*np.cos(rot)[:,None]-a1*np.sin(rot)[:,None];off[:,:,1]=a0*np.sin(rot)[:,None]+a1*np.cos(rot)[:,None]
    final=cen[:,None,:]+off*shrink[:,None,None]+flex[:,None,:]
    full[rings.reshape(-1)]=final.reshape(-1,3)
    full[ix[-2]]+=flex[0];full[ix[-1]]+=flex[-1]
    sec.append((i,rings,cen+flex,theta))
# Smooth transfer from the actual moved ribbons to their existing attached filaments; preserve small surface offsets.
extra=full-v-glob;tree=KDTree(len(v))
for i,co in enumerate(v):tree.insert(co,i)
tree.balance()
def follow(orig):
    dest=orig+field(orig)
    for k,p in enumerate(orig):
        near=tree.find_n(p,5);w=1/(np.array([a[2] for a in near])+0.0013)**2;w/=w.sum()
        dest[k]+=np.sum(extra[[a[1] for a in near]]*w[:,None],axis=0)
    return dest
sv=base(strand);sf=follow(sv);wv=base(wisp);wf=follow(wv)
# Repurpose 27 real low-importance flyaway tubes into tapered, lagging nape whisks, rooted on remodeled back locks.
# These keep their original Head weights and vertex count; their start sits inside a real underlying dress lock.
lowlocks=[r for r in sec if v[r[1][-1]].mean(0)[1]>.011 and v[r[1][-1]].mean(0)[2]<1.710]
lowlocks=sorted(lowlocks,key=lambda r:math.atan2(float(r[2][-1,0]),float(r[2][-1,1])+.0001))
wi=islands(wisp)
for j,ix in enumerate(wi):
    if j%3!=0 or not lowlocks:continue
    _,rings,cent,seed=lowlocks[round((j//3)*(len(lowlocks)-1)/max(1,(len(wi)-1)//3))];n=(len(ix)-2)//5
    if n*5+2!=len(ix):continue
    theta=1.63*j;start=max(0,int(.42*(len(rings)-1)));a,b,c=cent[start].copy(),cent[(start+len(cent)-1)//2].copy(),cent[-1].copy()
    radial=np.array([c[0],c[1]+.022,.008]);radial/=max(1e-5,np.linalg.norm(radial))
    b+=radial*.0055;a+=radial*.004;tip=c+np.array([.006*math.sin(theta),.005*math.cos(theta),-.013-.012*(.5+.5*math.sin(.37*theta))]);b[2]+=.002
    ts=np.linspace(0,1,n);trace=[]
    for t in ts:
        # Cubic passes through real lower lock; fourth point lifts free.
        v0=(1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*tip;trace.append(v0+radial*.003*math.sin(t*math.pi))
    trace=np.array(trace);mat=ix[:-2].reshape(n,5)
    for n0,t in enumerate(ts):
        tang=trace[min(n-1,n0+1)]-trace[max(0,n0-1)];tang/=max(1e-6,np.linalg.norm(tang))
        side=np.cross(tang,radial);side/=max(1e-6,np.linalg.norm(side));out=np.cross(side,tang)
        radius=(.00075+.00060*math.sin(math.pi*t))*(1-.93*t**1.5)
        for jj in range(5):wf[mat[n0,jj]]=trace[n0]+radius*(math.cos(jj*math.tau/5)*side+.48*math.sin(jj*math.tau/5)*out)
    wf[ix[-2]]=trace[0];wf[ix[-1]]=trace[-1]
report={'stage':'Hair','dressed_hair_components':len(hh),'repurposed_nape_wisps':len(wi[::3]),'mesh_count_change':0,'triangle_count_change':0,'objects':{}}
for o,d in [(hair,full-v),(strand,sf-sv),(wisp,wf-wv)]:
    apply(o,d);report['objects'][o.name]=modstats(d)
# Rougher broad masses and finer localized sheen; neutral espresso instead of the R4 copper wash.
mat=bpy.data.materials['R4 • Ash hair'];nt=mat.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.515;bs.inputs['Specular IOR Level'].default_value=.165
color=nt.nodes['Painted light'].inputs['Color'];orig=color.links[0].from_socket
adjust=nt.nodes.new('ShaderNodeHueSaturation');adjust.name='RW • cooled graphite';adjust.label='Tone caramel down; retain silver';adjust.inputs['Saturation'].default_value=.68;adjust.inputs['Value'].default_value=.88
nt.links.new(orig,adjust.inputs['Color']);nt.links.new(adjust.outputs[0],color)

# Paint strand rhythm on this sculpt at real rest-space coordinates rather than a flat picture.
# Guard both silhouettes and skin-tone pixels. The shader never projects the face/ear or background onto hair.
def paint_channel(uvname, attrname, goal, orient):
 im=bpy.data.images[goal]; w,h=im.size; pix=np.empty(w*h*4,dtype='f4');im.pixels.foreach_get(pix);pix=pix.reshape(h,w,4)
 for ob in [hair,strand,wisp]:
  co=base(ob);x,y,z=co.T
  U=.5+((y+.015) if orient=='side' else (x-.001))/.322;V=.5+(z-(1.690 if orient=='side' else 1.6984))/.322
  image_uv(ob,uvname,np.column_stack((U,V)))
  ix=np.clip((U*w).astype(int),0,w-1);iy=np.clip((V*h).astype(int),0,h-1);rgb=pix[iy,ix,:3];R,G,B=rgb.T
  grey=rgb.mean(1); skin=sm(.075,.155,R-B)*sm(.032,.089,R-G)
  # Grey paper at unoccupied points has a linear luminance over 0.38; silver highlights still pass.
  valid=(1.-sm(.23,.37,grey))*(1.-skin)*(U>.01)*(U<.99)*(V>.01)*(V<.99)
  fac=(sm(.015,.075,np.abs(x))*sm(-.105,-.045,y)) if orient=='side' else (sm(-.019,-.087,y)*(1.-.9*sm(.060,.097,np.abs(x))))
  # The underpaint never replaces the lobe shape/light.
  attr(ob,attrname,.83*fac*valid)
 uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map=uvname
 tex=nt.nodes.new('ShaderNodeTexImage');tex.name=uvname;tex.image=im;nt.links.new(uv.outputs['UV'],tex.inputs['Vector'])
 att=nt.nodes.new('ShaderNodeAttribute');att.attribute_name=attrname
 def blend(old):
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.label=uvname;nt.links.new(att.outputs['Fac'],mix.inputs[0]);nt.links.new(old,mix.inputs[1]);nt.links.new(tex.outputs['Color'],mix.inputs[2]);return mix.outputs[0]
 return blend
process=paint_channel('RW Frontal fibre tint','RW.Hair.F','Kane-R3-Head-Front.png','front')
process2=paint_channel('RW Profile fibre tint','RW.Hair.S','Kane-R3-Head-Side.png','side')
basecol=bs.inputs['Base Color'];bc=basecol.links[0].from_socket
nt.links.new(process2(process(bc)),basecol)
nt.links.new(process2(process(adjust.outputs[0])),color)
finish(root,'Hair',report,'Kane-R3-Head-Side.png')
