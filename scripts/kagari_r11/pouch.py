"""Kagari R11 pouch fit C1. Replay via actual Blender MCP on exact G10f import.
G10f SHA 6d8045c5cfb7900d9905ef937200f7a0f6d5eab6deb4003f0764f62355052070.
Pouch only, same triangles, materials, UV, two existing joints and action channels.
"""
import bpy
import numpy as np
assert not bpy.app.background and bpy.types.blendermcp_server.running
o=bpy.data.objects['K_Pouch']
arm=bpy.data.objects['Armature']
assert len(arm.data.bones)==65 and len(arm.animation_data.nla_tracks)==53
assert len(o.data.vertices)==382 and len(o.data.polygons)==297 and len(o.data.materials) in (2,5)
ng=[g.name for g in o.vertex_groups]
assert {ng[k.group] for v in o.data.vertices for k in v.groups}=={'pelvis','thigh_l'}
P=np.asarray([v.co[:]for v in o.data.vertices]);z=P[:,2]
wc=np.asarray([sum(k.weight for k in v.groups if ng[k.group]=='thigh_l')for v in o.data.vertices])
center=np.array([.171,-.101,1.027]);N=np.array([.905,-.425]);T=np.array([.425,.905])
normal=(P[:,:2]-center[:2])@N
across=(P[:,:2]-center[:2])@T
def S(a,b,x):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)
f=S(1.091,1.046,z)
lower=S(1.043,.940,z)
L=.44*f+.56*lower
dn,dt,dz,scN,scT,scZ,theta,sway,lip,skew,a,b,c=(-0.01854,0.01499,0.02316,0.47,0.88262,0.90801,0.21095,20.72952,-0.16,11.72977,0.80206,0.0596,2.08543)
n=normal*scN;t=across*scT
cs=np.cos(theta);ss=np.sin(theta)
nx=n*cs-t*ss-normal;tx=n*ss+t*cs-across
p=P.copy()
p[:,:2]+=(nx*f+dn*f+.001*sway*lower)[:,None]*N+(tx*f+dt*f+.001*skew*lower)[:,None]*T
p[:,2]+=dz*f+(z-center[2])*(scZ-1)*f + np.abs(across)*lip*lower
w=np.clip(wc*a+b*L+c*normal*f,0.,1.)

# Transport existing custom split normals through the smooth coordinate field.
qR,qN,wT=(0.1875,0.04135,-1.13223)
p[:,:2]+=(qR*f*(z-center[2]))[:,None]*T+(qN*f*(z-center[2]))[:,None]*N
w=np.clip(w+wT*f*across,0,1)
mesh=o.data
corners=np.asarray([n.vector[:] for n in mesh.corner_normals])
loop_verts=np.asarray([q.vertex_index for q in mesh.loops])
def coords(Q):
  Z=Q[:,2];F=S(1.091,1.046,Z); Lw=S(1.043,.940,Z)
  nor=(Q[:,:2]-center[:2])@N;Tg=(Q[:,:2]-center[:2])@T
  O=Q.copy()
  Dx=nor*scN*cs-Tg*scT*ss-nor; Dy=nor*scN*ss+Tg*scT*cs-Tg
  O[:,:2]+=(Dx*F+dn*F+.001*sway*Lw+qN*F*(Z-center[2]))[:,None]*N+(Dy*F+dt*F+.001*skew*Lw+qR*F*(Z-center[2]))[:,None]*T
  O[:,2]+=dz*F+(Z-center[2])*(scZ-1)*F+np.abs(Tg)*lip*Lw
  return O
J=np.stack([(coords(P+q)-coords(P-q))/(2.e-5) for q in np.eye(3)*1.e-5],axis=-1)
assert np.min(np.linalg.det(J))>.20
N2=np.einsum('pji,pj->pi',np.linalg.inv(J)[loop_verts],corners)
N2/=np.linalg.norm(N2,axis=1)[:,None]

gp=o.vertex_groups['pelvis'];gt=o.vertex_groups['thigh_l']
for v,pp,wi,old in zip(o.data.vertices,p,w,wc):
 v.co=pp.tolist()
 if abs(wi-old)>1e-7:
  for group,amt in ((gp,1.-wi),(gt,wi)):
   if amt>1e-7:group.add([v.index],float(amt),'REPLACE')
   elif any(q.group==group.index for q in v.groups):group.remove([v.index])
o.data.normals_split_custom_set(N2.tolist())
o.data.update()
bpy.context.view_layer.update()
print('R11 fit: max normalized weight change:',float(np.max(abs(w-wc))),'; peak vertex offset metres:',float(np.max(np.linalg.norm(P-p,axis=1))),'; attachment anchors fixed',int(sum(z>=1.091)))
