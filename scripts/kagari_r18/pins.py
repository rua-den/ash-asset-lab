from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
import bpy,numpy as np
hood=bpy.data.objects['K_Hood'].data
soup=[p.vertices[:] for p in hood.polygons if p.material_index==0]
tree=BVHTree.FromPolygons([v.co*1000. for v in hood.vertices],soup)
pinv={i for p in hood.polygons if p.material_index==2 for i in p.vertices}
for s in (1,-1):
 pts=[v.co*1000. for v in hood.vertices if v.index in pinv and s*v.co.x>0]
 Q=[]
 for v in pts:
  pt,n,idx,dist=tree.find_nearest(v)
  Q.append((v-pt).dot(n))
 print(s,'Boss signed quantiles 0/10/25/50/75/90/100% signed relative to outer weave: ',np.quantile(Q,[0,.1,.25,.5,.75,.9,1]))
 for v in pts[::100]:
  pt,n,idx,dist=tree.find_nearest(v)
  print('at',list(map(round,v)),round((v-pt).dot(n),2),[round(t,2)for t in n])
