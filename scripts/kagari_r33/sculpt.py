"""Sculpt R32 against the two Face / Hood / Clasp studies with Blender 5.3."""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path

import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from PIL import Image

SOURCE = "f43ec698aba2c7c1d3239c54af62cac9de5fec453fa4880b41e4f7a893e73fcf"


def fade(a, b, v):
    x = np.clip((v-a)/(b-a), 0, 1)
    return x*x*(3-2*x)


def bell(x, width):
    return np.exp(-(x/width)**2)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)


def front(v):
    """Project millimetres into the left 768 x 1024 panel of the face study."""
    x, y, z = v.T
    s = 3423.72/(1476-z)
    return 395+x*s, 515.87+(1596-y)*s, s


def fringe(v):
    x, y, scale = front(v)
    z = v[:, 2]
    w = v.copy()
    mask = fade(61, 88, z)*fade(132, 252, y)*fade(399, 355, y)
    # Sweep the centre lock to the right, opening two windows over the brows.
    offset = 15*bell(x-410, 42) - 12*bell(x-316, 28) + 17*bell(x-474, 25)
    w[:, 0] += mask*(offset - 4.5*bell(x-369, 16))/scale
    w[:, 1] += mask*(12*bell(x-457, 42) + 8*bell(x-319, 28)
                     - 6*bell(x-353, 17) - 4*bell(x-395, 21))/scale
    w[:, 2] += mask*(2.0*bell(y-257, 48) - 2.2*bell(y-334, 44))
    # Tuck the long underlayer toward the ears, keeping the cheek wisps free.
    side = fade(90, 145, abs(x-395))*fade(7, 42, z)*bell(y-459, 104)
    w[:, 0] += np.sign(x-395)*side*(2.8-5.4*fade(48, 79, z))
    w[:, 2] -= side*3.2
    # Group the stray tips into the separated locks of the reference.
    # Move the flyaways with the clumps they were laid over in R32.
    taper = fade(177, 338, y)*fade(79, 98, z)
    w[:, 0] += taper*(3.6*bell(x-358, 23)-3.0*bell(x-292, 22))
    w[:, 1] += taper*(3.9*bell(x-334, 26) + 3.8*bell(x-431, 21))
    # Taper the heavy middle point. Feather its leading edge toward the left.
    a = fade(224, 352, y)*fade(362, 332, y)*fade(86, 100, z)
    w[:, 0] -= a*(x-401)*.104*bell(x-401, 38)
    w[:, 2] += a*1.9*bell(x-418, 35)
    # Bring secondary wisps back into the same family of curves.
    w[6236:6276, 0] -= 8*fade(212, 304, y[6236:6276])
    return w


# The piping and lining share a deformation with the outer hood. Measure the
# opening radially so that the brush moves across the seam, not along it.
def arc(points):
    x, y = np.array(points).T
    return PchipInterpolator(np.arctan2(x, 403-y), np.hypot(x, 403-y))


RIM = arc([(0, 151), (30, 149), (85, 169), (121, 194), (150, 225),
           (179, 251), (200, 274), (220, 311), (235, 379), (267, 438),
           (299, 513), (304, 568), (287, 622), (256, 667)])
GOAL = arc([(0, 156), (42, 160), (86, 176), (123, 203), (154, 238),
            (178, 275), (201, 318), (227, 374), (252, 425), (281, 482),
            (301, 533), (305, 572), (292, 615), (251, 657)])


def hood(v):
    x, y, s = front(v)
    z = v[:, 2]
    a = np.arctan2(abs(x-395), 403-y).clip(0, 2.35)
    r = np.hypot(x-395, 403-y)
    d = GOAL(a)-RIM(a)
    influence = fade(0, 48, z)*fade(2.35, 2.07, a)*bell(r-RIM(a), 78)
    w = v.copy()
    w[:, 0] += np.sign(x-395)*np.sin(a)*influence*d/s
    w[:, 1] += np.cos(a)*influence*d/s
    # Keep the rolled edge projecting in front of the temples in profile.
    w[:, 2] += influence*(3.5*bell(a-1.18, .51) - 3.1*bell(a-.1, .55))
    # Ease both cheeks of the hood into the top fold of the scarf.
    base = bell(y-630, 68)*fade(-28, 32, z)
    w[:, 0] += np.sign(x-395)*base*4.8
    w[:, 1] -= base*6
    w[:, 2] += base*5.2
    return w


