"""Face adjustments in the Quaternius model's rest coordinates (forward is -Y)."""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector
import numpy as np

import kg_common as C
import kg_materials as KM


def _level_lid(co):
    x = abs(co.x)
    span = C.smoothstep(0.014, 0.024, x) * C.smoothstep(0.072, 0.058, x)
    height = C.smoothstep(1.640, 1.649, co.z) * C.smoothstep(1.679, 1.664, co.z)
    outer = C.smoothstep(0.036, 0.058, x)
    upper = C.smoothstep(1.654, 1.659, co.z)
    lower = C.smoothstep(1.656, 1.651, co.z)
    return span * height * ((0.0041 * upper - 0.0012 * lower) * (1 - outer) - 0.0035 * outer)


def _aim_and_seat(eyes):
    vertices = eyes.data.vertices
    original_front = min(vertex.co.y for vertex in vertices)
    upward_degrees = 4.0
    pitch = Matrix.Rotation(math.radians(-upward_degrees), 3, "X")
    for sign in (-1, 1):
        globe = [vertex for vertex in vertices if vertex.co.x * sign > 0]
        low = Vector(min(vertex.co[i] for vertex in globe) for i in range(3))
        high = Vector(max(vertex.co[i] for vertex in globe) for i in range(3))
        center = (low + high) / 2
        # Rotate the textured iris with the globe while retaining the eye's
        # seated profile by applying the front-depth correction afterwards.
        for vertex in globe:
            vertex.co = center + pitch @ (vertex.co - center)
        front = min(vertex.co.y for vertex in globe)
        rear = max(vertex.co.y for vertex in globe)
        for vertex in globe:
            depth = (rear - vertex.co.y) / (rear - front)
            vertex.co.y += 0.003 * depth ** 2
    eyes.data.update()
    return {"original_front_y": original_front,
            "front_y": min(vertex.co.y for vertex in vertices),
            "upward_iris_rotation_degrees": upward_degrees}


def _lighten_skin(material, texture_dir):
    image_node = next(
        node for node in material.node_tree.nodes
        if node.type == "TEX_IMAGE" and node.image
        and node.image.name.startswith("T_Superhero_Female_Dark_BaseColor")
    )
    source = image_node.image
    width, height = source.size
    rgba = np.empty((height, width, 4), dtype=np.float32)
    source.pixels.foreach_get(rgba.ravel())
    rgb = rgba[..., :3]
    r, _, b = np.moveaxis(rgb, -1, 0)
    skin = np.clip((r - b) * 12, 0, 1) * np.clip((r - 0.20) * 10, 0, 1)
    v, u = np.ogrid[0:height, 0:width]
    u = u / width
    v = v / height
    lids = sum(np.exp(-0.5 * (((u - center) / 0.021) ** 2 + ((v - 0.823) / 0.017) ** 2))
               for center in (0.135, 0.232))
    lift = 0.18 * skin + 0.15 * lids
    rgb += (1 - rgb) * lift[..., None] * (0.96, 1.0, 1.03)
    image_node.image = KM.save_image("kg_skin_albedo", rgba, texture_dir, "sRGB")
    if source.users == 0:
        bpy.data.images.remove(source)


def refine(body, eyes, brows, texture_dir):
    """Rebuild the orbital, alar, cheek and jaw planes on the licensed skin mesh."""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    # Refine the facial patch without touching the UV boundary or the hand islands.
    edges = [edge for edge in bm.edges if not edge.is_boundary and all(
        v.co.y < -0.045 and 1.53 < v.co.z < 1.697 and abs(v.co.x) < 0.068 for v in edge.verts)]
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    bm.to_mesh(body.data)
    bm.free()
    for vertex in body.data.vertices:
        co = vertex.co
        if co.y < -0.043 and 1.640 < co.z < 1.679:
            co.z += _level_lid(co)
        if co.y < -0.045 and 1.50 < co.z < 1.67:
            x = abs(co.x)
            bridge = math.exp(-((x / 0.013) ** 2 + ((co.z - 1.633) / 0.026) ** 2))
            cheek = math.exp(-(((x - 0.052) / 0.024) ** 2 + ((co.z - 1.608) / 0.023) ** 2))
            orbit = math.exp(-(((x - 0.037) / 0.023) ** 2 + ((co.z - 1.673) / 0.010) ** 2))
            alar = math.exp(-(((x - 0.012) / 0.007) ** 2 + ((co.z - 1.613) / 0.006) ** 2))
            mouth = math.exp(-((x / 0.021) ** 2 + ((co.z - 1.575) / 0.010) ** 2))
            chin = math.exp(-((x / 0.019) ** 2 + ((co.z - 1.546) / 0.011) ** 2))
            jaw = C.smoothstep(1.61, 1.553, co.z) * C.smoothstep(1.508, 1.545, co.z)
            co.y -= 0.0042 * bridge + 0.0045 * cheek + 0.0021 * orbit + 0.0025 * alar + 0.0028 * chin
            co.y += 0.0016 * mouth
            co.x *= 1 - 0.043 * jaw
    body.data.update()
    for vertex in brows.data.vertices:
        co = vertex.co
        if co.z >= 1.666:
            co.z -= 0.0012 * C.smoothstep(0.025, 0.053, abs(co.x))
            continue
        x = abs(co.x)
        co.z += _level_lid(co)
        co.z += 0.0010 * C.smoothstep(1.656, 1.661, co.z) * (1 - C.smoothstep(0.038, 0.055, x))
        tip = max(0.0, x - 0.048) * 0.45
        co.x -= math.copysign(tip, co.x)
        co.y -= 0.65 * tip
    brows.data.update()
    _lighten_skin(body.data.materials["MI_Superhero_Female"], texture_dir)
    return _aim_and_seat(eyes)
