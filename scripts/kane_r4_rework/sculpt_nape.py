"""Resculpt the genuinely visible rear from the OWNER Body-Back crop, not the generated turnarounds."""
import bpy,sys,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
if bpy.context.scene.get('Rework milestone')!='Aligned':raise ValueError('Expected camera-aligned sculpt')
# Register the canonical rear detail within the actual camera before sculpting.
crop=bpy.data.images.load(str(root/'work/Owner-BodyBack-HeadCrop.png'));crop.name='OWNER DETAIL | crop of Body-Back';crop.pack();crop.filepath='//Owner-BodyBack-HeadCrop.png'
coll=bpy.data.collections['RW | Goal registration'];cam=bpy.data.objects['RW Goal | Face Front'].copy();cam.data=cam.data.copy();cam.name='RW Goal detail | Back from Body-Back';coll.objects.link(cam);t=Vector((.001,-.015,1.6984));cam.location=t+Vector((0,3.5,0));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.background_images[0].image=crop;cam.data.background_images[0].alpha=.38;cam['Source']='Head-only crop of actual owner Body-Back; no inferred pixels inside the head.';bpy.context.scene.camera=cam
def components(ob):
 n=len(ob.data.vertices);par=list(range(n))
 def find(a):
  while par[a]!=a:par[a]=par[par[a]];a=par[a]
  return a
 for e in ob.data.edges:
  a,b=e.vertices;par[find(a)]=find(b)
 by={}
 for j in range(n):by.setdefault(find(j),[]).append(j)
 return [np.array(x) for x in sorted(by.values(),key=lambda x:x[0])]
def unit(v,axis=-1):return v/np.maximum(np.linalg.norm(v,axis=axis,keepdims=True),1.e-9)
# Build a native BVH of the actual skull; backing hair and directional locks must not sink through it.
face=bpy.data.objects['16 • Kane face'];comp=components(face);vi=set(max(comp,key=len).tolist());fv=base(face)
surface_faces=[list(p.vertices) for p in face.data.polygons if p.vertices[0] in vi]
head_tree=BVHTree.FromPolygons([Vector(a) for a in fv],surface_faces)
def scalp_y(x,z):
 hit=head_tree.ray_cast(Vector((float(x),.30,float(z))),Vector((0,-1,0)),.31)
 return hit[0].y if hit[0] is not None else -.2
def dome(cur,which):
 x,y,z=cur.T;w=sm(-.012,.038,y);pin=(.11+.11*w)*sm(1.755,1.828,z)*sm(.017,.071,np.abs(x))
 cur[:,0]=x*(1.-pin);cur[:,2]-=.011*w*sm(.029,.082,np.abs(x))*sm(1.762,1.827,z)
 # Rear base is an actual closed skull cap underneath the sculpted locks. Keep it ABOVE the human skull,
 # rather than merely darkening exposed flesh. Preserve real ear windows and the forehead.
 inds=np.where((cur[:,1]>.016)&(cur[:,2]>1.62))[0]
 if which is not None:
  low=sm(1.678,1.625,cur[which,2])*sm(.012,.058,cur[which,1]);cur[which,2]-=.009*low
  for k in which:
   if cur[k,1]>.012 and cur[k,2]>1.606:cur[k,1]=max(cur[k,1],scalp_y(cur[k,0],cur[k,2])+.0054)
 return cur
def coords(x,z):
 # Taper through the occiput, full crown; lower layers do not form straight columns down the back of the neck.
 rho=.101*(.73+.27*sm(1.616,1.733,z))
 return .002+.114*np.sqrt(np.clip(1-(x/np.maximum(.032,rho))**2-((z-1.731)/.125)**2,.017,1))
