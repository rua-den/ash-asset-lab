"""R19 F: constrained live Blender MCP refinement of the nasal silhouette.

Reduce the two forward alar/sill peaks while keeping the central tip and
the bottom of the bridge connected. Move no oral, eyelid, or inner eye rows.
"""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background

def s(a,b,v):
 k=np.clip((v-a)/(b-a),0.,1.);return k*k*(3.-2.*k)
def g(x,w):
 return np.exp(-(x/w)**2)

o=bpy.context.scene.objects['Superhero_Female']
m=o.data
assert m.materials[0].name=='KGR_R18_HandsAndFace'
p=np.asarray([tuple(v.co*1000.) for v in m.vertices]);F=np.asarray([f.vertices[:] for f in m.polygons])
assert (len(p),len(F))==(5893,10470)

def shape(q,a):
 x,d,z=q.T;r=np.abs(x)
 mask=s(1608.5,1617.9,z)*s(1642.2,1634.1,z)*s(-84.0,-97.2,d)*s(22.,16.2,r)
 prism=s(-95.3,-103.45,d)*g(r-10.2,5.7)*g(z-1620.1,6.2)
 roundtip=g(r-2.7,5.3)*g(z-1623.7,6.4)
 center=g(r,4.6)*g(z-1618.1,4.9)
 dz=.23*prism+.10*roundtip+.11*center
 dy=3.32*prism-.76*roundtip-.33*center
 return a*np.column_stack((np.zeros(len(q)),dy,dz))*mask[:,None]

c=(p[:,2]>=1603.)&(p[:,2]<=1644.)&(p[:,1]<-73.)&(abs(p[:,0])<=28.)
local=np.flatnonzero(c[F].any(axis=1))
tags=[frozenset(tuple(np.rint(p[j]*10000).astype(int)) for j in F[i])for i in local]
def overlap(q):
 T=BVHTree.FromPolygons([Vector(v) for v in q], F[local].tolist(), all_triangles=True)
 return {(int(local[i]),int(local[j])) for i,j in T.overlap(T) if i<j and not tags[i]&tags[j]}
origin=overlap(p)
for alpha in (1.,.83,.69,.51,.38):
 delta=shape(p,alpha);out=p+delta
 after=overlap(out)
 if after<=origin:
  break
else:
 raise RuntimeError('No stable nasal contour, no change applied')
start=p[F];end=out[F]
cross=np.cross(start[:,1]-start[:,0],start[:,2]-start[:,0])
cross_new=np.cross(end[:,1]-end[:,0],end[:,2]-end[:,0])
valid=np.linalg.norm(cross,axis=1)>1.e-8
assert np.all((cross[valid]*cross_new[valid]).sum(axis=1)>0.)
ix=np.asarray([l.vertex_index for l in m.loops])
N=np.asarray([tuple(v.vector) for v in m.corner_normals])
active=np.linalg.norm(delta[ix],axis=1)>1.e-7
J=np.eye(3)[None,:,:]+np.stack([(shape(p+t,alpha)-shape(p-t,alpha))/.04 for t in np.eye(3)*.02],axis=2)
assert np.linalg.det(J).min()>.50
vec=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(J[ix[active]]),1,2),N[active])
N[active]=vec/np.linalg.norm(vec,axis=1)[:,None]
m.vertices.foreach_set('co',(out/1000.).astype(np.float32).ravel());m.update()
m.normals_split_custom_set(N.tolist());m.update()
bpy.context.view_layer.update()
print('R19 F NOSE',alpha,float(np.linalg.norm(delta,axis=1).max()),int((np.linalg.norm(delta,axis=1)>.001).sum()),len(origin),len(after))
