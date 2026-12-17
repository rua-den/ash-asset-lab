"""Optional R10 sprint root study. Apply after material or on exact R9g.
Only existing V12_FastCurtain displacement coordinates are reshaped.
"""
import bpy
from mathutils import Vector
from math import exp
assert not bpy.app.background and bpy.types.blendermcp_server.running
C=bpy.data.objects['K_Cape_R2_Seamed'];K=C.data.shape_keys.key_blocks
assert len(C.data.vertices)==1548 and len(C.data.polygons)==2940
assert [k.name for k in K][1:]==['AirLoad','LongLagPos','LongLagNeg','CurlPos','CurlNeg','BrakeLift','V12_UpperGuard','V12_ReachingGuard','V12_FastCurtain']
def S(a,b,u):
 t=max(0.,min(1.,(u-a)/(b-a)));return t*t*(3-2*t)
def G(a,c,w):return exp(-((a-c)/w)**2)
target=K['V12_FastCurtain']
for i,p in enumerate(target.data):
 row,col=divmod(i,43)
 d=row/30.
 if row<3 or d>=.684:continue
 u=(col-21)/21.
 # Asymmetric early-turn gathering: keep top stitchline anchored, bring
 # outward relief onto the load-bearing midsection rather than just the tip.
 a=S(.067,.255,d)*(1-S(.43,.684,d))
 b=S(.075,.295,d)*(1-S(.445,.679,d))
 dz=(.048*G(u,-.61,.41)-0.108*G(u,.76,.45)-.011*G(u,.20,.54))*a
 dy=(.023+0.057*G(u,.76,.52)+.012*G(u,-.38,.33))*b
 dx=(.012*u+.014*G(u,.77,.43))*a
 # Rest mesh is supine relative to the sprint cloth. Solve sagittal
 # basis approximation for the upper weighted rows, then transition
 # to the nominal lower-sheet rotation with already existing skinning.
 f=S(.10,.394,d)
 zz=.735*(1-f)+.386*f;cc=(1-zz*zz)**.5
 # Far shoulder’s tightly folded return is kept in its original shape
 # through the critical r8–10 band; near side is allowed to unfurl.
 gain=S(-.695,-.405,u)
 gain+=(1.-gain)*S(.386,.52,d)
 p.co+=Vector((dx,cc*dy+zz*dz,-zz*dy+cc*dz))*(gain/.94)
C.data.update()
bpy.context.view_layer.update()
print('R10 sprint-root study: target V12_FastCurtain only, rows 3–20, S3b far-seam lock')