def curl_field(v):
 x,y,z=v.T;rear=sm(.025,.086,y);low=sm(1.735,1.612,z);d=np.zeros_like(v)
 d[:,0]-=.16*x*low*rear;d[:,1]-=.011*rear*(.48+.52*low);d[:,2]+=.0080*rear*low
 # Compress old central backing slightly so newly swept sections interlock visibly.
 d[:,1]-=.0085*rear*g(x,.0,.062)*g(z,1.742,.061)
 d[:,0]-=.08*x*rear*sm(1.77,1.825,z);d[:,2]-=.009*rear*sm(.036,.086,np.abs(x))*sm(1.77,1.828,z)
 d[:,2]+=.010*rear*low*sm(.027,.076,np.abs(x))
 return d
o=bpy.data.objects['17 • Ash hair'];v=base(o);iv=components(o);q=v+curl_field(v);eligible=[]
for i,ix in enumerate(iv):
 n=(len(ix)-2)//10
 if n*10+2!=len(ix) or n<7:continue
 ring=ix[:-2].reshape(n,10);cc=v[ring].mean(1)
 if cc[0,1]>.012 and cc[:,1].mean()>.029 and cc[:,1].max()>.054 and cc[:,2].max()>1.702:eligible.append((i,ix,cc))
dress=[];membership={}
for side,sets in [(-1,[w for w in eligible if w[2].mean(0)[0]<0]),(1,[w for w in eligible if w[2].mean(0)[0]>=0])]:
 sets=sorted(sets,key=lambda a:(-a[2][0,2],-abs(a[2][0,0]))) # Old crown components remain top; old underlayers form nape.
 for j,(i,ix,org) in enumerate(sets):
  nr=len(org);ring=ix[:-2].reshape(nr,10);m=len(sets);t=np.linspace(0,1,nr);tier=min(3,int(4*j/m));local=j-sum(1 for k in range(j) if min(3,int(4*k/m))!=tier);cnt=sum(min(3,int(4*k/m))==tier for k in range(m));frac=(local+.5)/max(1,cnt);theta=2.399963*i
  # Four overlapping ranks from a displaced crown whorl, not individual vertical tubes.
  root_z=[1.837,1.801,1.763,1.721][tier]-.013*frac+.002*math.sin(theta)
  tip_z=[1.757,1.719,1.682,1.626][tier]-.011*frac+.003*math.sin(theta+.5)
  root_x=side*((.008+(.039 if tier==0 else .045)*frac)+(.0 if tier==0 else .028)+.005*(tier==3))
  tip_x=side*((.0009+.039*frac)+.004*(tier==3));mid=side*((.022+.007*frac)*np.sin(np.pi*t)+.008*np.sin(2*np.pi*t+.18*math.sin(theta))*np.sin(np.pi*t))
  if local==0:
   # Central alternating locks grow over their opposite number, hiding skull at the whorl, not a V-shaped hole.
   root_x=side*(.008+.003*tier);tip_x=-side*(.012+.004*(tier%2));mid=side*.017*np.sin(np.pi*t)
  x=root_x*(1-t)+tip_x*t+mid+.004*math.sin(theta)*t*(1-t)
  z=root_z+(tip_z-root_z)*t+.004*np.sin(t*np.pi*1.5+frac)*np.sin(t*np.pi)
  y=coords(x,z)+.006+(.006+.006*(1-frac))*np.sin(np.pi*t)+.0021*np.sin(t*np.pi*2.3+theta)*np.sin(np.pi*t)
  if local==0:y+=.0065+.002*np.cos(t*np.pi+side)
  # Conform the groove/root to real posterior volume, not an ideal ellipsoid.
  baseline=np.array([scalp_y(x0,z0)+.0085 for x0,z0 in zip(x,z)])
  y=np.maximum(y,baseline+.003*np.sin(np.pi*t))
  c=np.column_stack((x,y,z));tang=unit(np.gradient(c,axis=0));rad=unit(np.column_stack((x/.100**2,(y-.002)/.114**2,(z-1.731)/.125**2)))
  axis=unit(np.cross(tang,rad));outer=unit(np.cross(axis,tang));tang0=unit(np.gradient(org,axis=0));rad0=unit(np.column_stack((org[:,0]/.1**2,(org[:,1]-.002)/.114**2,(org[:,2]-1.731)/.125**2)));axis0=unit(np.cross(tang0,rad0));out0=unit(np.cross(axis0,tang0));off=v[ring]-org[:,None,:]
  uu=(off*axis0[:,None,:]).sum(2);vv=(off*out0[:,None,:]).sum(2);uu/=np.maximum(np.max(abs(uu),axis=1,keepdims=True),.00001);vv/=np.maximum(np.max(abs(vv),axis=1,keepdims=True),.00001)
  breadth=(.0198 if local==0 else .0173)*(1-.07*tier)*(.79+.21*np.sin(t*np.pi))*(1-.88*t**2.3)
  thickness=.0053*(.57+.43*np.sin(t*np.pi))*(1-.94*t**2.0)
  q[ring]=(c[:,None,:]+axis[:,None,:]*uu[:,:,None]*breadth[:,None,None]+outer[:,None,:]*vv[:,:,None]*thickness[:,None,None]);q[ix[-2]]=c[0];q[ix[-1]]=c[-1]
  dress.append((c,axis,outer,breadth,thickness,org,side,frac,i));membership[i]=True
