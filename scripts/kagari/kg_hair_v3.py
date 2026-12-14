"""Short sculpted hair clumps and individual brow fibers on the replacement head."""

import math
import random

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import kg_common as C
import kg_materials as M


class Surface:
    def __init__(self, mesh):
        self.bvh = BVHTree.FromPolygons([v.co for v in mesh.vertices], [list(p.vertices) for p in mesh.polygons])
        self.crown_points = [v.co.copy() for v in mesh.vertices if v.co.z > 1.739]

    def face(self, x, z):
        point, normal, _, _ = self.bvh.ray_cast(Vector((x, -.25, z)), Vector((0, 1, 0)), .3)
        return point, normal

    def scalp(self, z, azimuth):
        direction = Vector((math.sin(azimuth), -math.cos(azimuth), 0))
        origin_y = .019
        if z > 1.747 and self.crown_points:
            nearest = sorted(self.crown_points, key=lambda p: abs(p.z - z))[:12]
            local_y = (min(p.y for p in nearest) + max(p.y for p in nearest)) / 2
            origin_y = C.lerp(origin_y, local_y, C.smoothstep(1.747, 1.759, z))
        point, normal, _, _ = self.bvh.ray_cast(Vector((0, origin_y, z)), direction, .25)
        if point is None:
            point = Vector((.02 * direction.x, .019 + .02 * direction.y, z))
            normal = direction
        return point, normal


class Strands:
    def __init__(self):
        self.points = []
        self.faces = []
        self.uvs = []

    def clump(self, centers, widths, thicknesses, outwards, sides):
        start = len(self.points)
        for index, center in enumerate(centers):
            tangent = (centers[min(len(centers)-1, index+1)] - centers[max(0, index-1)]).normalized()
            across = tangent.cross(outwards[index]).normalized()
            normal = across.cross(tangent).normalized()
            for i in range(sides):
                a = math.tau * i / sides
                self.points.append(center + across * widths[index] * math.cos(a)
                                   + normal * thicknesses[index] * math.sin(a))
                self.uvs.append((i / sides, index / (len(centers) - 1)))
        for j in range(len(centers)-1):
            for i in range(sides):
                a = start + j*sides + i
                b = start + j*sides + (i+1) % sides
                self.faces.append((b, a, a+sides, b+sides))
        self.faces.append(tuple(start+i for i in range(sides)))
        end = len(self.points)-sides
        self.faces.append(tuple(end+i for i in reversed(range(sides))))

    def object(self, name, material):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        mesh.update()
        mesh.materials.append(material)
        uv = mesh.uv_layers.new(name="UVMap")
        for poly in mesh.polygons:
            poly.use_smooth = True
            indices = [mesh.loops[loop].vertex_index for loop in poly.loop_indices]
            seam = max(self.uvs[i][0] for i in indices) - min(self.uvs[i][0] for i in indices) > .5
            for i, loop in zip(indices, poly.loop_indices):
                u, v = self.uvs[i]
                uv.uv[loop].vector = (1.0 if seam and u == 0 else u, v)
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def haircut(head, directory):
    surface = Surface(head.data)
    rng = random.Random(891493)
    locks = Strands()
    crown = max(v.co.z for v in head.data.vertices)
    # A close scalp shell joins the roots, so the part shows a fine seam rather than open wedges.
    sectors = 32
    layers = 6
    for layer in range(layers):
        t = layer / (layers - 1)
        for i in range(sectors):
            azimuth = math.tau * i / sectors - math.pi
            front = max(0.0, math.cos(azimuth))
            edge = 1.633 + .066 * front**.8 + .003 * math.sin(5 * azimuth + .3)
            z = C.lerp(crown - .0019, edge, t)
            pos, normal = surface.scalp(z, azimuth)
            locks.points.append(pos + normal * (.00165 + .0003*t))
            locks.uvs.append((i / sectors, t))
    for layer in range(layers - 1):
        for i in range(sectors):
            a = layer * sectors + i
            b = layer * sectors + (i+1) % sectors
            locks.faces.append((a, b, b+sectors, a+sectors))
    locks.faces.append(tuple(reversed(range(sectors))))
    # Fan the short bangs from an irregular part, with the centre opening left clear of the eyes.
    for i in range(18):
        cross = (i - 8.2) / 8.6
        root_azimuth = .88 * cross - .22
        end_azimuth = 1.05 * cross + .18 + .075 * math.sin(i * 1.34)
        tip = 1.673 + .019 * math.sin(i * .46) + rng.uniform(-.006, .006)
        if abs(cross) > .77:
            tip -= .018
        root = crown - rng.uniform(.022, .038)
        centers, widths, thicknesses, normals = [], [], [], []
        for j in range(8):
            t = j / 7
            azimuth = C.lerp(root_azimuth, end_azimuth, t) + .13 * math.sin(math.pi * t)
            pos, normal = surface.scalp(C.lerp(root, tip, t), azimuth)
            centers.append(pos + normal * (.0038 + .0018 * math.sin(math.pi * t)))
            normals.append(normal)
            widths.append(C.lerp(.0041, .00735, math.sin(math.pi * t) ** .64) * (1 - .91 * t**4))
            thicknesses.append(.0026 * (1 - .90*t**4))
        locks.clump(centers, widths, thicknesses, normals, 6)
    # Rounded side locks and nape terminate in different heights and bend back under the hood.
    for side in (-1, 1):
        for i in range(7):
            a = side * (1.16 + .294 * i)
            tip = 1.594 + .013 * math.sin(i * .63 + side*.48)
            centers, normals, widths, thicknesses = [], [], [], []
            for j in range(7):
                t = j / 6
                z = C.lerp(crown - .024 - .002 * i, tip, t)
                pos, normal = surface.scalp(z, a + side * (.12 * math.sin(t * math.pi) - .08*t))
                centers.append(pos + normal * (.0048 + .0026 * t))
                normals.append(normal)
                widths.append((.010 + .003 * math.sin(math.pi*t)) * (1 - .91*t**5))
                thicknesses.append(.0042 * (1 - .89*t**5))
            locks.clump(centers, widths, thicknesses, normals, 6)
    color = M.hair_albedo("#2d221f", 256, 512)
    # Lift the darkest bands so strand clumps read as brown-black under neutral light.
    color[..., :3] = color[..., :3] * .84 + np.array((.040, .032, .027))
    strands = M.save_image("kg_v3_hair_albedo", color, directory, "sRGB")
    material = M.make_material("K_HairV3", color_img=strands, rough=.56)
    return locks.object("K_Hair", material)


