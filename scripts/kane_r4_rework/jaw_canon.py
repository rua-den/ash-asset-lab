"""Reduce the extended fictional chin with the original front/profile plates and *fixed* portrait camera."""
import sys,bpy,numpy as np,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);lab=args[1];strength=float(args[2]) if len(args)>2 else 1.;corner=len(args)>3 and args[3]=='corner';shelf=len(args)>3 and args[3] in ('shelf','corner');rail=len(args)>3 and args[3] in ('rail','shelf','corner');balanced=len(args)>3 and args[3] in ('balanced','rail','shelf','corner')
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
s=bpy.context.scene;assert s.get('Rework milestone')=='GoalRefine'
names=['RW Goal | Face Front','RW Goal | Face Side','RW Study | Owner portrait perspective fit']
C=[bpy.data.objects[k] for k in names]
assert all(a.data.background_images[0].image.packed_file and abs(a.data.background_images[0].alpha-.38)<1e-4 for a in C)
f=bpy.data.objects['16 • Kane face'];v=base(f);x,y,z=v.T
sk_id=f.vertex_groups['Edit | Skull'].index
sk=np.array([p.index for p in f.data.vertices if any(u.group==sk_id for u in p.groups)],'i4')
as_sk=np.zeros(len(v),bool);as_sk[sk]=True
# As traced on the old portrait alignment. Preserve its camera and the exact vertex to separate sculpt improvement from registration.
chin_mask=(np.abs(x-.001)<.012)&(y<-.075)&(z>1.577)&(z<1.625);ch_ix=np.where(chin_mask)[0]
fixed_chin=ch_ix[np.argmin(z[ch_ix])];frame0=(s.render.resolution_x,s.render.resolution_y)
def project(p,k):
    def put(o,wh):
        s.render.resolution_x,s.render.resolution_y=wh
        q=world_to_camera_view(s,o,Vector(p));return [round(q.x*wh[0],2),round((1-q.y)*wh[1],2)]
    q=put(C[k],(560,700) if k==2 else (512,512));s.render.resolution_x,s.render.resolution_y=frame0;return q
def measure(Q):
    jaw=Q[ch_ix[np.argmin(Q[ch_ix,2])]]
    pz=Q[sk][np.argmin(Q[sk,2])]
    al=Q[sk];hh=al[(np.abs(al[:,0]-.001)<.014)&(al[:,2]>1.650)&(al[:,2]<1.692)]
    no=hh[np.argmin(hh[:,1])]
    A=Q[(np.abs(Q[:,0]-.001)<.014)&(Q[:,1]<-.057)&(Q[:,2]>1.586)&(Q[:,2]<1.626)]
    side=np.array([project(p,1) for p in A])
    # Record an actual stable foreground point from real skull, not neck/paint, near each reference y row.
    rail={str(g0):round(float(np.min(side[np.abs(side[:,1]-g0)<1.8,0])),2) if np.any(np.abs(side[:,1]-g0)<1.8) else None for g0 in [378,386,393,399,405]}
    return {'fixed_anterior_chin':{l:project(Q[fixed_chin],k) for k,l in enumerate(['front','side','portrait'])},
            'visible_rail_proxy':rail,'lowest_anterior_chin_yaw_portrait':project(jaw,2),'lowest_skull_front':project(pz,0),'sagittal_nose_side':project(no,1)}