q=dome(q,iv[0]);apply(o,q-v);stats={o.name:modstats(q-v)}
# Accent strands run along their local shaft, not between unrelated moving locks.
for name,nw in [('18 • Hair strands',0),('20 • Loose hair',5)]:
 ob=bpy.data.objects[name];orig=base(ob);after=orig+curl_field(orig);iids=components(ob);changed=0
 for j,ix in enumerate(iids):
  cloud=orig[ix];cent=cloud.mean(0)
  if cent[1]<.038 or np.max(cloud[:,1])<.062 or np.percentile(cloud[:,1],25)<.012:continue
  ds=[r for r in dress if np.sign(cent[0])==r[6]] or dress
  rr=min(ds,key=lambda r:np.linalg.norm(cent-r[5].mean(0)));c,ax,out,w,h,oc,sg,frac,_=rr
  if nw:n=(len(ix)-2)//nw; nc=nw;caps=True
  else:
   # Existing artist tubular accents: many are 3-sided open links; do not alter topology.
   if len(ix)%3==0:nc=3;caps=False;n=len(ix)//3
   elif len(ix)%4==0:nc=4;caps=False;n=len(ix)//4
   else:continue
  faces=ix[:-2].reshape(n,nc) if caps else ix.reshape(n,nc);t0=.07+.24*((j*.371)%1);t1=.70+.27*((j*.597)%1);ts=np.linspace(t0,t1,n);u=np.linspace(0,1,len(c));vpos=np.array([[np.interp(t,u,c[:,k]) for k in range(3)] for t in ts]);aa=unit(np.array([[np.interp(t,u,ax[:,k]) for k in range(3)] for t in ts]));oo=unit(np.array([[np.interp(t,u,out[:,k]) for k in range(3)] for t in ts]));uu=.77*math.sin(j*2.399);w0=np.interp(ts,u,w);h0=np.interp(ts,u,h)
  cc=vpos+aa*(uu*w0)[:,None]+oo*((1.-.52*uu**2)*h0)[:,None];radius=(.00048 if nw else .00027)*(1-.88*np.linspace(0,1,n)**2)
  for k in range(nc):after[faces[:,k]]=cc+radius[:,None]*(aa*np.cos(k*2*np.pi/nc)+oo*.52*np.sin(k*2*np.pi/nc))
  if caps:after[ix[-2]]=cc[0];after[ix[-1]]=cc[-1]
  changed+=1
 after=dome(after,None);apply(ob,after-orig);stats[name]={**modstats(after-orig),'real_fibres_swept':changed}
