"""Localized costume sculpt; uses real skinned comparison-pose coordinates, then transports edits to rest."""
import bpy,sys,numpy as np,hashlib
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);label=argv[1];amt=float(argv[2]) if len(argv)>2 else 1.; mode=argv[3] if len(argv)>3 else ''; wings=mode in ('wings','sealwing');strict=mode in ('seal','sealwing','distal','sealfair','distalfair');guard=mode in ('guard','wings') or strict; fair=mode in ('sealfair','distalfair')
sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
from goal_pose import pose_to_goal
assert bpy.context.scene.get('Rework milestone')=='GoalCanon'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='27c78cb607e978d1d09e1ef0062c31892dae73cff665f4a8a654dae765731071'
s=bpy.context.scene;r=bpy.data.objects['Armature'];ad=r.animation_data
state={'frame':s.frame_current,'subframe':s.frame_subframe,'helmet':r['Helmet'],'rest':r.data.pose_position,'action':ad.action,'slot':ad.action_slot,'nla':ad.use_nla,'tracks':[(t,t.mute,t.is_solo) for t in ad.nla_tracks],'bones':[(p,p.rotation_mode,p.matrix_basis.copy()) for p in r.pose.bones]}
r['Helmet']=0;r.data.pose_position='POSE';s.frame_set(2);pose_to_goal(r)
evdeps=bpy.context.evaluated_depsgraph_get();start={}
for o in s.objects:
 if o.type=='MESH' and o.name[:2] in ('07','08','09','10'):
  e=o.evaluated_get(evdeps);me=e.to_mesh();assert len(me.vertices)==len(o.data.vertices)
  pv=getcoords(me.vertices);mat=np.asarray(e.matrix_world,dtype=float);Q=pv@mat[:3,:3].T+mat[:3,3]
  J=np.zeros((len(Q),3,3),dtype=float)
  for j,vg in enumerate(o.vertex_groups):
   if r.pose.bones.get(vg.name) is None:continue
   pw=r.pose.bones[vg.name].matrix@r.data.bones[vg.name].matrix_local.inverted();R=np.asarray(pw,dtype=float)[:3,:3]
   for v in o.data.vertices:
    for g0 in v.groups:
     if g0.group==j:
      J[v.index]+=g0.weight*R
      break
  if np.min(np.abs(np.linalg.det(J)))<.05:raise ValueError(o.name+' nearly singular skin basis')
  start[o.name]=(o,Q,J,mat[:3,:3]);e.to_mesh_clear()
