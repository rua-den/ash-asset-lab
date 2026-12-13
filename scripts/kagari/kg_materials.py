"""Palette -> PBR materials, procedural textures (numpy, no external dependencies)."""
import json
import os

import bpy
import numpy as np

import kg_common as C


def load_palette(path):
    return json.load(open(path, encoding="utf-8"))["colors"]


# ------------------------------------------------------------------ textures
def _periodic_noise(n, cutoff, seed, aniso=(1.0, 1.0)):
    """Tileable noise in [0,1]: white noise low-passed in Fourier space."""
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((n, n)))
    ky = np.fft.fftfreq(n)[:, None] * n * aniso[0]
    kx = np.fft.fftfreq(n)[None, :] * n * aniso[1]
    f *= np.exp(-((kx ** 2 + ky ** 2) / (cutoff ** 2)))
    a = np.real(np.fft.ifft2(f))
    a = (a - a.min()) / (a.max() - a.min() + 1e-9)
    return a


def _normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * h.shape[1]
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * h.shape[0]
    n = np.dstack((-dx * strength, -dy * strength, np.ones_like(h)))
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    rgb = n * 0.5 + 0.5
    return np.dstack((rgb, np.ones_like(h))).astype(np.float32)


def cloth_normal(n=512, threads=64, strength=0.0018):
    y, x = np.mgrid[0:n, 0:n] / n
    u, v = np.pi * threads * x, np.pi * threads * y
    # Smoothly alternate the raised warp and weft at thread crossings.
    # Keep the slopes shallow enough for filtered gameplay-scale normals.
    weave = 0.5 + 0.5 * np.cos(u) * np.cos(v)
    warp = np.cos(u) ** 4
    weft = np.cos(v) ** 4
    height = 0.7 * (weave * warp + (1 - weave) * weft)
    height += 0.3 * _periodic_noise(n, 42, 1)
    return _normal_from_height(height, strength)


def leather_normal(n=512, strength=0.012):
    h = 0.6 * _periodic_noise(n, 60, 3) + 0.4 * _periodic_noise(n, 22, 4)
    h = np.abs(h - 0.5) * 2  # cell-like creases
    return _normal_from_height(h, strength)


def fold_normal(n=512):
    """Low amplitude broad folds layered over the woven cloth normal."""
    y, x = np.mgrid[0:n, 0:n] / n
    broad = 0.5 + 0.5 * np.sin(2 * np.pi * (x * 7.0 + y * 1.7))
    fine = _periodic_noise(n, 34, 17, aniso=(0.35, 1.0))
    return _normal_from_height(0.72 * broad + 0.28 * fine, 0.0045)


