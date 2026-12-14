"""Measure the untouched FBX, pack an editable working copy, and render a baseline."""
import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh
import bpy
from mathutils import Matrix

from common import OUT, SOURCE, import_source, render, studio, write_json


def inspect(obj):
    mesh = obj.data
    mesh.calc_loop_triangles()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    unseen = set(bm.verts)
    components = []
    while unseen:
        start = unseen.pop()
        queue = [start]
        for vertex in queue:
            for edge in vertex.link_edges:
                other = edge.other_vert(vertex)
                if other in unseen:
                    unseen.remove(other)
                    queue.append(other)
        components.append({
            "vertices": len(queue),
            "bounds_local": [[fn(v.co[axis] for v in queue) for axis in range(3)] for fn in (min, max)],
        })
    files = [SOURCE, *sorted(SOURCE.with_suffix(".fbm").glob("*.jpg"))]
    result = {
        "blender": bpy.app.version_string,
        "input_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        "mesh": obj.name,
        "vertices": len(mesh.vertices),
        "faces_by_corner_count": dict(sorted(Counter(p.loop_total for p in mesh.polygons).items())),
        "triangles": len(mesh.loop_triangles),
        "uv_layers": list(mesh.uv_layers.keys()),
        "custom_normals": mesh.has_custom_normals,
        "zero_area_faces": sum(p.area < 1e-14 for p in mesh.polygons),
        "boundary_edges": sum(e.is_boundary for e in bm.edges),
        "nonmanifold_edges_including_boundaries": sum(not e.is_manifold for e in bm.edges),
        "inconsistently_wound_manifold_edges": sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
        "bounds_world": [[fn((obj.matrix_world @ v.co)[axis] for v in mesh.vertices)
                          for axis in range(3)] for fn in (min, max)],
        "matrix_world": [list(row) for row in obj.matrix_world],
        "components": sorted(components, key=lambda x: -x["vertices"]),
        "materials": [{
            "name": material.name,
            "links": [[l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name]
                      for l in material.node_tree.links],
            "images": [{
                "filename": Path(node.image.filepath).name, "size": list(node.image.size),
                "color_space": node.image.colorspace_settings.name,
            } for node in material.node_tree.nodes if node.type == "TEX_IMAGE" and node.image],
        } for material in mesh.materials],
    }
    bm.free()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--resolution", type=int, default=640)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    obj = import_source()
    result = inspect(obj)
    write_json(OUT / "mesh_audit.json", result)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "tripo_source_working.blend"))
    # Stage at shared review height. This matrix does not edit the source mesh.
    obj.matrix_world = Matrix.Scale(1.73 / obj.dimensions.z, 4) @ obj.matrix_world
    cam = studio()
    for view in ("front", "threequarter", "side", "back", "face", "hood", "isometric"):
        render(cam, view, OUT / f"baseline_tripo_{view}.png", args.resolution)


if __name__ == "__main__":
    main()
