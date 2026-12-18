"""Approximate perspective portrait camera using five owner portrait traces (front/profile are untouched)."""
import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion
from bpy_extras.object_utils import world_to_camera_view
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);lab=argv[1] if len(argv)>1 else 'GoalRefine'
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
s=bpy.context.scene;src=bpy.context.scene.get('Rework milestone');assert src=='GoalLook'
a=bpy.data.images['Kane-R3-Portrait.png'];assert a.packed_file and tuple(a.size)==(1122,1402)
f=bpy.data.objects['16 • Kane face'];p=base(f);x,y,z=p.T
mid=abs(x-.001)<.012;nv=p[mid&(z>1.654)&(z<1.691)];nose=nv[np.argmin(nv[:,1])]
ll=p[mid&(z>1.632)&(z<1.650)];lip=ll[np.argmin(ll[:,1])]
ch=p[mid&(y<-.075)&(z>1.577)&(z<1.625)];chin=ch[np.argmin(ch[:,2])]
eyes=[]
for ix in [-.03165,.03591]:
 sel=g(x,ix,.004)*g(z,1.707,.0035)*sm(-.047,-.079,y)
 ir=p[(sel>.30)];q=ir[np.argsort(ir[:,1])[:max(8,len(ir)//7)]].mean(0)
 eyes.append(q)
P=np.asarray([*eyes,nose,lip,chin])
obs=np.array([[205,239],[300,229],[239,287],[247,329],[271,372]],dtype=float)
center=np.array([0,-.008,1.655]);wid=np.array([1,1,.85,.94,.53])
def angles(q):
 az,alt,rl,ds,fl,cx,cy=q;az,alt,rl=np.deg2rad([az,alt,rl])
 direction=np.array([np.sin(az)*np.cos(alt),-np.cos(az)*np.cos(alt),np.sin(alt)])
 right=np.cross([0,0,1],direction);right/=np.linalg.norm(right)
 up=np.cross(direction,right)
 r=right*np.cos(rl)+up*np.sin(rl);u=-right*np.sin(rl)+up*np.cos(rl)
 return direction,r,u
def predict(q):
 dr,r,u=angles(q);head=P-center;ds=q[3]-head@dr
 return np.column_stack([q[5]+q[4]*(head@r)/ds,q[6]-q[4]*(head@u)/ds])
def cost(q):
 d0=(obs-predict(q))*wid[:,None]
 return np.sqrt((d0*d0).mean())+.045*max(0.,abs(q[2])-3)+.002*abs(q[4]/q[3]-1470)
bounds=np.array([[-6,45],[-9,15],[-10,12],[.60,2.7],[650,3900],[225,362],[264,380]])
q=np.array([19.,3.,0.,1.25,1765.,280.,320.]);steps=np.array([9.,6.,5.,.3,333.,20.,20.])
for i in range(17):
 for _ in range(20):
  changed=False
  for j in [5,6,3,4,0,1,2,4,5,6]:
   choices=[q]
   for sg in [-1,1]:
    t=q.copy();t[j]=np.clip(q[j]+sg*steps[j],*bounds[j]);choices.append(t)
   b=min(choices,key=cost)
   if cost(b)<cost(q):q=b;changed=True
  if not changed:break
 steps*=.67
dr,r,u=angles(q);src_cam=s.camera;name='RW Study | Owner portrait perspective fit'
cd=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,cd);bpy.data.collections['RW | Goal registration'].objects.link(cam)
cam.location=Vector(center+q[3]*dr);cam.rotation_euler=Vector(-dr).to_track_quat('-Z','Y').to_euler()
from mathutils import Matrix
R=Matrix((tuple(r),tuple(u),tuple(dr))).transposed()
cam.rotation_euler=R.to_euler();cd.type='PERSP';cd.lens=q[4]*cd.sensor_width/560;cd.sensor_fit='HORIZONTAL';cd.shift_x=.5-q[5]/560;cd.shift_y=(q[6]-350)/560;cd.show_background_images=True
pl=cd.background_images.new();pl.image=a;pl.alpha=.38;pl.display_depth='FRONT';pl.frame_method='FIT'
cam['Source']='Original owner perspective portrait, approximate placement using five manually traced key points. Not a new orthographic truth.'
s.render.resolution_x=560;s.render.resolution_y=700
bpy.context.view_layer.update()
proof=np.asarray([[k.x*560,(1-k.y)*700] for k in [world_to_camera_view(s,cam,Vector(x0)) for x0 in P]])
err=np.linalg.norm(obs-proof,axis=1);assert np.max(np.abs(proof-predict(q)))<.1,(proof,predict(q))
if src_cam:s.camera=src_cam
s.render.resolution_x=s.render.resolution_y=740
s['Other pictures']='Five exact orthographic Goal camera overlays + canonical owner rear crop + additional APPROXIMATE perspective portrait fit + four explicitly non-canonical occlusion aids.'
s['Current checklist']='Open 04 Compare and 03 Profile. Original head/front side distinguished from the perspective fit. This is an editable likeness candidate, not owner lock.'
finished={'engine':bpy.app.version_string,'portrait_landmark_frame':[560,700],'portrait_camera':name,'landmarks':dict(zip(('silver_side_eye','scar_side_eye','nose_tip','lip_mid','front_chin'),[{'owner_px':a.tolist(),'model_px':b.round(2).tolist(),'error_px':round(float(c),2)} for a,b,c in zip(obs,proof,err)])),'portrait_mean_error_px':round(float(err.mean()),2),'placement':{'azimuth_deg':float(q[0]),'elevation_deg':float(q[1]),'roll_deg':float(q[2]),'distance_m':float(q[3]),'lens_mm':float(cd.lens)},'not_geometry_or_likeness_score':True}
finish(root,lab,finished,'Kane-R3-Head-Front.png')