def brows(head):
    surface = Surface(head.data)
    fibers = Strands()
    rng = random.Random(2214)
    for side in (-1, 1):
        guides = []
        for i in range(11):
            t = i / 10
            x = side * (.0135 + .042*t)
            z = 1.670 + .0043*math.sin(math.pi*t*.94) - .0043*t**3
            hit, normal = surface.face(x, z)
            if hit is not None:
                guides.append((hit + normal*.00018, normal, t))
        fibers.clump([pos for pos, _, _ in guides],
                     [.00022 + .00116*math.sin(math.pi*t)**.58 for _, _, t in guides],
                     [.00027 for _ in guides], [normal for _, normal, _ in guides], 4)
        for i in range(22):
            t = i / 21
            root_x = side * (.0135 + .0412*t)
            root_z = 1.669 + .0044*math.sin(math.pi*t*.94) - .0043*t**3 + rng.uniform(-.00105, .00065)
            length = .0037 * (1 - .55*t**2) + rng.uniform(-.0005, .0005)
            points, normals = [], []
            for step in range(3):
                v = step / 2
                offset = v * length
                hit, normal = surface.face(root_x + side * offset * (.39 + .56*t),
                                           root_z + offset * (.93 - .68*t))
                if hit is None:
                    break
                points.append(hit + normal * (.00025 + v*.00017))
                normals.append(normal)
            if len(points) == 3:
                widths = (.00029, .00023, .000065)
                fibers.clump(points, widths, [w * .66 for w in widths], normals, 4)
    color = M.make_material("K_BrowsV3", "#403029", rough=.71)
    return fibers.object("K_Brows", color)


def clear_hood(hair, hood):
    """Move only contacting locks toward the scalp, preserving the visible hood mesh."""
    def tree(mesh):
        return BVHTree.FromPolygons([v.co for v in mesh.vertices], [list(p.vertices) for p in mesh.polygons])

    hood_tree = tree(hood.data)
    for _ in range(8):
        overlap = hood_tree.overlap(tree(hair.data))
        if not overlap:
            return
        affected = {vertex for _, polygon in overlap for vertex in hair.data.polygons[polygon].vertices}
        neighbors = {vertex for edge in hair.data.edges if any(i in affected for i in edge.vertices)
                     for vertex in edge.vertices}
        for i in neighbors:
            vertex = hair.data.vertices[i]
            radial = Vector((vertex.co.x, vertex.co.y - .019, 0)).normalized()
            vertex.co -= radial * (.00105 if i in affected else .00048)
        hair.data.update()
    if hood_tree.overlap(tree(hair.data)):
        raise ValueError("Hair clearance could not be resolved within the hood fit allowance")
