"""Blender Python: examine exact Lab hilt triangles vs sampled Godot *skinned* glove triangles.
Not a real-world grasp simulation. Low distances prove local mesh contact only."""
import json, math, sys, struct
from pathlib import Path
from hashlib import sha256
import numpy as np
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
frames,prop,out=map(Path,args)
data=json.loads(frames.read_text())
b=prop.read_bytes()
if sha256(b).hexdigest()!="7c25b2dcba0d4a05b9c272632dd8435b5f258e96625e8397f5666bce0ac71bc8":
    raise ValueError("Expected the exact Lab V5/E binary")
n=struct.unpack_from('<I',b,12)[0]; m=json.loads(b[20:20+n]); raw=b[28+n:]
def arr(k,width):
    s=m['accessors'][k]; v=m['bufferViews'][s['bufferView']]
    offset=v.get('byteOffset',0)+s.get('byteOffset',0)
    return np.frombuffer(raw,offset=offset,count=s['count']*width,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[s['componentType']]).reshape(-1,width)
registered={}
axis=np.array([-1.36256,-.0494988,0]); length=float(np.linalg.norm(axis))
axis/=length
edge=np.array([-axis[1],axis[0],0]); pmat=np.vstack((edge,axis,np.cross(edge,axis))).T
for node_ix in m['scenes'][m.get('scene',0)]['nodes']:
    node=m['nodes'][node_ix]
    side='r' if node['name'].startswith('Ember') else 'l'
    points=[];faces=[];core=[]; unit=(.55 if side=='r' else .50)/length
    for child_ix in node['children']:
        child=m['nodes'][child_ix]; name=child['name'].lower()
        if "indigo soft grip core" not in name and "leather / " not in name:continue
        for primitive in m['meshes'][child['mesh']]['primitives']:
            a=arr(primitive['attributes']['POSITION'],3)@pmat*unit
            f=arr(primitive['indices'],1).reshape(-1,3).astype(np.int32)
            if "indigo soft grip core" in name:
                core.extend(a.tolist())
            faces.extend((f+len(points)).tolist()); points.extend(a.tolist())
    polygon=np.asarray(points,dtype=float)
    core=np.asarray(core,dtype=float)
    skin=BVHTree.FromPolygons(points,faces,all_triangles=True)
    registered[side]=(polygon,skin,core)
report={}
for frame, hands in data.items():
    report[frame]={}
    for side,g in hands.items():
        points, hilt_tree, core=registered[side]
        verts=g['points']; faces=g['faces']
        glove_tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
        # Center wrapped sleeve: exclude end-normals and measure all azimuths.
        med=float(np.median(core[:,1]))
        candidates=points[np.abs(points[:,1]-med)<.028,:]
        distances=np.array([glove_tree.find_nearest(v)[3] for v in candidates])
        # Each sector should be close enough only where a finger/palm covers the sleeve.
        octant=(np.arctan2(candidates[:,2],candidates[:,0])+np.pi)/(2*np.pi)*8
        octant=octant.astype(int)%8
        coverage=[float(np.mean(distances[octant==i]<.003)) if np.any(octant==i) else None for i in range(8)]
        cuts=hilt_tree.overlap(glove_tree)
        mids={k: np.array(v) for k,v in g['finger_markers'].items()}
        across=mids['index_01']-mids['pinky_01']; across/=np.linalg.norm(across)
        report[frame][side]={
            "glove_vertices":len(verts),"hilt_sample_vertices":len(candidates),
            "surface_dist_nearest_mm":1000*float(distances.min()),
            "surface_dist_median_mm":1000*float(np.median(distances)),
            "surface_dist_p90_mm":1000*float(np.quantile(distances,.9)),
            "hilt_mid_coverage_within_3mm":float(np.mean(distances<.003)),
            "near_3mm_per_octant":coverage,
            "physical_surface_intersections":len(cuts),
            "proximal_index_to_pinky_handle_axis_cos":float(np.dot(across,np.array([0,1,0]))),
        }
out.write_text(json.dumps(report,indent=2)+'\n')
for frame in report:
 print(frame,[(s,round(r['surface_dist_median_mm'],2),round(r['surface_dist_p90_mm'],2),round(r['hilt_mid_coverage_within_3mm'],2),r['physical_surface_intersections']) for s,r in report[frame].items()])
