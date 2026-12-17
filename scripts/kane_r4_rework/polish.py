# Apply camera-registered measured edits after inspecting real in-place translucent + wire frames.
import bpy,sys,json,hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *;from reference_lab import camname
s=bpy.context.scene
if s.get('Rework milestone')!='Registered':raise ValueError('Expected registered 38% owner background cameras, not flat images or earlier mesh.')
front=bpy.data.objects[camname('Face Front')];side=bpy.data.objects[camname('Face Side')]
for c in [front,side]:assert c.data.show_background_images and abs(c.data.background_images[0].alpha-.38)<.001
s.render.resolution_x=s.render.resolution_y=512;bpy.context.view_layer.update()
def pix(cam,v):
 a=world_to_camera_view(s,cam,Vector(v));return np.array([a.x*512,(1-a.y)*512])
def offset(cam,d):
 return np.asarray(cam.matrix_world.to_quaternion()@Vector((d[0]*cam.data.ortho_scale/512,-d[1]*cam.data.ortho_scale/512,0)))
def split(ob):
 n=len(ob.data.vertices);par=list(range(n))
 def find(a):
  while par[a]!=a:par[a]=par[par[a]];a=par[a]
  return a
 for e in ob.data.edges:
  a,b=e.vertices;par[find(a)]=find(b)
 g={}
 for i in range(n):g.setdefault(find(i),[]).append(i)
 return list(g.values())
face=bpy.data.objects['16 • Kane face'];brows=bpy.data.objects['19 • Brow strands'];v=base(face);x,y,z=v.T;A=np.abs(x-.002);I=split(face);sk=max(I,key=len);nose_i=sk[np.argmin(v[sk,1])];chin_i=sk[np.argmin(v[sk,2])]
nose0=pix(side,v[nose_i]);chin0=pix(front,v[chin_i]);d=np.zeros_like(v);nudge=offset(side,np.array([74.,289.])-nose0)
d+=nudge[None,:]*(g(x,.002,.013)*g(z,v[nose_i,2],.012)*sm(-.103,-.126,y))[:,None]
ch=offset(front,[0,424-chin0[1]]);d+=ch[None,:]*(g(x,.003,.046)*g(z,v[chin_i,2],.014)*sm(-.041,-.080,y))[:,None]
# The lobe ends early and far forward in the literal registered side view. Re-site and turn the whole auricle,
# not a single bright painted line. Keep inward root embedded and move a small skull support patch with it.
ear_stats=[]
for ix in I:
 if len(ix)!=266:continue
 ix=np.array(ix);p=v[ix];sg=np.sign(p[:,0].mean());px=np.array([pix(side,a) for a in p]);lo,hi=px.min(0),px.max(0);cent=(lo+hi)*.5
 # Owner profile is +X. Opposite ear follows its attachment but keeps its native asymmetry.
 aim=np.array([286.5,257.]);halfscale=np.array([1.10,.94]);desired=(px-cent)*halfscale+cent+(aim-cent)*(1.0 if sg>0 else .81);change=desired-px
 for k,(i,shift) in enumerate(zip(ix,change)):d[i]+=offset(side,shift)
 concha=sm(.068,.082,np.abs(p[:,0]))*g(px[:,0],cent[0],9.5)*g(px[:,1],cent[1]+2.,11.)
 d[ix,0]-=sg*concha*.0027
 if sg>0:ear_stats=[lo.tolist(),hi.tolist()]
# Root remains attached even through expression or yaw.
shell=np.zeros(len(v));shell[sk]=1
d[:,1]+=.0043*shell*sm(.055,.079,A)*g(y,-.006,.019)*g(z,1.683,.022)
# Tighter painted highlight, less glassy eyes and subtle eyebrow redirection. Glint islands move with the original eyes.
for ix in I:
 if len(ix)!=20:continue
 ix=np.array(ix);p=v[ix];center=p.mean(0);d[ix]+=(p-center)*-.22
apply(face,d)
material=bpy.data.materials['R4 • Complexion'];v=base(face);x,y,z=v.T
# Re-register both fixed UV paint fields to the refined positions. The moving skin never slides off the artwork in a pose.
image_uv(face,'RW | frontal glaze',np.column_stack((.5+(x-.001)/.322,.5+(z-1.6984)/.322)));image_uv(face,'RW | lateral glaze',np.column_stack((.5+(y+.015)/.322,.5+(z-1.690)/.322)))
sideattr=face.data.attributes['RW.Side.w'];val=np.empty(len(v),dtype='f4');sideattr.data.foreach_get('value',val)
for ix in I:
 if len(ix)==266:
  p=v[ix];plot=np.array([pix(side,a) for a in p]);ellipse=np.exp(-.5*((plot[:,0]-287)/17)**2-.5*((plot[:,1]-257)/25)**2);val[ix]=np.maximum(val[ix],.77*ellipse)
sideattr.data.foreach_set('value',val);hair_results={}
for nm in ('17 • Ash hair','18 • Hair strands','20 • Loose hair'):
 ob=bpy.data.objects[nm];q=base(ob);xx,yy,zz=q.T;sg=np.sign(xx);a=np.abs(xx)
 # A clear crescent around the actual shifted ear, especially behind the antihelix. No hard clipping.
 ear=sm(.057,.079,a)*g(yy,.006,.022)*g(zz,1.688,.021);h=np.zeros_like(q)
 h[:,0]-=sg*.008*ear;h[:,1]+=.011*ear*np.tanh((yy-.002)/.010);h[:,2]+=.008*ear*sm(1.664,1.714,zz)
 # Pull the tallest exposed, floating individual ends back into a unified crown; keep the soft outer silhouette.
 if nm.startswith('20'):h[:,2]-=.003*sm(1.81,1.854,zz)
 apply(ob,h);hair_results[nm]=modstats(h)
 for uv,ori,z0 in [('RW Frontal fibre tint',0,1.6984),('RW Profile fibre tint',1,1.690)]:
  p=base(ob);image_uv(ob,uv,np.column_stack((.5+(p[:,ori]+(.015 if ori else -.001))/.322,.5+(p[:,2]-z0)/.322)))
r={'stage':'Aligned','objects':{'face':modstats(d),**hair_results},'profile_tip_before':nose0.tolist(),'profile_tip_after':pix(side,v[nose_i]).tolist(),'profile_goal_tip':[74,289],'front_chin_before':chin0.tolist(),'front_chin_after':pix(front,v[chin_i]).tolist(),'front_goal_chin_y':424,'visible_ear_bounds_before':ear_stats,'visible_ear_target_center_px':[286.5,257.],'owner_view':'positive X lateral; opposite ear retains its original asymmetry','background_opacity':.38}
finish(root,'Aligned',r,'Kane-R3-Head-Front.png')
