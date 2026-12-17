"""Apply the reviewed viewport pass to a fresh import of Kagari B in Blender.

Run with the exact B GLB open. This changes only the face and its framing
hair; camera and reference display are deliberately separate.
"""
import importlib.util
from pathlib import Path
import bpy
import numpy as np

TOOLS = Path(__file__).resolve().parents[1] / 'kagari_face_e'
FACE = dict(chin_raise=.0065, jaw_narrow=.105, mouth_narrow=.19, lip_full=.00055,
            eye_scale=1.035, eye_tilt_deg=2.4, lid_drop=.0016, lid_raise=.00025,
            brow_drop=.00105, brow_thick=1.36, brow_inner_drop=.0012)
TEXTURE = dict(warm=(1, 1, 1), lip_mix=.52, lip_col=(.57, .32, .30),
               blush_keep=.33, freckles=46, scalp=.70)


def _get(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _pbr(name):
    return next(n for n in bpy.data.materials[name].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def apply():
    ns = bpy.app.driver_namespace
    ns.setdefault('kg_orig', {
        n: [v.co.copy() for v in bpy.data.objects[n].data.vertices]
        for n in ('Superhero_Female', 'Eyes', 'Eyebrows')
    })
    ns['kg_params'] = FACE.copy()
    ns['kg_tex_params'] = TEXTURE.copy()
    stats = _get('face_deform').apply()
    _get('face_texture').apply()
    # Preserve every texel outside the facial window. Attenuate the too
    # pale skin locally with a soft rim, leaving the lip/scar edits readable.
    img = bpy.data.images['Kagari_DF_FacialAlbedo']
    w, h = img.size
    original = ns['kg_tex_orig'].reshape(h, w, 4)[::-1]
    arr = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy()
    y, x = np.mgrid[100:720, 0:760]
    mask = np.clip((y-100)/40,0,1)*np.clip((720-y)/60,0,1)*np.clip((760-x)/60,0,1)
    shade = np.exp(-(((x-376)/290)**2+((y-456)/215)**2)) * mask
    patch = arr[100:720, :760, :3]
    for c, gain in enumerate((.94,.895,.865)):
        patch[...,c] *= 1 - shade*(1-gain)
    arr2 = original.copy()
    arr2[100:720, :760, :3] += (patch-original[100:720,:760,:3])*mask[...,None]
    img.pixels.foreach_set(arr2[::-1].ravel()); img.update()
    # Keep the baseline iris and catchlight. Only lower the bleached
    # sclera, preserving the darker iris region without copying Goal pixels.
    eye = bpy.data.images['Kagari_DF_BrownEye']
    w, h = eye.size
    ep = ns.setdefault('kg_eye_baseline', np.array(eye.pixels[:],dtype=np.float32)).copy().reshape(h,w,4)
    ey, ex = np.mgrid[0:h,0:w]
    outside = np.clip((np.hypot(ex-126.6, ey-(h-1-127.7))-27.)/11.,0,1)
    light = np.clip((ep[...,:3].min(axis=-1)-.38)/.34,0,1)
    m = outside * light
    ep[...,:3] *= 1-m[...,None]*np.array([.10,.12,.13])
    eye.pixels.foreach_set(ep.ravel()); eye.update()
    if 'K_Hair_orig_backup' not in bpy.data.meshes:
        stats['fringe'] = _get('hair_fringe').apply()
    _pbr('MI_Eyes').inputs['Roughness'].default_value = .24
    _pbr('MI_Hair_2').inputs['Base Color'].default_value = (.018,.012,.011,1)
    _pbr('MI_Hair_2').inputs['Roughness'].default_value = .75
    return stats
