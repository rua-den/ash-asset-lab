"""Load MakeHuman geometry and CC0 morphs without installing its application."""

from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parents[2] / "input" / "kagari_v3_head"


class HeadSource:
    def __init__(self, directory=SOURCE):
        self.directory = Path(directory)
        self.vertices = []
        self.uvs = []
        self.groups = defaultdict(list)
        group = ""
        with (self.directory / "base.obj").open() as stream:
            for line in stream:
                fields = line.split()
                if not fields:
                    continue
                if fields[0] == "v":
                    self.vertices.append(Vector(tuple(map(float, fields[1:4]))))
                elif fields[0] == "vt":
                    self.uvs.append(tuple(map(float, fields[1:3])))
                elif fields[0] == "g":
                    group = fields[1]
                elif fields[0] == "f":
                    self.groups[group].append([
                        tuple(int(i) - 1 for i in corner.split("/")[:2]) for corner in fields[1:]
                    ])

    def shape(self, morphs):
        vertices = [v.copy() for v in self.vertices]
        for name, strength in morphs.items():
            path = self.directory / "targets" / (name + ".target")
            with path.open() as stream:
                for line in stream:
                    fields = line.split()
                    if len(fields) == 4 and fields[0].isdigit():
                        index = int(fields[0])
                        vertices[index] += Vector(tuple(map(float, fields[1:]))) * strength
        return vertices

    def indices(self, group):
        return sorted({index for face in self.groups[group] for index, _ in face})

    def eyes(self, vertices):
        centers = []
        for side in ("l", "r"):
            points = [vertices[i] for i in self.indices(f"helper-{side}-eye")]
            bounds = [((min(axis) + max(axis)) / 2) for axis in zip(*points)]
            centers.append(Vector(bounds))
        return centers

    def make_head(self, name, vertices, project):
        # Retain complete source polygons around the oral, orbital, nasal and auricular folds.
        faces = [f for f in self.groups["body"] if min(self.vertices[i].y for i, _ in f) > 5.73]
        faces = [f for f in faces if all(abs(self.vertices[i].x) < .88 or self.vertices[i].y > 6.15 for i, _ in f)]
        indices = sorted({i for face in faces for i, _ in face})
        index_map = {i: j for j, i in enumerate(indices)}
        mesh = bpy.data.meshes.new(name + "_Mesh")
        mesh.from_pydata([project(vertices[i]) for i in indices], [],
                         [[index_map[i] for i, _ in face] for face in faces])
        mesh.update()
        uv = mesh.uv_layers.new(name="UVMap")
        for polygon, source in zip(mesh.polygons, faces):
            polygon.use_smooth = True
            for loop, (_, uv_index) in zip(polygon.loop_indices, source):
                uv.uv[loop].vector = self.uvs[uv_index]
        head = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(head)
        return head