old=measure(v)
# Move the forward protruding side-profile chin up and slightly inward; carry its soft tissue with it.
# Leave the lower submental turn a little farther back for an anatomically continuous frontal chin silhouette.
d=np.zeros_like(v);X=x-.001;around=g(X,0,.035)
tip=sm(-.062,-.081,y)*g(z,1.604,.016)*around
junction=sm(.011,-.056,y)*g(z,1.613,.014)*g(abs(X),.049,.025)
posterior=g(y,-.065,.0075)*g(z,1.596,.008)*g(X,0,.032)
d[:,2]+=strength*(tip*.0070+junction*.0019-posterior*.0027)
d[:,1]+=strength*(tip*.0027+junction*.0022)
d[:,0]+=strength*np.sign(X)*.0011*junction*g(z,1.607,.011)
# Preserve exactly the positions of the reference ear anatomy and main expression groups above the chin.
if balanced:
 tip=sm(-.064,-.081,y)*g(z,1.5938,.0079)*around
 junction=sm(.010,-.057,y)*g(z,1.608,.012)*g(abs(X),.048,.016)*sm(.018,.038,abs(X))
 d[:,2]=strength*(tip*.0063+junction*.00105-posterior*.00130)
 d[:,1]=strength*(tip*.00110+junction*.00115)
 d[:,0]=strength*(np.sign(X)*.00065*junction+.00105*tip*g(X,.001,.027))
 nose_trim=.00068
else:nose_trim=.0010
noseN=g(X,0,.009)*sm(-.104,-.126,y)*g(z,1.670,.009)
d[:,1]+=strength*nose_trim*noseN
if rail:
 Q=v+d
 qx,qy,qz=Q.T
 # Hold the *visible* side-profile chin pad at Goal's protrusion, but soften the undercut toward the rear from row 405.
 sagittal=g(qx,.002,.024)*sm(-.051,-.094,qy)
 d[:,1]+=(-.0063*g(qz,1.6026,.00355)+.0031*g(qz,1.5961,.00225))*sagittal
 d[:,2]-=.00195*g(qx,.005,.023)*g(qy,-.068,.0064)*g(qz,1.5968,.0062)
 d[:,2]+=.00123*noseN
if shelf:
 Q=v+d
 sx,sy,sz=Q.T
 # Actual matte contour retains the chin prominence through y402, then transitions to the neck.
 # Restore that local caudal thickness without lowering the measured anterior landmark at y≈401.
 ink=sm(-.089,-.107,sy)*g(sz,1.6044,.0057)*g(sx,.002,.035)*as_sk
 d[:,2]-=.0046*ink
 lower=sz-.0046*ink
 floor=1.59635+.00064*g(sy,-.109,.023)
 lift=.00092*np.logaddexp(0,(floor-lower)/.00092)
 chin_gate=sm(-.063,-.084,sy)*g(sx,.002,.056)*sm(1.578,1.592,sz)*as_sk
 d[:,2]+=np.minimum(.0054,lift)*chin_gate
if corner:
 Q=v+d
 qx,qy,qz=Q.T
 # Retain the physical anterior chin shelf for its last 3–4 projected rows.
 # Do not lower the anatomically separate rear pad at the manually traced portrait landmark.
 wq=sm(-.092,-.105,qy)*g(qx,.002,.033)*g(qz,1.6004,.0030)*as_sk
 proposed=qz-.00285*wq
 d[:,2]=proposed-z+np.minimum(.00275,.00059*np.logaddexp(0,(1.5967-proposed)/.00059))*wq
 d[:,1]+=.0074*g(qy,-.0755,.0100)*g(qz,1.5959,.0020)*g(qx,.003,.049)*sm(1.6002,1.5965,qz)*as_sk
apply(f,d)
q=base(f); ax,ay,az=q.T
image_uv(f,'RW | frontal glaze',np.column_stack((.5+(ax-.001)/.322,.5+(az-1.6984)/.322)))
image_uv(f,'RW | lateral glaze',np.column_stack((.5+(ay+.015)/.322,.5+(az-1.690)/.322)))
now=measure(q)
report={'before':old,'after':now,'reference':{'front_lowest_skull_proxy_y':424,'portrait_hand_trace_chin_xy':[271,372],'owner_profile_rail_px':{'378':103,'386':102,'393':108,'399':123,'405':176},'metric_scope':'mixed orthographic/camera gauges, not a global fit percentage.'},'sculpt':modstats(d),'fixed_chin_original_vertex':int(fixed_chin),'camera_did_not_move':True,'strength':strength,'balanced':balanced,'sagittal_rail_guard':rail,'shelf_cut':shelf,'last_undercut_rows':corner}
finish(root,lab,report,'Kane-R3-Head-Front.png')
