"""Bake lighting-free skin, pore relief and eye maps on the replacement UVs."""


import numpy as np

import kg_materials as M


def raster_uv(mesh, size):
    """Rasterize per-texel rest position into the source UV atlas."""
    mesh.calc_loop_triangles()
    uv = mesh.uv_layers.active.uv
    dst = np.zeros((size, size, 3), dtype=np.float32)
    coverage = np.zeros((size, size), dtype=bool)
    for tri in mesh.loop_triangles:
        a, b, c = np.asarray([tuple(uv[i].vector) for i in tri.loops]) * size
        x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1, size)
        ab, ac = b - a, c - a
        det = ab[0] * ac[1] - ab[1] * ac[0]
        if abs(det) < 1e-8 or x0 >= x1 or y0 >= y1:
            continue
        xx, yy = np.meshgrid(np.arange(x0, x1) + .5 - a[0], np.arange(y0, y1) + .5 - a[1])
        w1 = (xx * ac[1] - yy * ac[0]) / det
        w2 = (ab[0] * yy - ab[1] * xx) / det
        valid = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
        p, q, r = [np.asarray(tuple(mesh.vertices[i].co)) for i in tri.vertices]
        values = p + w1[..., None] * (q - p) + w2[..., None] * (r - p)
        dst[y0:y1, x0:x1][valid] = values[valid]
        coverage[y0:y1, x0:x1] |= valid
    # Dilate across UV borders for mip safety, without bleeding into another occupied island.
    for _ in range(6):
        pending = ~coverage
        next_coverage = coverage.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nearby = np.roll(coverage, (dy, dx), (0, 1)) & pending
            dst[nearby] = np.roll(dst, (dy, dx), (0, 1))[nearby]
            next_coverage[nearby] = True
            pending[nearby] = False
        coverage = next_coverage
    return dst, coverage


def skin(head, directory):
    n = 768
    field, valid = raster_uv(head.data, n)
    x, y, z = np.moveaxis(field, -1, 0)
    forward = np.clip((-y - .036) / .025, 0, 1)
    # Subtle changes in pigmentation, independent of the studio setup.
    cheek = np.exp(-((abs(x) - .041) / .022) ** 2 - ((z - 1.625) / .019) ** 2) * forward
    lip = np.exp(-(x / .0215) ** 6 - ((z - 1.584 + .003 * (abs(x) / .024)**2) / .0061) ** 4) * forward
    nose = np.exp(-(x / .014) ** 2 - ((z - 1.621) / .012) ** 2) * forward
    eye = np.exp(-((abs(x) - .032) / .020) ** 2 - ((z - 1.660) / .008) ** 2) * forward
    grain = M._periodic_noise(n, 122, 513) - .5
    color = np.broadcast_to((.695, .516, .434), (n, n, 3)).copy()
    color += cheek[..., None] * (.045, -.020, -.025)
    color += lip[..., None] * (.005, -.129, -.089)
    color += nose[..., None] * (.035, -.027, -.014)
    color += eye[..., None] * (-.02, -.035, -.027)
    color += grain[..., None] * .019
    color[~valid] = (.695, .516, .434)
    micro = (M._periodic_noise(n, 268, 164) - .5) + grain * .23
    roughness = np.clip(.53 + .056 * grain + .035 * cheek - .075 * lip - .029 * nose, .41, .60)
    albedo = M.save_image("kg_v3_face_albedo", M.rgba(color), directory, "sRGB")
    normal = M.save_image("kg_v3_face_normal", M._normal_from_height(micro, .00032), directory, "Non-Color")
    rough = M.save_image("kg_v3_face_roughness", M.rgba(np.repeat(roughness[..., None], 3, axis=2)), directory, "Non-Color")
    material = M.make_material("K_FaceV3", color_img=albedo, normal_img=normal,
                               rough_img=rough, normal_strength=.24, rough=.53)
    head.data.materials.append(material)
    return material


def eyes(ob, directory):
    n = 256
    v, u = np.mgrid[-.5:.5:complex(n), -.5:.5:complex(n)]
    radius = np.hypot(u, v)
    theta = np.arctan2(v, u)
    sclera = np.ones((n, n, 3), dtype=float) * (.765, .734, .694)
    sclera += np.clip((radius - .164) / .25, 0, 1)[..., None] * (.032, -.045, -.049)
    threads = np.sin(theta * 53 + 12 * radius) * .044 + np.sin(theta * 79 - 36 * radius) * .020
    relief = np.exp(-((radius - .085) / .04) ** 2)
    iris = np.ones_like(sclera) * (.230, .148, .098)
    iris += (relief * .06 + threads)[..., None] * (1.4, 1.1, .75)
    iris -= np.exp(-((radius - .132) / .015) ** 2)[..., None] * (.11, .065, .04)
    tint = np.clip((radius - .128) / .012, 0, 1)[..., None]
    rgb = iris * (1 - tint) + sclera * tint
    pupil = np.clip((radius - .051) / .007, 0, 1)[..., None]
    rgb = rgb * pupil + (1 - pupil) * (.031, .023, .020)
    image = M.save_image("kg_v3_eye_color", M.rgba(rgb), directory, "sRGB")
    ob.data.materials.append(M.make_material("K_EyesV3", color_img=image, rough=.31))


def diagnostics(material, stage):
    """Temporarily connect the requested diagnostic view in a render scene."""
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    shader = nodes.get("Principled BSDF")
    if stage == "albedo":
        output = nodes.get("Material Output")
        emission = nodes.new("ShaderNodeEmission")
        links.new(shader.inputs["Base Color"].links[0].from_socket, emission.inputs["Color"])
        links.new(emission.outputs[0], output.inputs["Surface"])
    elif stage == "normal":
        for link in list(shader.inputs["Roughness"].links):
            links.remove(link)
        shader.inputs["Roughness"].default_value = .59
        shader.inputs["Specular IOR Level"].default_value = .18
