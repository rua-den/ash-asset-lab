"""Inspection only. Compare fixed triangles and inherited welds on two exact GLBs.

Use a fresh, empty Blender MCP GUI. Call inspect(source, candidate, report)
with absolute paths and no existing report. This leaves both imports visible
in separate instances but never saves an artist's scene or either GLB.
"""
import bpy
import json
import hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree


def inspect(source,candidate,report):
    assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
    scene=bpy.context.scene
    assert not scene.objects and not bpy.data.filepath and not Path(report).exists()
    def sample(path):
        before=set(scene.objects)
        assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(path))
        item,=[o for o in scene.objects if o not in before and o.type=='MESH' and
               o.name.split('.')[0]=='Superhero_Female']
        return [v.co*1000. for v in item.data.vertices],[p.vertices[:] for p in item.data.polygons]
    p0,f0=sample(source)
    p1,f1=sample(candidate)
    source_sha=hashlib.sha256(Path(source).read_bytes()).hexdigest()
    assert source_sha=='cbf58c0e72ea8d59dadc564836b61d65bd3b87cef4dd74fceba3561549f2ab5d'
    assert len(p0)==len(p1)==5893
    assert f0==f1 and len(f0)==10470
    region=[i for i,t in enumerate(f0) if any(1580.<p0[j].z<1605. and p0[j].y< -78.
                                            and abs(p0[j].x)<26. for j in t)]
    triangles=[f0[i] for i in region]
    weld=[{tuple(round(a*10000.) for a in p0[i]) for i in f} for f in triangles]
    def hits(p):
        mesh=BVHTree.FromPolygons(p,triangles,all_triangles=True)
        return {(region[i],region[j]) for i,j in mesh.overlap(mesh) if i<j and not weld[i]&weld[j]}
    a=hits(p0)
    b=hits(p1)
    info={'source':source_sha,'candidate':hashlib.sha256(Path(candidate).read_bytes()).hexdigest(),
          'triangles':len(triangles),'rest_pairs_before':len(a),'rest_pairs_after':len(b),
          'introduced':sorted(b-a),'cleared':sorted(a-b)}
    print('R17_ORAL',info)
    Path(report).write_text(json.dumps(info,indent=2)+'\n')
    assert not b-a
