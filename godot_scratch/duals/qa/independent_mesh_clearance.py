"""Run with Blender Python: evaluated *Godot* transforms × exact V5/E vertices."""
from pathlib import Path
from hashlib import sha256
import json, math, struct, sys
import numpy as np
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent))
from analyze_motion import closest_segments

args=sys.argv[sys.argv.index("--")+1:]
timeline, glb, output = map(Path,args)
b=glb.read_bytes()
n=struct.unpack_from("<I",b,12)[0]
meta=json.loads(b[20:20+n])
payload=memoryview(b)[28+n:]

def buffer(ix, dtype, dims):
    acc=meta["accessors"][ix]
    view=meta["bufferViews"][acc["bufferView"]]
    start=acc.get("byteOffset",0)+view.get("byteOffset",0)
    return np.frombuffer(payload,dtype=dtype,count=acc["count"]*dims,offset=start).reshape(-1,dims)

def load(m):
    vertices=[]; faces=[]; offset=0
    for p in m["primitives"]:
        a=buffer(p["attributes"]["POSITION"],"<f4",3)
        dtype="<u2" if meta["accessors"][p["indices"]]["componentType"]==5123 else "<u4"
        f=buffer(p["indices"],dtype,1).reshape(-1,3).astype(np.int32)+offset
        vertices.append(a); faces.append(f); offset+=len(a)
    return np.concatenate(vertices),np.concatenate(faces)
APPROVED_ORIGINAL = "7c25b2dcba0d4a05b9c272632dd8435b5f258e96625e8397f5666bce0ac71bc8"
APPROVED_PACKED = "c453ea6640efe04e966530cb41067a6a8c7be6462a488a9fa24d4caafe5c0286"
digest=sha256(b).hexdigest()
if digest==APPROVED_PACKED:
    arrays={side:load(m) for side,m in zip(("r","l"),meta["meshes"])}
elif digest==APPROVED_ORIGINAL:
    # Same rigid normalization as the viewer, without its code or renderer.
    tip=np.array([-1.36256,-.0494988,0],dtype=np.float64)
    up=tip/np.linalg.norm(tip)
    edge=np.array([-up[1],up[0],0])
    basis=np.array([edge,up,np.cross(edge,up)]).T
    arrays={}
    for idx in meta["scenes"][meta.get("scene",0)]["nodes"]:
        root=meta["nodes"][idx]
        side="r" if root["name"].startswith("Ember") else "l"
        vv=[]; ff=[]; offset=0
        for child in root["children"]:
            v,f=load(meta["meshes"][meta["nodes"][child]["mesh"]])
            vv.append(((v@basis)*((.55 if side=="r" else .50)/np.linalg.norm(tip))).astype("<f4"))
            ff.append(f+offset); offset+=len(v)
        arrays[side]=(np.concatenate(vv),np.concatenate(ff))
else:
    raise ValueError("Ember & Rime asset hash is not an exact approved V5/E")
def collider(side,hand):
    v,f=arrays[side]
    x,y,z,w=hand["grip_quat"]
    mat=np.asarray(Quaternion((w,x,y,z)).normalized().to_matrix(),dtype=np.float32)
    vs=v@mat.T + np.array(hand["grip"],dtype=np.float32)
    return BVHTree.FromPolygons(vs.tolist(),f.tolist(),all_triangles=True,epsilon=0.0)
data=json.loads(timeline.read_text())
tests=[]
max_radii={}
lengths={}
for side,(vs,_) in arrays.items():
    max_radii[side]=float(np.max(np.linalg.norm(vs[:,(0,2)],axis=1)))
    lengths[side]=[float(np.min(vs[:,1])),float(np.max(vs[:,1]))]
def endpoints(side,m):
    x,y,z,w=m["grip_quat"]
    rot=Quaternion((w,x,y,z)).normalized()
    axis=np.asarray(rot.to_matrix(),dtype=np.float64)[:,1]
    return [np.array(m["grip"])+v*axis for v in lengths[side]]
for s in data["samples"]:
    d=closest_segments(*endpoints("r",s["r"]),*endpoints("l",s["l"]))
    # Each actual mesh is entirely inside a cylinder spanning its real full
    # local minY..maxY including pommel. Reject only when enclosing cylinders
    # cannot touch. For all other samples check the actual triangle surfaces.
    if d<=sum(max_radii.values())+.00002:
        tests.append((s,d))
result={"asset_sha256":digest,"checked_pair_frames":len(tests),"certified_disjoint_by_bound":len(data["samples"])-len(tests),"full_timeline_samples":len(data["samples"]),"maximum_transverse_radius_m":max_radii,"axial_bounds_m":lengths,"overlap_frames":[]}
for s,d in tests:
    pairs=collider("r",s["r"]).overlap(collider("l",s["l"]))
    if pairs:
        span={}
        for j,side in enumerate(("r","l")):
            vs,indices=arrays[side]
            means=vs[indices[np.array(list({pair[j] for pair in pairs}),dtype=np.int32)],1].mean(axis=1)
            span[side]=[float(means.min()),float(means.max())]
        result["overlap_frames"].append({"time_s":s["time"],"source_frame":round(s["time"]*data["source_fps"],2),"full_axis_dist_m":d,"intersecting_triangle_pairs":len(pairs),"local_y_span_m":span})
out=json.dumps(result,indent=2)
output.write_text(out+"\n")
print(out)

if result["overlap_frames"]:
    raise RuntimeError("Intersecting Ember and Rime prop triangles in sampled timeline")