# Use the actual owner's back-body painting, not the AI-inferred rear plate, as a native surface pigment.
im=crop;w,h=im.size;p=np.empty(w*h*4,dtype='f4');im.pixels.foreach_get(p);p=p.reshape(h,w,4)
for nm in ('17 • Ash hair','18 • Hair strands','20 • Loose hair'):
 ob=bpy.data.objects[nm];p3=base(ob);x,y,z=p3.T;U=.5-(x-.001)/.322;V=.5+(z-1.6984)/.322;image_uv(ob,'RW rear owner crop',np.column_stack([U,V]))
 for uv,ori,z0 in [('RW Frontal fibre tint',0,1.6984),('RW Profile fibre tint',1,1.690)]:
  image_uv(ob,uv,np.column_stack((.5+(p3[:,ori]+(.015 if ori else -.001))/.322,.5+(z-z0)/.322)))
 pix=p[np.clip((V*h).astype(int),0,h-1),np.clip((U*w).astype(int),0,w-1),:3];grey=pix.mean(1);R,G,B=pix.T
 valid=(1-sm(.19,.32,grey))*(1-sm(.041,.096,R-G)*sm(.035,.09,R-B));wt=sm(.012,.082,y)*sm(1.597,1.625,z)*valid*(V>0)*(V<1)*(U>0)*(U<1)
 # Mask by head azimuth only for the final, safely extended pigment. No paper/skin can leak into these UVs.
 attr(ob,'RW.Hair.Back',.985*sm(-.012,.045,y)*sm(1.59,1.616,z))
mat=bpy.data.materials['R4 • Ash hair'];nt=mat.node_tree;n=nt.nodes;link=nt.links.new;uv=n.new('ShaderNodeUVMap');uv.uv_map='RW rear owner crop';tx=n.new('ShaderNodeTexImage');tx.name='Owner dorsal flow';pig=bpy.data.images.load(str(root/'work/Owner-Back-Pigment.png'));pig.name='OWNER DETAIL | posterior fibre pigment';pig.pack();pig.filepath='//Owner-Back-Pigment.png';tx.image=pig;link(uv.outputs[0],tx.inputs[0]);att=n.new('ShaderNodeAttribute');att.attribute_name='RW.Hair.Back'
def mixcol(dest):
 old=dest.links[0].from_socket;mix=n.new('ShaderNodeMixRGB');link(att.outputs['Fac'],mix.inputs[0]);link(old,mix.inputs[1]);link(tx.outputs['Color'],mix.inputs[2]);link(mix.outputs[0],dest)
mixcol(n['Principled BSDF'].inputs['Base Color']);mixcol(n['Painted light'].inputs['Color'])
# Behind the skull, do not reuse the old frontal/medal reflection material on the rerouted fibres.
# Preserve actual light response; only 34% unlit colour stabilises the deep tone (no new silhouette geometry).
surf=n['Material Output'].inputs['Surface'];old=surf.links[0].from_socket;rear_m=n.new('ShaderNodeBsdfPrincipled');rear_m.name='RW | Back graphite';rear_m.inputs['Roughness'].default_value=.63;rear_m.inputs['Specular IOR Level'].default_value=.075;link(tx.outputs['Color'],rear_m.inputs['Base Color'])
ink=n.new('ShaderNodeEmission');ink.inputs['Strength'].default_value=.92;link(tx.outputs['Color'],ink.inputs['Color'])
lit=n.new('ShaderNodeMixShader');lit.inputs[0].default_value=.34;link(rear_m.outputs[0],lit.inputs[1]);link(ink.outputs[0],lit.inputs[2])
final=n.new('ShaderNodeMixShader');link(att.outputs['Fac'],final.inputs[0]);link(old,final.inputs[1]);link(lit.outputs[0],final.inputs[2]);link(final.outputs[0],surf)
report={'stage':'Nape','owner_source':'Kane-R3-Body-Back.png crop 228x228 (x396,y10); native skull-backed root; crown/nape flow grounded in original owner art','new_directional_locks':len(dress),'new_triangles':0,'objects':stats}
finish(root,'Nape',report,'Kane-R3-Body-Back.png')