def collar(v):
    # The red cowl has 21 open arcs running from clasp to clasp.
    # Smooth along each fold. Blending across rings would flatten the rolls.
    x, y, s = front(v)
    w = v.copy()
    membership = fade(712, 638, y)*fade(-105, 30, v[:, 2])
    w[:, 1] -= 12*membership
    w[:, 0] += np.sign(x-395)*membership*2
    w[:, 2] -= 3.6*membership
    # Settle the outer roll over the mantle, converging behind the two clasps.
    drop = fade(112, 273, abs(x-395))*fade(-108, 35, v[:, 2])
    w[:, 1] -= drop*(11*bell(y-716, 58)+6*bell(y-786, 44))
    w[:, 2] -= drop*5*bell(y-731, 65)
    return w


def stitching(v):
    # The two rows of leather thread sit on the velvet rolls. Preserve all
    # other hardware and the horizontal strap in this primitive.
    w = v.copy()
    w[996:1156] = collar(v[996:1156])
    w[996:1156, 2] -= 1.1
    return w


def neck(v):
    x, y, s = front(v)
    w = v.copy()
    mask = fade(823, 708, y)*fade(-14, 66, v[:, 2])
    a = abs(x-395)
    w[:, 1] += mask*(6.3*fade(30, 145, a)-1.0)
    # Small alternating ridges rolled up toward the sides of the throat.
    r = y+.0014*a*a
    w[:, 2] += mask*(2.9*bell(r-726, 11) - 3.2*bell(r-742, 10)
                     + 2.1*bell(r-756, 11) - 2.0*bell(r-776, 12)
                     - 1.7*bell(a, 6))
    return w