def cape_albedo(hex_base, n=512):
    """Subtle worn hem gradient for the cape only, in sRGB texture space."""
    srgb = np.array([int(hex_base.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    y, x = np.mgrid[0:n, 0:n] / n
    wear = np.clip((y - 0.78) / 0.22, 0.0, 1.0)
    noise = _periodic_noise(n, 28, 23)
    factor = 1.0 - wear * (0.10 + 0.06 * noise)
    rgb = np.clip(srgb[None, None, :] * factor[..., None], 0, 1)
    return np.dstack((rgb, np.ones((n, n)))).astype(np.float32)


def roughness_variation(base, seed, n=256, amplitude=0.06, wear=0.0):
    """Small, tileable roughness shifts with sparse worn patches."""
    broad = _periodic_noise(n, 18, seed, aniso=(0.6, 1.0)) - 0.5
    fine = _periodic_noise(n, 58, seed + 31, aniso=(0.8, 1.0))
    patch = np.clip((fine - 0.62) * 3.0, 0.0, 1.0)
    values = base + amplitude * broad + wear * patch
    return np.dstack((np.clip(values, 0.08, 0.98),) * 3 + (np.ones((n, n)),)).astype(np.float32)


def hair_albedo(hex_base, w=256, h=512):
    """Strand-streaked hair colour; streaks run along V (root -> tip)."""
    # work in sRGB values so the saved PNG round-trips
    srgb = np.array([int(hex_base.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    streak = _periodic_noise(max(w, h), 90, 5, aniso=(0.12, 1.0))[:h, :w]
    fine = _periodic_noise(max(w, h), 220, 6, aniso=(0.05, 1.0))[:h, :w]
    k = 0.55 + 0.9 * streak + 0.35 * (fine - 0.5)
    tip = np.linspace(1.0, 0.8, h)[:, None]
    rgb = np.clip(srgb[None, None, :] * (k * tip)[:, :, None], 0, 1)
    rgb[..., 2] = np.clip(rgb[..., 2] * 1.06, 0, 1)  # faint cool sheen
    return np.dstack((rgb, np.ones((h, w)))).astype(np.float32)


def save_image(name, arr, out_dir, colorspace):
    os.makedirs(out_dir, exist_ok=True)
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.pixels.foreach_set(arr.ravel())
    path = os.path.join(out_dir, name + ".png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    img.colorspace_settings.name = colorspace
    img.pack()  # keep a copy inside the .blend so reopening never loses it
    return img


# ------------------------------------------------------------------ materials
def _principled(m):
    m.use_nodes = True
    return m.node_tree.nodes["Principled BSDF"]


def make_material(name, hex_color=None, rough=0.8, metal=0.0, normal_img=None, normal_strength=0.6,
                  color_img=None, uv_scale=1.0, roughness_img=None):
    m = bpy.data.materials.new(name)
    b = _principled(m)
    nt = m.node_tree
    if hex_color:
        b.inputs["Base Color"].default_value = C.hex_lin(hex_color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.25
            break
    m.use_backface_culling = False  # exported as glTF doubleSided
    if roughness_img is not None:
        rt = nt.nodes.new("ShaderNodeTexImage")
        rt.image = roughness_img
        nt.links.new(rt.outputs["Color"], b.inputs["Roughness"])
    if color_img is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = color_img
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if normal_img is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = normal_img
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def build_materials(palette, tex_dir):
    weave_arr = cloth_normal()
    fold_arr = fold_normal()
    weave = save_image("kg_cloth_normal", weave_arr, tex_dir, "Non-Color")
    folds = save_image("kg_fold_normal", fold_arr, tex_dir, "Non-Color")
    # Layer the woven and broad fold normals in array space. This keeps a single
    # valid tangent normal input for Blender and glTF export.
    wn = weave_arr[..., :3] * 2.0 - 1.0
    fn = fold_arr[..., :3] * 2.0 - 1.0
    ln = wn + 0.32 * fn
    ln /= np.linalg.norm(ln, axis=2, keepdims=True) + 1e-9
    layered = save_image("kg_cloth_fold_normal", np.dstack((ln * 0.5 + 0.5, np.ones(ln.shape[:2]))).astype(np.float32), tex_dir, "Non-Color")
    grain = save_image("kg_leather_normal", leather_normal(strength=0.007), tex_dir, "Non-Color")
    hair = save_image("kg_hair_albedo", hair_albedo(palette["hair"]), tex_dir, "sRGB")
    cape_color = save_image("kg_cape_albedo", cape_albedo(palette["wine"]), tex_dir, "sRGB")
    rough = {
        "wine": save_image("kg_rough_wine", roughness_variation(0.86, 41, wear=0.025), tex_dir, "Non-Color"),
        "wine_dark": save_image("kg_rough_wine_dark", roughness_variation(0.90, 43, wear=0.03), tex_dir, "Non-Color"),
        "charcoal": save_image("kg_rough_charcoal", roughness_variation(0.90, 47, wear=0.02), tex_dir, "Non-Color"),
        "ivory": save_image("kg_rough_ivory", roughness_variation(0.92, 53, wear=0.015), tex_dir, "Non-Color"),
        "brass": save_image("kg_rough_brass", roughness_variation(0.48, 59, amplitude=0.035, wear=0.02), tex_dir, "Non-Color"),
        "leather": save_image("kg_rough_leather", roughness_variation(0.62, 61, amplitude=0.05, wear=0.035), tex_dir, "Non-Color"),
        "thread": save_image("kg_rough_thread", roughness_variation(0.80, 67, amplitude=0.04, wear=0.01), tex_dir, "Non-Color"),
    }
    M = {
        "wine": make_material("K_Wine", palette["wine"], 0.86, 0, layered, 0.55, roughness_img=rough["wine"]),
        "wine_dark": make_material("K_WineDark", palette["wine_dark"], 0.9, 0, layered, 0.55, roughness_img=rough["wine_dark"]),
        "charcoal": make_material("K_Charcoal", palette["charcoal"], 0.9, 0, weave, 0.55, roughness_img=rough["charcoal"]),
        "ivory": make_material("K_Ivory", palette["ivory"], 0.92, 0, weave, 0.45, roughness_img=rough["ivory"]),
        "brass": make_material("K_Brass", palette["brass"], 0.48, 0.65, roughness_img=rough["brass"]),
        "leather": make_material("K_Leather", palette["leather"], 0.62, 0, grain, 0.11, roughness_img=rough["leather"]),
        "thread": make_material("K_Thread", palette["thread"], 0.8, 0, weave, 0.4, roughness_img=rough["thread"]),
        "hair": make_material("K_Hair", None, 0.5, 0, None, color_img=hair),
        "wine_cape": make_material("K_WineCape", None, 0.88, 0, layered, 0.65, color_img=cape_color, roughness_img=rough["wine"]),
    }
    return M


def retune_skin_and_brows(palette):
    """Base-asset materials: the glTF's roughness texture is not shipped, so skin rendered like
    plastic. Give it a real roughness and drop the dangling texture link; darken brows to match hair."""
    optional_normals = {
        "MI_Hair_2": "T_Hair_2_Normal",
        "MI_Eyes": "T_Eye_Normal",
    }
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        b = mat.node_tree.nodes.get("Principled BSDF")
        if b is None:
            continue
        if mat.name == "MI_Superhero_Female":
            for l in list(b.inputs["Roughness"].links):
                mat.node_tree.links.remove(l)
            b.inputs["Roughness"].default_value = 0.58
            for k in ("Specular IOR Level", "Specular"):
                if k in b.inputs:
                    b.inputs[k].default_value = 0.3
                    break
            b.inputs["Metallic"].default_value = 0.0
        if mat.name == "MI_Hair_2":  # eyebrows
            for l in list(b.inputs["Base Color"].links):
                mat.node_tree.links.remove(l)
            b.inputs["Base Color"].default_value = C.hex_lin(palette["hair"])
            b.inputs["Roughness"].default_value = 0.6
        optional_normal = optional_normals.get(mat.name)
        for node in list(mat.node_tree.nodes):
            if node.type != "TEX_IMAGE" or node.image is None:
                continue
            image = node.image
            if mat.name == "MI_Superhero_Female" and image.name == "T_Superhero_Female_Roughness":
                mat.node_tree.nodes.remove(node)
            elif mat.name == "MI_Hair_2" and image.name == "T_Hair_2_BaseColor":
                mat.node_tree.nodes.remove(node)
            elif optional_normal and image.name.startswith(optional_normal) and not all(image.size):
                for link in list(b.inputs["Normal"].links):
                    mat.node_tree.links.remove(link)
                mat.node_tree.nodes.remove(node)
    for image in list(bpy.data.images):
        if image.source == "FILE" and image.users == 0:
            bpy.data.images.remove(image)


def _uv_mask(name, fn, size=512):
    """Create a packed grayscale RGBA mask in the imported head UV space."""
    yy, xx = np.mgrid[0:size, 0:size]
    u = (xx + 0.5) / size
    v = (yy + 0.5) / size
    a = np.clip(fn(u, v), 0.0, 1.0).astype(np.float32)
    arr = np.dstack((a, a, a, np.ones_like(a))).astype(np.float32)
    img = bpy.data.images.new(name, size, size, alpha=False)
    img.pixels.foreach_set(arr.ravel())
    img.colorspace_settings.name = "Non-Color"
    img.pack()
    return img


def apply_face_material_uv(body, palette, scar=False):
    """Apply small UV-space lip/freckle overlays to front head polygons only."""
    src = bpy.data.materials.get("MI_Superhero_Female")
    if src is None:
        return 0
    face = src.copy()
    face.name = "K_FaceAlbedo"
    nt = face.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        return 0
    link = next(iter(bsdf.inputs["Base Color"].links), None)
    if link is None:
        return 0
    out = link.from_socket
    for old in list(bsdf.inputs["Base Color"].links):
        nt.links.remove(old)

    def overlay(mask, color, strength):
        nonlocal out
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = mask
        scale = nt.nodes.new("ShaderNodeMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = strength
        nt.links.new(tex.outputs["Color"], scale.inputs[0])
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MIX"
        mix.inputs[2].default_value = C.hex_lin(color)
        nt.links.new(scale.outputs[0], mix.inputs[0])
        nt.links.new(out, mix.inputs[1])
        out = mix.outputs[0]

    # UV landmarks measured from the Quaternius head: mouth near (0.184, 0.755),
    # cheeks on the two sides of that island.
    def lip(u, v):
        return np.exp(-(((u - 0.184) / 0.026) ** 2 + ((v - 0.755) / 0.012) ** 2) * 2.0)

    def freckles(u, v):
        side = (((u > 0.085) & (u < 0.15)) | ((u > 0.218) & (u < 0.283)))
        band = (v > 0.715) & (v < 0.79)
        # Deterministic fine dots from smooth UV-space waves; no random state.
        dots = (np.sin(u * 910.0) * np.sin(v * 870.0) > 0.72).astype(np.float32)
        return dots * side * band

    overlay(_uv_mask("kg_face_lips", lip), palette["wine_dark"], 0.32)
    overlay(_uv_mask("kg_face_freckles", freckles), palette["hair"], 0.055)
    if scar:
        def scar_mask(u, v):
            line = np.abs(v - (0.755 + (u - 0.118) * 0.7)) < 0.004
            return line * (u > 0.105) * (u < 0.14) * (v > 0.73) * (v < 0.78)
        overlay(_uv_mask("kg_face_scar", scar_mask), palette["thread"], 0.5)
    nt.links.new(out, bsdf.inputs["Base Color"])

    body.data.materials.append(face)
    idx = len(body.data.materials) - 1
    count = 0
    for poly in body.data.polygons:
        if poly.center.z > 1.49 and poly.center.y < 0.055:
            poly.material_index = idx
            count += 1
    return count
