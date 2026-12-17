import bpy,sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);label=args[1];sys.path.insert(0,str(Path(__file__).resolve().parent));from common import base
trees=[]
for i in ['16','17','18','20']:
 ob=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(i+' '))
 t=BVHTree.FromPolygons([Vector(x) for x in base(ob)],[list(p.vertices) for p in ob.data.polygons]);trees.append((ob.name,t))
data=[]
for py in [70,125,179,230,285,340]:
 for px in [155,200,220,240,256,275,295,318,359]:
  org=Vector((.001+(256-px)*.322/512,1.,1.6984+(256-py)*.322/512));dire=Vector((0,-1,0));hits=[]
  for name,t in trees:
   hit=t.ray_cast(org,dire,2.)
   if hit[0] is not None:hits.append((hit[3],name))
  if hits:data.append([px,py,min(hits)[1]])
bad=[v for v in data if v[2].startswith('16 ')];result={'camera':'rear', 'sample_grid':'fixed 9 by 6, inside original posterior hair mass; not entire mesh','surface_hits':len(data),'skin_hits':len(bad),'skin_xyz_px':bad}
print(result);(root/'work'/('rear-rays-'+label+'.json')).write_text(json.dumps(result,indent=2))