fixed_pose={}
safe=np.load(root/'work/armor-pose-clearance-field.npz') if guard else None
if strict:safe=np.load(root/'work/armor-pose-clearance-field-sealed.npz')
for k,(o,Q,J,world) in start.items():
 x,y,z=Q.T;ax=np.abs(x);sg=np.sign(x);kind=k[:2];d=np.zeros_like(Q)
 if kind=='07':
  # Keep the contact patch under the neck. Raise the high wing separately while slimming the drooping lower stack.
  outer=sm(.120,.228,ax)
  top=sm(1.400,1.541,z)
  flange=sm(.185,.331,ax)*g(z,1.516,.044)
  lower=outer*sm(1.467,1.306,z)
  d[:,2]+=top*outer*.024+flange*.005+lower*.023
  d[:,0]+=sg*(flange*.027-lower*.014)
  # Goal side's rear edge is much flatter. Tuck only the back half, not the chest/scarf opening or decorative crest.
  posterior=outer*sm(.078,.175,y)
  d[:,1]-=(.036+.006*g(z,1.458,.047))*posterior
  d[:,0]-=sg*.0045*posterior*sm(1.439,1.352,z)
  d[:,1]+=.0043*flange*sm(.081,-.010,y)
  if wings:
   # Outboard crown only: taper from the old shoulder's center, not at the cervical attachments.
   ridge=sm(.242,.359,ax)*g(z,1.506,.056)
   d[:,2]+=.040*ridge
   d[:,0]+=sg*(.009+.007*(x>0))*ridge
   d[:,1]-=.0065*ridge*sm(.095,.160,y)
 elif kind=='08':
  support=sm(.072,.140,y)*sm(.140,.208,ax)
  d[:,1]-=.0138*support
  d[:,2]+=.0042*sm(1.294,1.375,z)*sm(.162,.200,ax)
 elif kind=='09':
  posterior=sm(.076,.172,y)
  d[:,1]-=.0215*posterior
  d[:,0]-=sg*.006*posterior*sm(.279,.353,ax)
  d[:,2]+=.0031*posterior
 else:
  # Refine the long forearm sides and elbow transition without moving or tightening the wrist seam.
  from_wrist=sm(.991,1.052,z);back=sm(.064,.128,y)
  d[:,1]-=.0204*back*from_wrist
  d[:,0]+=sg*.0107*sm(.283,.380,ax)*g(z,1.117,.071)*from_wrist
  # A gradual taper only, no new projection or shoulder/hand pivot changes.
  d[:,0]-=sg*.0027*sm(.300,.368,ax)*sm(1.094,1.033,z)*from_wrist
 d*=amt
 allowed=None
 if guard:
  # Not all neutral-stance freedom is safe. Lock faces reached by an animated cross-part intersection and limit
  # outer-shell displacement by the minimum actual clearance sampled in the original library.
  dlen=np.linalg.norm(d,axis=1);proximity=safe[k];fixed=safe[k+'#contact_polygons']
  assert len(proximity)==len(d)
  wgt=np.clip((proximity-(.012 if strict else .009))/(dlen*(1.65 if strict else 1.30)+.002),0.,1.)
  wgt[fixed]=0
  # Respect coincident duplicate shells (trim and solid); smooth the allowed transition downward only.
  clusters={}
  for i,c in enumerate(Q):clusters.setdefault(tuple(np.round(c,5)),[]).append(i)
  for cc in clusters.values():wgt[cc]=float(np.min(wgt[cc]))
  n0=np.arange(len(Q),dtype='i4');x0=[];y0=[]
  for e in o.data.edges:x0.append(e.vertices[0]);y0.append(e.vertices[1])
  n1=np.r_[n0,np.array(x0),np.array(y0)];n2=np.r_[n0,np.array(y0),np.array(x0)]
  sz=np.bincount(n1,minlength=len(Q))
  for i in range(2):
   t=np.bincount(n1,weights=wgt[n2],minlength=len(Q))/np.maximum(sz,1)
   wgt=np.minimum(wgt,t*1.055)
  for cc in clusters.values():wgt[cc]=float(np.min(wgt[cc]))
  if kind=='08' or (mode in ('distal','distalfair') and kind!='10'):wgt[:]=0. # deliberate retention: primary rerebrace draft collided with breastplate
  if fair:
   # Control the curvature along actual welded edges, not just the amount slider at individual pins.
   # A max step equal to 18% of each edge length avoids dents and broken highlights at trim.
   de=np.r_[np.asarray(x0),np.asarray(y0)]
   df=np.r_[np.asarray(y0),np.asarray(x0)]
   ell=np.linalg.norm(Q[de]-Q[df],axis=1)
   lim=ell*(.15 if kind=='07' else .23)
   D=wgt*dlen
   for step in range(40):
    before=D.copy()
    # Iterated connected erosion is monotone and holds original locks exactly.
    np.minimum.at(D,de,before[df]+lim)
    for cc in clusters.values():D[cc]=float(np.min(D[cc]))
    if np.max(before-D)<1.0e-7:break
   wgt=np.divide(D,np.maximum(dlen,1e-9))
   # Low-frequency weighted mean cannot violate the existing hard clearance envelope. Trim duplicates are kept together.
   wd=np.r_[np.ones(len(Q)),np.exp(-ell/.011)]
   divisor=np.bincount(n1,weights=wd,minlength=len(Q))
   for _ in range(6):
    U=np.bincount(n1,weights=wd*wgt[n2],minlength=len(Q))/np.maximum(divisor,1e-6)
    wgt=np.minimum(wgt,.30*wgt+.70*U)
    for cc in clusters.values():wgt[cc]=float(np.min(wgt[cc]))
   if np.any(wgt[fixed]):raise ValueError('Feathering disturbed protected point')
  d*=wgt[:,None];allowed={'contact_locked_vertices':int(fixed.sum()),'total_guarded_lt_0.7':int((wgt<.7).sum()),'outer_vertices_gt_0.7':int((wgt>.7).sum()),'edge_fairing':fair}
 # Rest carries geometry, the applied displacement is not part of an animation or an extra modifier.
 rd=np.linalg.solve(J,(d@np.linalg.inv(world).T)[:,:,None])[:,:,0]
 apply(o,rd)
 fixed_pose[k]={'rest_delta':modstats(rd),'neutral_pose_requested':modstats(d),'axial_extent_mm':np.round(np.max(abs(d),axis=0)*1000,2).tolist(),'pose_derived_clearance':allowed}
# Restore exact authored activity and editor opening state, not just Action names.
r.data.pose_position=state['rest'];r['Helmet']=state['helmet'];ad.action=state['action']
if state['slot'] is not None:ad.action_slot=state['slot']
ad.use_nla=state['nla']
for tr,mute,solo in state['tracks']:tr.mute=mute;tr.is_solo=solo
for b,mode,mat in state['bones']:b.rotation_mode=mode;b.matrix_basis=mat
s.frame_set(state['frame'],subframe=state['subframe'])
assert ad.action==state['action'] and ad.use_nla==state['nla'] and all(t.mute==m and t.is_solo==q for t,m,q in state['tracks'])
finish(root,label,{'source':'GoalCanon verified head/scarf/main rig', 'scope':'Only real spaulders/rerebrace/couters/vambraces; all original mesh indices, weights and keyframes kept. No Gauntlet or wrist pivot changes.', 'fixture':'Original Goal Stance Refined, identical camera origins and captured neutral trajectory.', 'amount':amt,'guarded':guard,'outer_crown_only_variant':wings,'mode':mode,'deltas':fixed_pose},'Kane-R3-Head-Front.png')
