"""Palette -> PBR materials, procedural textures (numpy, no external dependencies)."""
import json
import math
import os
from pathlib import Path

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


def hair_albedo(hex_base, w=256, h=512):
    """Strand-streaked hair colour; streaks run along V (root -> tip)."""
    # work in sRGB values so the saved PNG round-trips
    srgb = np.array([int(hex_base.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    streak = _periodic_noise(max(w, h), 90, 5, aniso=(0.12, 1.0))[:h, :w]
    fine = _periodic_noise(max(w, h), 220, 6, aniso=(0.05, 1.0))[:h, :w]
    k = 0.55 + 0.9 * streak + 0.35 * (fine - 0.5)
    tip = np.linspace(1.0, 0.8, h)[:, None]
    rgb = np.clip(srgb[None, None, :] * (k * tip)[:, :, None], 0, 1)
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
                  color_img=None, rough_img=None, use_packed_metal=False):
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
    if rough_img is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = rough_img
        channels = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs["Color"], channels.inputs["Color"])
        nt.links.new(channels.outputs["Green"], b.inputs["Roughness"])
        if use_packed_metal:
            nt.links.new(channels.outputs["Blue"], b.inputs["Metallic"])
    return m


SCAN_PATH = Path(__file__).resolve().parents[2] / "input" / "kagari_v2_pbr"


def scan(name, color_map=False):
    image = bpy.data.images.load(str(SCAN_PATH / (name + ".png")))
    image.colorspace_settings.name = "sRGB" if color_map else "Non-Color"
    width, height = image.size
    pixels = np.empty((height, width, 4), dtype=np.float32)
    image.pixels.foreach_get(pixels.ravel())
    bpy.data.images.remove(image)
    return pixels[..., :3]


def rgba(rgb):
    return np.dstack((np.clip(rgb, 0, 1), np.ones(rgb.shape[:2]))).astype(np.float32)


def swatch(scan_rgb, target, wear, stitch=None):
    srgb = np.array([int(target[i:i+2], 16) / 255 for i in (1, 3, 5)])
    luminance = scan_rgb @ np.array((.2126, .7152, .0722))
    relief = np.clip(luminance / max(.08, np.median(luminance)), .32, 1.75)
    dye = srgb * (1 + (relief[..., None] - 1) * wear)
    if stitch is not None:
        edge, thread = stitch
        dye = dye + (1 - dye) * (.023 * edge[..., None] + .095 * thread[..., None])
    return rgba(dye)


def pack_orm(rough, low, high, metal=None):
    result = np.zeros((*rough.shape, 4), dtype=np.float32)
    result[..., 0] = 1
    result[..., 1] = low + (high - low) * rough
    if metal is not None:
        result[..., 2] = metal
    result[..., 3] = 1
    return result


def build_materials(palette, tex_dir):
    leather = scan("leather_Color", True)
    cape = scan("cape_Color", True)
    linen = scan("linen_Color", True)
    metal = scan("metal_Color", True)
    grain = scan("leather_NormalGL")
    fabric_luma = cape @ np.array((.22, .70, .08))
    linen_luma = linen @ np.array((.22, .70, .08))
    y, x = np.mgrid[0:grain.shape[0], 0:grain.shape[1]] / grain.shape[0]
    edge_dist = np.minimum(np.abs(x - .055), np.abs(x - .945))
    edge = np.exp(-(edge_dist / .027)**2)
    thread = np.exp(-(edge_dist / .0048)**2) * np.clip(.5 + 1.0 * np.cos(y * math.tau * 36), 0, 1)
    thread_relief = _normal_from_height(thread, .00055)[..., :3] * 2 - 1
    tangent = grain * 2 - 1
    tangent[..., :2] += .44 * thread_relief[..., :2]
    tangent /= np.maximum(np.linalg.norm(tangent, axis=-1, keepdims=True), .001)
    normals = {
        "cape": save_image("kg_v2_woven_normal", _normal_from_height(fabric_luma, .0024), tex_dir, "Non-Color"),
        "linen": save_image("kg_v2_linen_normal", _normal_from_height(linen_luma, .0019), tex_dir, "Non-Color"),
        "leather": save_image("kg_v2_grain_normal", rgba(grain), tex_dir, "Non-Color"),
        "sewn": save_image("kg_v2_sewn_leather_normal", rgba(.5 + tangent * .5), tex_dir, "Non-Color"),
        "metal": save_image("kg_v2_brass_normal", rgba(scan("metal_NormalGL")), tex_dir, "Non-Color"),
    }
    orm = {
        "cape": pack_orm(scan("cape_Roughness")[..., 0], .73, .96),
        "linen": pack_orm(scan("linen_Roughness")[..., 0], .72, .98),
        "leather": pack_orm(scan("leather_Roughness")[..., 0], .42, .84),
        "metal": pack_orm(scan("metal_Roughness")[..., 0], .33, .81,
                          .27 + .58 * scan("metal_Metalness")[..., 0]),
    }
    for name, pixels in orm.items():
        orm[name] = save_image("kg_v2_" + name + "_orm", pixels, tex_dir, "Non-Color")
    # Base colours are baked from the same scan families as the normal and roughness inputs.
    families = (
        ("wine", "K_Wine", cape, palette["wine"], "cape", "cape", .87),
        ("wine_dark", "K_WineDark", cape, palette["wine_dark"], "cape", "cape", .66),
        ("charcoal", "K_Charcoal", leather, "#252326", "leather", "leather", .52),
        ("bodice", "K_Bodice", leather, "#382D2A", "sewn", "leather", .66),
        ("bodice_side", "K_BodiceSide", leather, "#2C2626", "sewn", "leather", .73),
        ("bodice_center", "K_BodiceCenter", leather, "#393029", "sewn", "leather", .64),
        ("boot", "K_BootLeather", leather, "#362C27", "leather", "leather", .74),
        ("boot_panel", "K_BootPanel", leather, "#3D3029", "sewn", "leather", .77),
        ("sole", "K_BootSole", leather, "#241C19", "leather", "leather", .52),
        ("ivory", "K_Ivory", linen, palette["ivory"], "linen", "linen", .82),
        ("linen_edge", "K_LinenEdge", linen, "#AB987F", "linen", "linen", .76),
        ("brass", "K_Brass", metal, palette["brass"], "metal", "metal", .86),
        ("leather", "K_Leather", leather, palette["leather"], "sewn", "leather", .84),
        ("thread", "K_Thread", cape, palette["thread"], "cape", "cape", .59),
    )
    materials = {}
    for key, name, original, dye, normal, surface, variation in families:
        image = save_image("kg_v2_" + key + "_color",
                           swatch(original, dye, variation, (edge, thread) if normal == "sewn" else None), tex_dir, "sRGB")
        materials[key] = make_material(name, dye, normal_img=normals[normal],
                                       normal_strength=.68 if surface != "metal" else .48,
                                       color_img=image, rough_img=orm[surface],
                                       use_packed_metal=surface == "metal")
    hair = save_image("kg_hair_albedo", hair_albedo(palette.get("hair", "#292322")), tex_dir, "sRGB")
    materials["hair"] = make_material("K_Hair", rough=.56, color_img=hair)
    return materials


def retune_skin_and_brows():
    """Tune the skin, brows and eyes for the character's close-up lighting."""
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
            for name in ("Roughness", "Metallic"):
                for link in list(b.inputs[name].links):
                    mat.node_tree.links.remove(link)
            b.inputs["Roughness"].default_value = 0.58
            for k in ("Specular IOR Level", "Specular"):
                if k in b.inputs:
                    b.inputs[k].default_value = 0.3
                    break
            b.inputs["Metallic"].default_value = 0.0
        if mat.name == "MI_Eyes":
            # Keep the licensed iris texture and a small dielectric catchlight.
            b.inputs["Roughness"].default_value = 0.53
            b.inputs["Specular IOR Level"].default_value = 0.17
        if mat.name == "MI_Hair_2":  # eyebrows
            for l in list(b.inputs["Base Color"].links):
                mat.node_tree.links.remove(l)
            b.inputs["Base Color"].default_value = C.hex_lin("#47342F")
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
