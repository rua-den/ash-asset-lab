"""Palette -> PBR materials, procedural textures (numpy, no external dependencies)."""
import json
import os

import bpy
import numpy as np

import kg_common as C

HAIR_HEX = "#1B1A20"  # not in the locked palette: "dark almost-black" hair from the design doc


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
                  color_img=None, uv_scale=1.0):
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
    weave = save_image("kg_cloth_normal", cloth_normal(), tex_dir, "Non-Color")
    grain = save_image("kg_leather_normal", leather_normal(), tex_dir, "Non-Color")
    hair = save_image("kg_hair_albedo", hair_albedo(HAIR_HEX), tex_dir, "sRGB")
    M = {
        "wine": make_material("K_Wine", palette["wine"], 0.86, 0, weave, 0.55),
        "wine_dark": make_material("K_WineDark", palette["wine_dark"], 0.9, 0, weave, 0.55),
        "charcoal": make_material("K_Charcoal", palette["charcoal"], 0.9, 0, weave, 0.55),
        "ivory": make_material("K_Ivory", palette["ivory"], 0.92, 0, weave, 0.45),
        "brass": make_material("K_Brass", palette["brass"], 0.48, 0.65),
        "leather": make_material("K_Leather", "#33251F", 0.62, 0, grain, 0.18),
        "thread": make_material("K_Thread", palette["thread"], 0.8, 0, weave, 0.4),
        "hair": make_material("K_Hair", None, 0.5, 0, None, color_img=hair),
    }
    return M


def retune_skin_and_brows():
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
            b.inputs["Base Color"].default_value = C.hex_lin("#16151A")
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