def comb(w, uv):
    # A guide specifies (tip, midpoint, root) in the frontal study, plus
    # half-width in pixels and lift in mm. The sparse ribbons stay separate.
    guides = {
        1269: (496, 324, 496, 461, 13, 1),
        1314: (478, 337, 488, 457, 15, 3),
        1359: (470, 319, 474, 462, 10, 1),
        1404: (405, 353, 453, 443, 13, 1.5),
        1449: (386, 364, 430, 418, 17, 2),
        1494: (388, 377, 440, 422, 22, 4),
        1539: (406, 294, 415, 414, 14, 1),
        1584: (372, 309, 405, 394, 22, 6),
        1629: (365, 333, 371, 359, 11, 1),
        1674: (381, 350, 392, 374, 20, 4),
        1719: (354, 341, 356, 350, 10, 3),
        1764: (355, 333, 364, 355, 17, 5),
        1809: (298, 318, 322, 336, 11, 2),
        1854: (291, 337, 313, 329, 17, 5),
        1899: (283, 329, 310, 324, 12, 3),
        1944: (294, 314, 309, 325, 13, 2),
        1989: (250, 301, 276, 301, 11, 1),
        2034: (259, 336, 288, 308, 14, 2),
    }
    for start, count, tip in [(8466, 11, 306), (8499, 9, 295), (8526, 9, 324)]:
        arc = slice(start, start+count*3)
        t = np.repeat(np.linspace(0, 1, count), 3)
        axis = np.tile([-1, 0, 1], count)
        px = 340+(tip-340)*t**1.3+axis*4.8*(1.03-t)
        py = 159+161*t
        depth = 88+15*np.sin(t*2.93)-5*t
        step = (1476-depth)/3423.72
        w[arc] = np.column_stack(((px-395)*step, 1596-(py-515.87)*step, depth))
    for start, (tx, ty, mx, rx, width, lift) in guides.items():
        lock = w[start:start+45].reshape(9, 5, 3)
        roots = lock[-1].copy()
        # Sample a quadratic arc from the root down to a narrow, split tip.
        t = np.linspace(1, 0, 9)[:, None]
        a = np.linspace(-1, 1, 5)[None, :]
        thick = np.interp(t, [0, .25, .48, .72, .88, 1], [.85, 1, .98, .71, .32, .026])
        ox = rx*(1-t)**2 + (4*mx-rx-tx)*t*(1-t)+tx*t*t
        x = ox+a*width*thick
        y = 128 + t*(ty-128) + 2*a*thick + .6*a
        z = np.interp(t, [0, .125, .25, .375, .5, .625, .75, .875, 1],
                      [68, 85, 96, 102, 105, 106, 105, 103, 99])
        z = z + lift - .00128*(x-395)**2 - 1.9*a*a*thick
        step = (1476-z)/3423.72
        lock[:, :, 0] = (x-395)*step
        lock[:, :, 1] = 1596-(y-515.87)*step
        lock[:, :, 2] = z
        lock[-1] = roots
        # Restrict each lock to a different strip of the existing fibre atlas.
        uv[start:start+45, 0] = .024+(start//45*37 % 63)*.01+np.tile(np.linspace(.26, .0, 5), 9)


def deform(v, n, t, field, label, uv):
    w = field(v)
    if field is collar:
        # Ends at the clasp are separate so they must never wrap.
        rings = np.argsort(uv[:1113, 1], kind="stable").reshape(21, 53)
        indices = np.take_along_axis(rings, np.argsort(uv[rings, 0]), axis=1)
        assert np.ptp(uv[indices, 1], axis=1).max() < .0001
        smooth = gaussian_filter1d(w[indices], 1.08, axis=1, mode='nearest')
        w[indices] += .65*(smooth-w[indices])
    if field is fringe:
        comb(w, uv)
    data = bpy.data.meshes.new(label)
    data.from_pydata(v[:, [0, 2, 1]]*[.001, -.001, .001], [], t.tolist())
    coords = np.ascontiguousarray(w[:, [0, 2, 1]]*[.001, -.001, .001], dtype='f')
    data.vertices.foreach_set('co', coords.ravel())
    data.update()
    if data.validate():
        raise ValueError("Invalid edited geometry in "+label)
    data.vertices.foreach_get('co', coords.ravel())
    result = coords[:, [0, 2, 1]]*[1, 1, -1]
    # Inverse transpose of the local brush gradient preserves split normals.
    jac = np.stack([(field(v+step)-field(v-step))/.02 for step in .01*np.eye(3)], axis=1)
    if np.linalg.det(jac).min() < .1:
        raise ValueError("Brush folds back in "+label)
    normals = unit(np.linalg.solve(jac, n[..., None])[..., 0])
    if field is collar:
        geometric = np.empty_like(coords)
        data.vertices.foreach_get('normal', geometric.ravel())
        normals[:1113] = unit(.25*normals[:1113]+.75*geometric[:1113, [0, 2, 1]]*[1, 1, -1])
    if field is fringe:
        x, y, s = front(w)
        soft = fade(44, 90, w[:, 2])*fade(141, 223, y)*fade(404, 358, y)
        flow = unit((w-[0, 1670, -12])*[1, .65, 1])
        for i in range(1269, 2079, 45):
            lock = w[i:i+45].reshape(9, 5, 3)
            tangent = np.gradient(lock, axis=0).reshape(-1, 3)
            width = np.gradient(lock, axis=1).reshape(-1, 3)
            normals[i:i+45] = unit(np.cross(width, tangent))
        for start, count in [(8466, 11), (8499, 9), (8526, 9)]:
            section = slice(start, start+count*3)
            normals[section] = flow[section]
        weight = (.65*soft*fade(-.38, .36, (flow*normals).sum(1)))[:, None]
        normals = unit((1-weight)*normals + weight*flow)
    bpy.data.meshes.remove(data)
    print(label, "affected vertices", int((np.linalg.norm(w-v, axis=1)>.001).sum()))
    return result, normals


def fabric(uv):
    """Weave a burgundy twill, centre seam and individual saddle stitches."""
    size = 1536
    origin, span = np.array([.56, .325]), np.array([.44, .464])
    uv[:] = (uv-origin)/span
    y, x = np.mgrid[:size, :size].astype('f')
    u = origin[0]+(x+.5)*span[0]/size
    v = origin[1]+(y+.5)*span[1]/size
    rng = np.random.default_rng(3301)
    grain = rng.standard_normal(x.shape, dtype='f')
    slub = gaussian_filter(grain, (1.9, .61))*4
    drift = gaussian_filter(grain, 8)*27
    # Stitches follow the registered edge as it rolls away from the camera.
    mid = .7795
    steps = np.arange(19)*.00645
    left = [.710, .707, .709, .715, .726, .738, .741, .738, .731, .711,
            .693, .684, .687, .694, .699, .707, .713, .716, .718]
    right = [.710, .709, .716, .725, .735, .741, .743, .738, .728, .713,
             .696, .684, .687, .694, .699, .707, .713, .716, .718]
    margin = PchipInterpolator(np.r_[-steps[:0:-1], steps], left[:0:-1]+right)
    d = (v-margin(np.clip(u-mid, -steps[-1], steps[-1])))*size/span[1]
    crest = abs(u-mid)*size/span[0]
    line = (u-mid)/.0052
    tip = (line % 1-.5)*2
    stitch = fade(.98, .63, abs(tip))*bell(d-1.9*tip, 4.5)
    trough = bell(d, 8.8)
    warp = (x*.89+y*.46+.39*drift+.20*slub)*2*np.pi/5.6
    weft = (y*.89-x*.46+.28*drift+.21*slub)*2*np.pi/5.6
    step = np.cos((warp-weft)/3)
    thread = np.cos(warp)*(.5+.45*step)+np.cos(weft)*(.5-.45*step)
    pile = 1.8*thread+.49*step+.54*grain+.66*slub
    seam = bell(crest, 2.9)
    ridge = bell(crest-7, 4)
    rim = bell(v-.764, .008)
    tone = 68+10*pile+4.2*drift-27*trough+6*bell(d-11, 5)+10*rim+15*ridge-42*seam
    tone *= .94+.06*np.cos(.14*crest)*bell(crest, 38)
    wine = tone[..., None]*[1., .262, .307]+[0, 1, 3]
    gold = (141+12*slub+6*grain+25*bell(d+1, 2))[..., None]*[1., .65, .41]
    mask = (stitch*(1-.95*seam))[..., None]
    colour = wine*(1-mask)+gold*mask
    relief = .30*pile+1.05*ridge-2.7*seam-.9*trough+2.25*stitch+.75*rim
    dy, dx = np.gradient(relief)
    normal = np.stack((-dx, dy, np.ones_like(dx)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    return {15: colour, 35: 127.5+127.5*normal}


def replace_charts(doc, buf, charts):
    # Replace only the two dedicated hood images. Keep all accessor indices
    # stable, including the sparse morph targets and animation tracks.
    replacements = {}
    for i, rgb in charts.items():
        stream = io.BytesIO()
        pixels = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8'))
        if i == 15:
            pixels = pixels.quantize(colors=192, dither=Image.Dither.NONE)
        pixels.save(stream, 'PNG', compress_level=4)
        image = doc['images'][i]
        image['name'] = 'R33_Hood' if i == 15 else 'R33_Hood_Normal'
        replacements[image['bufferView']] = stream.getvalue()
    result = bytearray()
    for i, view in enumerate(doc['bufferViews']):
        offset = view.get('byteOffset', 0)
        blob = replacements.get(i, buf[offset:offset+view['byteLength']])
        result.extend(bytes(-len(result) % 4))
        view.update(byteOffset=len(result), byteLength=len(blob))
        result.extend(blob)
    result.extend(bytes(-len(result) % 4))
    doc['buffers'][0]['byteLength'] = len(result)
    return result


def build(source, dest):
    src = source.read_bytes()
    if hashlib.sha256(src).hexdigest() != SOURCE:
        raise ValueError("Expected the original R32 GLB")
    size = struct.unpack_from('<I', src, 12)[0]
    doc = json.loads(src[20:20+size])
    buf = bytearray(src[28+size:])

    def array(i):
        ac = doc['accessors'][i]
        view = doc['bufferViews'][ac['bufferView']]
        offset = view.get('byteOffset', 0)+ac.get('byteOffset', 0)
        dtype = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[ac['componentType']]
        cols = dict(VEC3=3, VEC2=2, SCALAR=1)[ac['type']]
        assert 'byteStride' not in view
        return np.frombuffer(buf, dtype, ac['count']*cols, offset).reshape(-1, cols)

    for m, j, field in [(9, 0, fringe), (11, 0, hood), (11, 1, hood), (11, 3, hood),
                        (6, 0, collar), (6, 1, neck), (6, 2, stitching)]:
        mesh = doc['meshes'][m]
        p = mesh['primitives'][j]
        a = p['attributes']
        pos, normal = array(a['POSITION']), array(a['NORMAL'])
        triangles = array(p['indices']).reshape(-1, 3)
        pos[:], normal[:] = deform(pos.astype(float)*1000, normal, triangles, field,
                                   mesh['name']+' / '+str(j), array(a['TEXCOORD_0']))
        if not np.isfinite(pos).all() or not np.isfinite(normal).all():
            raise ValueError("Non-finite mesh")
        ac = doc['accessors'][a['POSITION']]
        ac.update(min=pos.min(0).tolist(), max=pos.max(0).tolist())

    hood_uv = doc['meshes'][11]['primitives'][0]['attributes']['TEXCOORD_0']
    buf = replace_charts(doc, buf, fabric(array(hood_uv)))
    mats = doc['materials']
    for i, rgb in [(10, [.73, .78, .82]), (19, [.69, .72, .71]), (43, [.155, .166, .175])]:
        mats[i]['pbrMetallicRoughness']['baseColorFactor'] = rgb+[1.]
    mats[19]['normalTexture']['scale'] = .74
    mats[18]['pbrMetallicRoughness']['roughnessFactor'] = .45
    doc['asset']['generator'] = 'ASH Asset Lab / Kagari R33 / R32 fde318cf'
    header = json.dumps(doc, separators=(',', ':'), allow_nan=False).encode()
    header += b' '*(-len(header) % 4)
    dest.parent.mkdir(exist_ok=True, parents=True)
    with dest.open('wb') as f:
        f.write(struct.pack('<4s4I', b'glTF', 2, 28+len(header)+len(buf), len(header), 1313821514))
        f.write(header)
        f.write(struct.pack('<I4s', len(buf), b'BIN\0'))
        f.write(buf)
    print('R33 SHA-256', hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('dest', type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.dest.resolve():
        parser.error("Choose a separate output file")
    build(args.source, args.dest)
