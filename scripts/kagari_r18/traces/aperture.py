import bpy
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
import bpy,numpy as np,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=bpy.context.scene.objects
sel=('Superhero_Female','Eyes','Eyebrows','K_Hair','K_Hood')
name={o:i for i,o in enumerate(sel)}
def tree(n):
 o=O[n];return BVHTree.FromPolygons([v.co*1000. for v in o.data.vertices],[x.vertices[:] for x in o.data.polygons])
ts=[tree(n) for n in sel];out={}
for d in (0,-39,39):
 t=math.radians(d)
 ray=Vector((math.sin(t),-math.cos(t),0))
 screen=Vector((math.cos(t),math.sin(t),0))
 for side in (-1,1):
  h=[]
  for di in np.linspace(-17,17,69):
   for dz in np.linspace(-11,11,45):
    start=Vector((side*32.09,-72.76,1656.28))+screen*di+Vector((0,0,dz))+ray*250.
    hits=[(p[3],i) for i,T in enumerate(ts) if (p:=T.ray_cast(start,-ray,330))[0] is not None]
    if hits and min(hits)[1]==name['Eyes']:
     h.append((di,dz))
  ky=f"{d}/{side:+}"
  out[ky]={'visible_eye_area_mm2':len(h)*.25,'visible_pupil_height_proxy_mm':float(np.ptp([z for x,z in h if abs(x)<4])) if any(abs(x)<4 for x,z in h) else 0}
  print(ky,out[ky])
Path(Path.cwd()/(bpy.context.scene.name+'.aperture.json')).write_text(json.dumps(out,indent=2)+'\n')
