"""Kagari R8, sprint-only sail reshaping. Replay once through live Blender MCP on exact R7 epsilon import.
Source SHA256 453f1558ddc01cd5b746fa4011a867ff93f7b45d6dfe141a5f9ba84b8f425672.
Only V12_FastCurtain coordinates are edited. Effect is gated by existing weight animation.
"""
import bpy
from math import exp,sin,pi
from mathutils import Vector
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
c=bpy.data.objects['K_Cape_R2_Seamed']
keys=c.data.shape_keys.key_blocks
assert [k.name for k in keys][1:]==['AirLoad','LongLagPos','LongLagNeg','CurlPos','CurlNeg','BrakeLift','V12_UpperGuard','V12_ReachingGuard','V12_FastCurtain']
assert len(c.data.vertices)==1548 and len(c.data.polygons)==2940
assert abs(keys[0].data[1311].co.y-.4707)<.00010
assert abs((keys['V12_FastCurtain'].data[1311].co-keys[0].data[1311].co).z+.2321)<.0001
def smo(lo,hi,x):
 t=max(0.,min(1.,(x-lo)/(hi-lo)))
 return t*t*(3.-2.*t)
def g(x,center,span):return exp(-((x-center)/span)**2)
key=keys['V12_FastCurtain']

# True turned-back binding. Float its five inset rows along the deformed cross-
# section, rather than sliding a thin original ribbon on the new hem tangent.
# Draw a representative sprint basis from the already existing joint pose
# weights; this does not select a clip or read/write any action or current value.
approach=(.94,.265,.265,.19,.19,0.,0.,0.,.94)
def rest_rolled(i):
 p=keys[0].data[i].co.copy()
 for kb,w in zip(keys[1:],approach):
  if w:p+=(kb.data[i].co-keys[0].data[i].co)*w
 return p
orig=[rest_rolled(i)for i in range(27*43,36*43)]
def meta(q,col):
 f=3*43+col
 a=q[3*43+min(42,col+1)]-q[3*43+max(0,col-1)]
 b=q[f]-q[f-2*43]
 a.normalize()
 b-=a*b.dot(a);b.normalize()
 return a,b,b.cross(a).normalized()

mz=0.
for i,pt in enumerate(key.data):
 row,col=divmod(i,43)
 d=min(30,row)/30.
 u=(col-21)/21.
 # Preserve yoke; open the cloth gradually off the shoulder.
 s=smo(.22,.57,d)
 if not s: continue
 # Long, rounded unequal lobes. Each ridge has a soft onset and curls
 # into the original hem without adding length to the resting cape.
 alpha=.06*sin(4.3*d+.45)
 p=g(u,-.59+alpha,.37)
 q=g(u,.47-alpha*.47,.29)
 r=g(u,-.04-.12*d,.24)
 crest=(.123*p+.147*q+.070*r)
 bloom=.11*g(d,.43,.19)*(smo(.22,.42,d))
 dz=s*(.069+crest-.051*g(u,-.24,.18)-.093*g(u,.22,.19)-.144*u*(.97-.29*smo(.78,1.,d))) + bloom*(.35+.48*p+.34*q) + .093*s*g(d,.93,.23)*q + .064*s*g(d,.68,.23)*r
 dy=s*(.038-.025*p+.044*q+.027*r)-.050*s*g(d,.91,.19)*(p+q)+.034*g(d,.39,.17)*s + .034*s*u
 dx=-.053*s*u+.023*s*g(u,-.17,.31)
 turn=smo(.57,1.,d)
 dz=(1-turn)*dz+turn*(.112-.040*u)
 dy=(1-turn)*dy+turn*(.049+.025*u)
 # Preserve round edge thickness by moving all inset hem rows together.
 # Local basis is the inverse sagittal rotation of the weighted sprint sheet,
 # not a global Z lift applied to its unposed axis.
 delta=Vector((dx,.923*dy+.386*dz,-.386*dy+.923*dz))/.94
 pt.co+=delta
 mz=max(mz,delta.length)

sculpted=[rest_rolled(i)for i in range(27*43,36*43)]
edge=30*43
for col in range(43):
 ox,oy,oz=meta(orig,col)
 nx,ny,nz=meta(sculpted,col)
 i=edge+col
 for row in range(31,36):
  idx=row*43+col
  d=orig[idx-27*43]-orig[i-27*43]
  improved=nx*(d.dot(ox))+ny*(d.dot(oy))+nz*(d.dot(oz))
  key.data[idx].co+=(improved-d)/.94

c.data.update()
bpy.context.view_layer.update()
print('R8 sail: only V12_FastCurtain affected; max displacement',round(mz,5))
