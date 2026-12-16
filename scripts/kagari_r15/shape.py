"""R15 D contact-guarded ankle/sole and front-buckle coordinate study.
Invoke only through live Blender MCP after R15 leather. R15_BUCKLE=False can
omit the belt intervention. No UV, topology, skin, binding, clip or morph edits.
"""
import bpy,numpy as np
assert not bpy.app.background and bpy.types.blendermcp_server.running
O=bpy.data.objects
BO=O['K_Boots'];BT=O['K_Belt']
assert len(BO.data.vertices)==3750 and len(BT.data.vertices)==1172
do_buckle=globals().get('R15_BUCKLE',True)
def S(z,a,b):
 t=np.clip((z-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)
def g(z,m,w):return np.exp(-((z-m)/w)**2)
def boot(Q):
 p=Q.copy();x,y,z=Q.T;sign=np.where(x>0.,1.,-1.)
 a=x-.1114*sign;b=y-.0774
 r=np.maximum(.012,np.hypot(a,b));nx=a/r;ny=b/r
 th=np.arctan2(a*sign,-b)
 # True ankle-break folds restricted to the clear band between the toe welt
 # and existing girth strap. Never move the welt or shaft binding vertices.
 e=S(z,.090,.101)*S(z,.150,.140)
 d=np.zeros(len(Q))
 for j,(z0,f)in enumerate(((.1084,1.0),(.1265,.91),(.1390,.68))):
  shape=z0+.005*np.sin(th*1.16+.54*j)+.0022*np.sin(th*2.5+.57*j)
  ribbon=(.28+.72*g(th,-.17+.28*j,1.31))*(1.+.084*sign)
  d+=f*ribbon*(.00352*g(z,shape,.0064)-.00143*g(z,shape+.0079,.0043))
 d*=e
 p[:,0]+=nx*d;p[:,1]+=ny*d
 # Shape only the protruding outside toe/heel rubber; z, ground footprint
 # height, leather/welt attachment and the front center toe length stay fixed.
 toe=S(y,-.099,-.151)*S(z,.003,.021)*S(z,.047,.034)*S(np.abs(a),.013,.041)
 heel=S(y,.092,.125)*S(z,.004,.026)*S(z,.048,.037)*S(np.abs(a),.017,.035)
 p[:,0]-=np.sign(a)*((.00372+.00019*sign)*toe+.00291*heel)
 p[:,1]+=.00219*toe-.00148*heel
 return p
def buckle(Q):
 p=Q.copy();x,y,z=Q.T;dx=x-.0049;dz=z-1.0788
 window=S(np.abs(dx),.0379,.028)*S(np.abs(dz),.032,.0263)*S(y,-.108,-.1156)*S(x,.0161,.0069)
 # Preserve the positive-X buckle bar and chamfer: its existing torso edges touch in Pistol_Aim_Down. Broaden only the safe free side.
 p[:,0]+=dx*.122*window
 p[:,2]+=dz*.085*window
 p[:,1]-=.00278*window
 return p
def field(o,warp,mask):
 m=o.data
 p=np.asarray([v.co[:]for v in m.vertices])
 q=warp(p)
 J=np.stack([(warp(p+n)-warp(p-n))/(2.e-5) for n in np.eye(3)*1.e-5],axis=-1)
 q[~mask]=p[~mask];J[~mask]=np.eye(3)
 assert np.min(np.linalg.det(J))>.28
 v=np.array([l.vertex_index for l in m.loops])
 C=np.array([n.vector[: ]for n in m.corner_normals]);z=(np.linalg.norm(q-p,axis=1)>1e-8)
 C[z[v]]=np.einsum('pil,pi->pl',np.linalg.inv(J)[v[z[v]]],C[z[v]])
 C/=np.linalg.norm(C,axis=1)[:,None]
 tri=np.asarray([f.vertices[:]for f in m.polygons])
 h1=p[tri];h2=q[tri]
 w=np.cross(h1[:,1]-h1[:,0],h1[:,2]-h1[:,0]);t=np.cross(h2[:,1]-h2[:,0],h2[:,2]-h2[:,0])
 valid=np.linalg.norm(w,axis=1)>1.e-12
 assert np.all(np.sum(w*t,axis=1)[valid]>0)
 m.vertices.foreach_set('co',q.ravel());m.normals_split_custom_set(C.tolist());m.update()
 print('R15 geometry',o.name,int(sum(z)),float(np.max(np.linalg.norm(q-p,axis=1))),float(np.min(np.linalg.det(J))))
bpy.app.driver_namespace['_r15warps']=(boot,buckle,do_buckle)
field(BO,boot,np.ones(len(BO.data.vertices),dtype=bool))
if do_buckle:
 mask=np.zeros(len(BT.data.vertices),dtype=bool)
 for f in BT.data.polygons:
  if BT.data.materials[f.material_index].name.endswith('_Brass'):mask[list(f.vertices)]=True
 field(BT,buckle,mask)
bpy.context.view_layer.update()
print('R15 D: laced ankle break, rounded rubber outside and optional broader central brass. Existing attachment mesh weights unchanged.')
