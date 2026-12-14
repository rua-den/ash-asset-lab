"""Three rest-space Kagari identities, authored on MakeHuman facial loops."""

import math

import bmesh
import bpy
from mathutils import Vector

import kg_common as C


FOUNDATION = {
    "macrodetails/asian-female-young": 0.78,
    "macrodetails/caucasian-female-young": 0.22,
    "macrodetails/universal-female-young-averagemuscle-averageweight": 1.0,
}


def bilateral(folder, name, strength):
    return {f"{folder}/{side}-{name}": strength for side in ("l", "r")}


RECIPES = {
    "A": {
        "head/head-oval": .20, "head/head-round": .36, "head/head-fat-incr": .22,
        "chin/chin-width-incr": .37, "chin/chin-prognathism-decr": .27,
        "chin/chin-height-decr": .30,
        "nose/nose-nostrils-width-incr": .13, "nose/nose-hump-decr": .20,
        "mouth/mouth-scale-horiz-incr": .15, "mouth/mouth-lowerlip-volume-incr": .23,
        **bilateral("cheek", "cheek-volume-incr", .23),
        **bilateral("eyes", "eye-height2-incr", .20),
        **bilateral("eyes", "eye-scale-incr", .17),
    },
    "B": {
        "head/head-oval": .68, "head/head-round": .16,
        "chin/chin-prominent-decr": .36, "chin/chin-height-decr": .25,
        "chin/chin-width-decr": .25, "nose/nose-scale-horiz-decr": .31,
        "nose/nose-point-up": .14, "nose/nose-hump-decr": .32,
        "mouth/mouth-scale-horiz-decr": .12, "mouth/mouth-upperlip-volume-incr": .22,
        "mouth/mouth-cupidsbow-incr": .30, "mouth/mouth-lowerlip-volume-incr": .32,
        **bilateral("cheek", "cheek-volume-incr", .35),
        **bilateral("eyes", "eye-height2-incr", .37),
        **bilateral("eyes", "eye-scale-incr", .31),
        **bilateral("eyes", "eye-corner2-down", .17),
    },
    "C": {
        "head/head-diamond": .41, "head/head-oval": .27,
        "chin/chin-prognathism-decr": .13, "chin/chin-height-incr": .34,
        "nose/nose-greek-incr": .21, "nose/nose-scale-vert-incr": .14,
        "nose/nose-point-width-decr": .18, "mouth/mouth-scale-horiz-incr": .24,
        "mouth/mouth-upperlip-volume-incr": .30, "mouth/mouth-lowerlip-volume-incr": .12,
        **bilateral("cheek", "cheek-bones-incr", .34),
        **bilateral("eyes", "eye-height2-incr", .10),
        **bilateral("eyes", "eye-scale-incr", .19),
        **bilateral("eyes", "eye-corner2-down", .09),
    },
}


def project(point, *, raw=False):
    # Source is decimeters, Y up and +Z forward. Armature rest is meters, Z up and -Y forward.
    x, h, depth = point
    center_h, center_depth, scale = (7.284, 1.245, .098) if raw else (6.0132, 1.10354, .103)
    z = 1.656 + (h - center_h) * .112
    y = -.062 - (depth - center_depth) * scale
    neck_blend = C.smoothstep(1.538, 1.506, z)
    if neck_blend:
        y += .012 * neck_blend
        x *= 1.0 + .08 * neck_blend
    return Vector((x * scale, y, z))


def trim_neck(head, z):
    bm = bmesh.new()
    bm.from_mesh(head.data)
    bmesh.ops.bisect_plane(
        bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-6,
        plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True,
    )
    bm.to_mesh(head.data)
    bm.free()
    head.data.update()


def build(source, candidate):
    recipe = {} if candidate == "BASE" else RECIPES[candidate]
    morphs = {**FOUNDATION, **recipe}
    vertices = source.shape(morphs)
    head = source.make_head("K_Face", vertices, project)
    trim_neck(head, 1.509)
    head["kagari_candidate"] = candidate
    for name, strength in recipe.items():
        head["morph_" + name] = strength
    return head, eye_globes([project(eye) for eye in source.eyes(vertices)])


def eye_globes(centers):
    """New forward-looking globes with polar UVs around the iris/pupil axis."""
    points, faces, uvs = [], [], []
    steps = 20
    polar = (0.001, .14, .27, .38, .48, .68, .94, 1.36, 1.8, 2.55, 3.14)
    for center in centers:
        start = len(points)
        # Match the orbital surface at the visible rim without retaining the old eyeball mesh.
        center.y -= .0016
        for angle in polar:
            for i in range(steps):
                rot = math.tau * i / steps
                sn = math.sin(angle)
                points.append(center + Vector((.0128 * sn * math.cos(rot),
                                                -.0135 * math.cos(angle),
                                                .0134 * sn * math.sin(rot))))
                r = min(angle / 1.57, .985) * .49
                uvs.append((.5 + r * math.cos(rot), .5 + r * math.sin(rot)))
        for j in range(len(polar) - 1):
            for i in range(steps):
                a = start + j * steps + i
                b = start + j * steps + (i + 1) % steps
                faces.append((a, b, b + steps, a + steps))
        faces.append(tuple(reversed(range(start, start + steps))))
        end = start + (len(polar) - 1) * steps
        faces.append(tuple(range(end, end + steps)))
    mesh = bpy.data.meshes.new("Kagari cornea and eyeball")
    mesh.from_pydata(points, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    for face in mesh.polygons:
        face.use_smooth = True
        for i in face.loop_indices:
            uv.uv[i].vector = uvs[mesh.loops[i].vertex_index]
    eyes = bpy.data.objects.new("K_Eyes", mesh)
    bpy.context.scene.collection.objects.link(eyes)
    return eyes
