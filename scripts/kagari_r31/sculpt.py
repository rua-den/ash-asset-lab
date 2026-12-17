"""Reproduce the R31 eye and lip edit on the archived R30 GLB."""
import argparse
import hashlib
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter as blur, map_coordinates
from scipy.sparse import coo_matrix

GOAL = (Path(__file__).resolve().parents[2] / "docs/art/characters/kagari"
        / "reference-v1.2/03_Details/01_Face_Hood_Clasp.png")
EXPECTED = "8a33c8813ef0c7184da5f61983da4141376d7bcb67ddd04fc59f04e7c89eb0d4"


def build(source, output):
    """Edit the R30 mesh and texture buffers in memory."""
    src = source.read_bytes()
    if hashlib.sha256(src).hexdigest() != '590d85781f9c15570963c9d2158ec48eaebe514e48bc6f929c864d6ba6356bab':
        raise ValueError('Unexpected source hash')
    n = struct.unpack_from('<I', src, 12)[0]
    g = json.loads(src[20:20 + n])
    bin0 = src[28 + n:]
    buf = bytearray(bin0)

    def get(i):
        a = g['accessors'][i]
        v = g['bufferViews'][a['bufferView']]
        d = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1', 5122: '<i2'}[a['componentType']]
        m = dict(VEC3=3, VEC4=4, SCALAR=1, VEC2=2, MAT4=16)[a['type']]
        return np.ndarray((a['count'], m), dtype=d, buffer=buf, offset=v.get('byteOffset', 0) + a.get('byteOffset', 0), strides=(v.get('byteStride', np.dtype(d).itemsize * m), np.dtype(d).itemsize)).copy()

    def img(i):
        v = g['bufferViews'][g['images'][i]['bufferView']]
        o = v.get('byteOffset', 0)
        return Image.open(io.BytesIO(buf[o:o + v['byteLength']]))
    meshes = g['meshes']
    mats = g['materials']

    def attrs(m, j=0):
        p = meshes[m]['primitives'][j]
        return (get(p['attributes']['POSITION']), get(p['indices']).reshape(-1, 3), get(p['attributes']['TEXCOORD_0']))

    def putraw(b, target=None):
        buf.extend(bytes(-len(buf) % 4))
        o = len(buf)
        buf.extend(b)
        v = {'buffer': 0, 'byteOffset': o, 'byteLength': len(b)}
        if target:
            v['target'] = target
        g['bufferViews'].append(v)
        return len(g['bufferViews']) - 1

    def put(a, idx=None, box=False, indices=False):
        a = np.ascontiguousarray(a)
        a = a.reshape(-1, 1) if indices else a
        if idx == None:
            idx = len(g['accessors'])
            g['accessors'].append({})
        ac = g['accessors'][idx]
        ac['bufferView'] = putraw(a.tobytes(), 34963 if indices else 34962)
        ac.pop('byteOffset', None)
        ac['type'] = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[a.shape[1]]
        ac['count'] = len(a)
        ac['componentType'] = {np.dtype('float32'): 5126, np.dtype('uint32'): 5125, np.dtype('uint16'): 5123, np.dtype('uint8'): 5121}[a.dtype]
        if box or 'max' in ac:
            ac['min'] = a.min(0).tolist()
            ac['max'] = a.max(0).tolist()
        return idx

    def update(m, k, a, j=0):
        p = meshes[m]['primitives'][j]
        i = p['attributes'][k]
        put(a.astype(get(i).dtype), i, k == 'POSITION')

    def pic(i, pixels, label):
        if isinstance(pixels, np.ndarray):
            pixels = Image.fromarray(np.uint8(np.clip(pixels, 0, 255)))
        bio = io.BytesIO()
        pixels.save(bio, format='PNG', compress_level=3)
        g['images'][i] = {'name': 'R31_' + label, 'bufferView': putraw(bio.getvalue()), 'mimeType': 'image/png'}

    def norm(a):
        return a / np.maximum(1e-13, np.linalg.norm(a, axis=-1, keepdims=True))

    def normals(v, t, old=None, weld=True):
        if weld:
            ix = np.unique(np.round(v * 1000000.0).astype('int32'), axis=0, return_inverse=True)[1].ravel()
        else:
            ix = np.arange(len(v))
        a, b, c = v[t].transpose(1, 0, 2)
        cr = np.cross(b - a, c - a)
        acc = np.zeros_like(v, dtype=float)
        for j in range(3):
            l = norm(v[t[:, (j + 1) % 3]] - v[t[:, j]])
            r = norm(v[t[:, (j + 2) % 3]] - v[t[:, j]])
            np.add.at(acc, ix[t[:, j]], norm(cr) * np.arccos((l * r).sum(1).clip(-1, 1))[:, None])
        nn = norm(acc[ix])
        z = np.linalg.norm(nn, axis=1) < 0.01
        if old is not None:
            nn[z] = old[z]
        else:
            nn[z] = [0, 1, 0]
        return nn

    def write(dest):
        # Keep the original accessor numbering, animations, inverse binds and all motion payloads.
        used = {a['bufferView'] for a in g['accessors'] if 'bufferView' in a} | {im['bufferView'] for im in g['images']}
        for a in g['accessors']:
            if 'sparse' in a:
                used.update((a['sparse'][k]['bufferView'] for k in ('indices', 'values')))
        views = []
        nb = bytearray()
        ids = {}
        for i in sorted(used):
            o = g['bufferViews'][i].copy()
            s = o.get('byteOffset', 0)
            nb.extend(bytes(-len(nb) % 4))
            o['byteOffset'] = len(nb)
            nb.extend(buf[s:s + o['byteLength']])
            ids[i] = len(views)
            views.append(o)
        for a in g['accessors'] + g['images']:
            if 'bufferView' in a:
                a['bufferView'] = ids[a['bufferView']]
            if 'sparse' in a:
                for k in ('indices', 'values'):
                    field = a['sparse'][k]
                    field['bufferView'] = ids[field['bufferView']]
        g['bufferViews'] = views
        g['buffers'][0]['byteLength'] = len(nb)
        g['asset']['generator'] = 'ASH Asset Lab / Kagari R31 / R30 / R29 / R28-V2 0bf5385'
        j = json.dumps(g, separators=(',', ':'), allow_nan=False).encode()
        j += b' ' * (-len(j) % 4)
        nb += bytes(-len(nb) % 4)
        Path(dest).write_bytes(struct.pack('<4s4I', b'glTF', 2, 28 + len(j) + len(nb), len(j), 1313821514) + j + struct.pack('<I4s', len(nb), b'BIN\x00') + nb)

    def sm(l, h, x):
        t = np.clip((x - l) / (h - l), 0.0, 1.0)
        return t * t * (3 - 2 * t)

    def e(x, w=1.0):
        return np.exp(-(x / w) ** 2)

    def relax(v, t):
        idx = np.unique(np.round(v * 1000000.0), axis=0, return_inverse=True)[1].ravel()
        j = idx[t.ravel()]
        k = idx[t[:, [1, 2, 0]].ravel()]
        a = coo_matrix((np.ones(len(j)), (j, k)), shape=(len(v), len(v))).tocsr()
        a = a + a.T
        a.data[:] = 1
        count = a.sum(axis=1).A.ravel().clip(1)

        def smooth(b):
            u = np.zeros_like(b)
            np.add.at(u, idx, b)
            u /= np.bincount(idx, minlength=len(v)).clip(1)[:, None]
            return (a @ u / count[:, None])[idx]
        return smooth

    def patch(i, d):
        return np.array(img(i).convert('RGB'), dtype=d)

    def sample(d, x, y):
        return np.stack([map_coordinates(d[:, :, k], [y, x], order=1, mode='nearest') for k in range(3)], axis=-1)

    def scalar(s):
        return np.asarray(s)[..., None]

    def screen(v):
        x, y, z = v.T * 1000.0
        k = 1120 * 1420 / 437 / (1476 - z)
        return np.column_stack([x * k / 1.063 + 395, ((1596 - y) * k + 154) / 1.063 + 371])
    # Right half of the image, mirrored around x=395. Pixel units at original resolution.
    upper = [[436.4, 385.2], [440, 380.4], [445, 374.2], [450, 368.3], [455, 364.4], [460, 361.2], [465, 359.3], [470, 358.1], [475, 357.6], [480, 358.1], [485, 359.2], [490, 360.65], [495, 362.55], [500, 365.25], [505, 368.25], [510.4, 371.8]]
    lower = [[436.4, 385.2], [441, 384.25], [447, 383.65], [452, 383.95], [458, 384.95], [466, 385.9], [475, 386.4], [481, 385.8], [490, 383.95], [496, 381.4], [502, 377.8], [507, 374.1], [510.4, 371.8]]
    fold = [[440, 375.8], [449, 363.7], [460, 354.4], [470, 350.7], [481, 349], [492, 350.2], [501, 353.3], [511, 360.2], [520, 366.8]]
    top = [[341, 536.1], [350, 533.6], [356, 530.15], [365, 523.35], [373, 516.9], [381, 511.8], [386.2, 510.1], [391, 511.45], [397, 513.35], [401.2, 512.2], [408.2, 510.4], [414, 512.15], [421.8, 517.4], [431, 524.6], [440, 532.15], [446, 534.65], [451, 535.85]]
    line = [[341, 536.1], [350, 536.55], [355, 536.1], [363, 534.6], [374, 532.15], [382, 531.0], [389, 531.65], [396, 532.7], [401.5, 532.0], [411.8, 530.85], [423.8, 532.55], [435, 535.2], [441.5, 536.25], [451, 535.85]]
    bottom = [[341, 536.1], [350, 537.8], [355, 541.2], [362, 546.55], [372, 552.8], [384, 557.25], [395.8, 558.25], [406, 557.5], [419, 553.1], [429.5, 547.65], [439, 541.35], [445, 537.8], [451, 535.85]]
    iris = [[314.9, 369.65], [474.65, 369.65]]
    radius = 15.68
    pupil = 5.45

    def path(t, x):
        xx, yy = np.array(t).T
        return PchipInterpolator(xx, yy)(np.clip(x, xx.min(), xx.max()))

    def coords(m):
        v, t, u = attrs(m)
        n = get(meshes[m]['primitives'][0]['attributes']['NORMAL'])
        return (v, t, u, n)

    def uvfield(v, t, uv, box, size):
        # Rasterise a 3D surface into its own UV chart, storing coordinates on the reference plane.
        x0, y0, x1, y1 = box
        yy, xx = np.mgrid[y0:y1, x0:x1].astype('f')
        s = screen(v)
        sc = s[t]
        gr = uv[t] * size - [x0 + 0.5, y0 + 0.5]
        a, b, c = gr.transpose(1, 0, 2)
        l1 = b - a
        l2 = c - a
        d = l1[:, 0] * l2[:, 1] - l1[:, 1] * l2[:, 0]
        mxx = np.ceil(gr.max(1)).astype(int) + 1
        low = np.floor(gr.min(1)).astype(int)
        h, w = yy.shape
        arr = np.zeros((h, w, 2), 'f')
        for j in np.flatnonzero((abs(d) > 1e-07) & (mxx[:, 0] > 0) & (mxx[:, 1] > 0) & (low[:, 0] < w) & (low[:, 1] < h)):
            left, top0 = np.maximum(0, low[j])
            right, bot = np.minimum(mxx[j], [w, h])
            dx = np.arange(left, right)[None, :] - a[j, 0]
            dy = np.arange(top0, bot)[:, None] - a[j, 1]
            q = (dx * l2[j, 1] - dy * l2[j, 0]) / d[j]
            r = (l1[j, 0] * dy - l1[j, 1] * dx) / d[j]
            hit = (q >= -0.0001) & (r >= -0.0001) & (q + r <= 1.0001)
            if not np.any(hit):
                continue
            region = arr[top0:bot, left:right]
            reg = sc[j]
            region[hit] = reg[0] + q[hit, None] * (reg[1] - reg[0]) + r[hit, None] * (reg[2] - reg[0])
        return (arr[:, :, 0], arr[:, :, 1])

    def move():
        # Correct the skin and liner at the lid margin. Leave eyeball and brow shapes intact.
        oldtop = [[436, 383.6], [442, 378], [448, 371], [451, 369], [457, 362], [463, 357.35], [470, 356.8], [475, 356.95], [481, 357.8], [488, 359.4], [495, 362], [502, 365.3], [508, 368.3], [511, 370.3]]
        oldlow = [[436, 383.9], [442, 389], [449, 388], [459, 387.2], [465, 387.3], [475, 387.8], [481, 387.2], [490, 385.1], [496, 382], [502, 377.9], [508, 372.7], [511, 370.4]]
        for m in [0, 21]:
            v, t, u, n = coords(m)
            X, Y = screen(v).T
            A = abs(X - 395) + 395
            z = v[:, 2].astype(float) * 1000
            k = 1120 * 1420 / 437 / (1476 - z) / 1.063
            mask = sm(422, 437, A) * sm(541, 519, A) * sm(329, 350.7, Y) * sm(408, 392, Y) * sm(27, 54, z)
            up = path(oldtop, A)
            lo = path(oldlow, A)
            ratio = sm(up + 0.17 * (lo - up) - 0.35, lo - 0.18 * (lo - up) + 0.45, Y)
            upperdelta = path(upper, A) - up
            lowerdelta = path(lower, A) - lo
            if m == 21:
                # Close the residual gap behind the upper lash strip toward the outer canthus.
                correction = 4.18 * e(A - 488, 16.5) + 1.42 * e(A - 498, 6.6) + 0.86 * e(A - 475, 6.5) + 1.05 * e(A - 452, 4.9)
                upperdelta += correction * e(Y - up + 2.5, 11.5)
            if m == 0:
                # Thin the outer wing slightly and lower the overly long eyelash tips.
                ratio = sm(379, 386, Y)
                upperdelta += 2.38 * e(A - 525, 9) + 0.8 * e(A - 503, 16)
                upperdelta += 1.0 * sm(0, 4.3, up - Y) * e(A - 477, 21)
                lowerdelta += 0.9
                mask[Y < 344.5] = 0.0
            dy = mask * ((1 - ratio) * upperdelta + ratio * lowerdelta)
            dy += mask * (1.22 * e(A - 436, 3.2) * e(Y - 383, 4.9) - 0.58 * e(A - 464, 10) * e(Y - 384, 6))
            dx = mask * np.sign(X - 395) * (-0.8 * e(A - 511, 7.7) + 0.3 * e(A - 441, 8))
            dz = mask * (0.57 * e(Y - lo, 3.4) * e(A - 470, 23) + 0.42 * e(Y - up, 3.5) * e(A - 466, 12))
            if m == 0:
                dz *= 0.74
            w = v.astype(float).copy()
            w[:, 1] -= dy / (k * 1000)
            w[:, 0] += dx / (k * 1000)
            w[:, 2] += dz / 1000
            if m == 0:
                # Keep existing topology, comb the lash roots to follow the reference arch.
                idx = np.arange(len(X))
                lash = (idx < 115) | (idx >= 215) & (idx < 330)
                D = Y + dy - path(upper, A)
                # Thin the heavy kink near the inner corner. Keep the outer liner continuous.
                w[:, 1] -= lash * (e(A - 451, 5.8) * np.clip(-D * 0.64, 0, 5.85) + 1.31 * e(A - 457, 5.6)) / (k * 1000)
                w[:, 1] += lash * 0.78 * e(A - 502, 5.6) / (k * 1000)
                w[:, 2] += lash * 0.00077 * e(A - 485, 19.0)
                # The lower lashes on the original mesh are doubled. Merge the clumps into tapered tufts.
                for i in range(430, 1306, 6):
                    ix = np.arange(i, i + 6)
                    if np.mean(Y[ix]) < 379:
                        continue
                    xm = w[ix, 0].mean()
                    ym = w[ix, 1].mean()
                    rad = (w[ix, 1].max() - w[ix, 1]) / (np.ptp(w[ix, 1]) + 1e-09)
                    w[ix, 0] = xm + (w[ix, 0] - xm) * (0.77 - 0.365 * rad) + np.sign(xm) * 0.00092 * rad * sm(459, 494, A[ix])
                    w[ix, 1] = ym + (w[ix, 1] - ym) * 1.06 + 0.00021
                    w[ix, 2] -= 0.00024
            if m == 21:
                # Recenter the vermilion and sculpt the two lobes and tubercle using the sketched seam.
                lat = X - 395
                lipmask = sm(323, 346, X) * sm(467, 445, X) * sm(491, 512, Y) * sm(578, 552, Y) * sm(55, 78, z)
                oldline = 535.5 - 1.4 * e(abs(lat) - 16, 10) + 1.96 * np.minimum(abs(lat) / 55, 1) ** 1.9
                d = Y - oldline
                new = path(line, X)
                move = lipmask * ((new - oldline) * e(d, 17) - 1.53 * e(d - 18, 10) * e(lat, 25))
                w[:, 1] -= move / (k * 1000)
                w[:, 0] += 0.00046 * lipmask * e(lat, 44)
                dep = lipmask * (0.37 * e(d + 10, 8) + 0.65 * e(d + 6, 6) * e(abs(lat) - 14, 10) - 0.58 * e(d, 2.85) - 1.07 * e(d - 10, 8) * e(lat, 36) + 0.83 * e(d - 20, 8) * e(lat, 29) + 1.71 * e(d - 29, 8) * e(lat, 39))
                w[:, 2] += dep * 0.001
                S = relax(v, t)
                modify = (lipmask > 1e-05) | (mask > 1e-05)
                nn = normals(w, t, n)
                for _ in range(3):
                    a = 0.46 * lipmask + 0.07 * mask
                    nn = norm(nn + scalar(a) * (S(nn) - nn))
                n[modify] = norm(n + scalar(np.clip(0.76 * lipmask + 0.29 * mask, 0, 1)) * (nn - n))[modify]
                update(m, 'NORMAL', n)
            update(m, 'POSITION', w)

    def eyes():
        # New independent UV charts preserve a common catchlight direction on the two eyes.
        v, t, u, n = coords(1)
        sz = 768
        uv = u.copy()
        uv[:, 0] = (u[:, 0] + (v[:, 0] > 0)) / 2
        atlas = np.empty((sz, sz * 2, 3), 'f')
        for j in range(2):
            X, Y = uvfield(v, t[np.all((v[t, 0] > 0) == bool(j), axis=1)], u, (0, 0, sz, sz), sz)
            ix, iy = iris[j]
            x = X - ix
            y = Y - iy
            r = np.hypot(x, y)
            a = np.arctan2(y, x)
            rng = np.random.default_rng(444 + j)
            grain = blur(rng.normal(size=a.shape), 0.75) * 2.2
            A = np.abs(X - 395) + 395
            # Subtle upper lid occlusion and pink at the limbus and canthus.
            f = np.zeros((*r.shape, 3), 'f')
            f[:] = [92, 76, 72]

            def dye(k, c):
                f[:] += scalar(k) * (np.asarray(c, dtype='f') - f)

            def light(k, c):
                f[:] += scalar(k) * np.array(c, dtype='f')
            light(e(x, 33) * e(y - 5, 14), [30, 26, 25])
            shadow = Y - path(upper, A)
            light(e(shadow - 1.2, 7), [-34, -26, -23])
            light(e(A - 452, 6.5) * e(Y - 377, 7), [9, 14, 14])
            light(e(A - 442, 9.4) * e(Y - 380, 8), [9, -18, -16])
            light(e(A - 504, 6) * e(Y - 373, 6), [-17, -21, -25])
            # fine radial fibers with a warm band below the pupil
            ir = sm(radius + 0.36, radius - 0.36, r)
            dye(ir, [53, 34, 27])
            light(ir * sm(-9, 10, y), [25, 13, 8])
            phase = a + 0.029 * np.sin(17 * a + 0.24 * r) + 0.003 * r
            rays = np.sin(67 * phase + 0.1 * r) + np.sin(111 * a + 0.54 * r) + np.cos(27 * a + 0.21 * r) + np.cos(45 * phase - 0.32 * r)
            light(ir * e(r - 9.8, 5.4) * (rays * 0.71 + grain * 1.33), [6, 4.2, 2.62])
            light(ir * e(r - 7.9 - 0.41 * np.cos(a * 13), 1.03), [8, 5, 3])
            dye(sm(radius - 3.1, radius - 0.26, r) * ir, [25, 16, 16])
            dye(sm(pupil + 1.0, pupil - 0.82, r), [15, 10, 9])
            light(ir * sm(0.6, -11, y), [-5, -3, 0])
            light(ir * e(y + 6.5, 6.3), [7, 5, 6])
            dye(0.87 * e(x + 1.57 - 0.24 * (y + 4.04), 0.86) * e(y + 4.69, 1.06), [246, 228, 210])
            dye(0.93 * e(x - 0.11, 0.83) * e(y + 5.05, 0.96), [250, 233, 221])
            dye(0.7 * e(x - 1.92, 0.85) * e(y + 4.56, 0.99), [247, 230, 214])
            dye(0.45 * e(x + 3.52, 0.58) * e(y + 3.96, 0.75), [218, 198, 179])
            dye(0.17 * e(x - 0.91, 3.37) * e(y + 4.82, 0.85), [197, 185, 180])
            light(ir * e(r - 12.4, 4.25) * sm(0.17, -8.85, y), [-6, -4, -2])
            light(ir * sm(-10, 4, y) * sm(18, 14, r) * e(r - 9.7, 4.2), [0.85, 2.2, 2.63])
            # Warm lacrimal corner. It shades only the globe, under the lid mesh.
            duct = sm(450.1, 444.2, A + 0.14 * (Y - 380)) * sm(370.5, 376.8, Y)
            dye(duct, [94, 56, 50])
            light(duct * e(A - 444.5, 1.7) * e(Y - 380.75, 0.81), [91, 79, 76])
            atlas[:, j * sz:(j + 1) * sz] = f
        pic(1, atlas, 'Iris_chestnut')
        update(1, 'TEXCOORD_0', uv)
        mats[1]['pbrMetallicRoughness']['roughnessFactor'] = 0.33
        mats[1]['extensions']['KHR_materials_specular']['specularFactor'] = 0.046
        mats[1]['name'] = 'KGR_R31_Iris'

    def finish():
        # Only change the skin in the immediate eye and mouth patches. All other texels survive.
        src = GOAL.read_bytes()
        if hashlib.sha256(src).hexdigest() != 'e2d9cf1e223f30049abd7cd5125944d2d232748d0fe9d04cd5c946bc1eadb484':
            raise ValueError('Unexpected source hash')
        ref = np.asarray(Image.open(io.BytesIO(src)).convert('RGB'), dtype='f')[:655, :700, :3]
        rng = np.random.default_rng(110)
        v, t, u, n = coords(21)
        diffuse = patch(26, 'f')
        rough = patch(40, 'f')
        normal = patch(25, 'f')
        for key, rect in [('eyes', (100, 753, 1180, 1123)), ('lips', (373, 1326, 913, 1653))]:
            i, j, right, bt = rect
            sl = np.s_[j:bt, i:right]
            X, Y = uvfield(v, t, u, rect, 2048)
            refskin = sample(ref, X - 0.5, Y - 0.5)
            d = diffuse[sl]
            orig = d.copy()
            R = rough[sl][:, :, 1]
            A = abs(X - 395) + 395
            noise = rng.normal(size=X.shape).astype('f')
            grain = blur(noise, 0.82) * 2.88

            def lerp(k, q):
                d[:] += scalar(k) * (np.asarray(q, dtype='f') - d)

            def tint(k, q):
                d[:] += scalar(k) * np.array(q, dtype='f')
            if key == 'eyes':
                # Define waterline, subtarsal tint, upper lid crease and the edge of the liner.
                up = path(upper, A)
                lo = path(lower, A)
                cr = path(fold, A)
                low = Y - lo
                high = Y - up
                dd = Y - cr
                mix = sm(416, 442, A) * sm(531, 507, A) * sm(337, 352, Y) * sm(414, 396, Y)
                over = sm(-7.1, -2.1, dd) * sm(9, 2.5, low) * sm(430, 441, A) * sm(523, 508, A)
                rim = sm(1.1, 3.4, low) * sm(11, 5.2, low)
                under = sm(432, 449, A) * sm(513, 500, A)
                # The fold is registered individually on the eyelid. Suppress all iris detail on the skin.
                yy = np.where(Y < 0.5 * (up + lo), np.minimum(up - 2.65, Y), np.maximum(lo + 1.4, Y))
                s = sample(ref, X - 0.5, yy - 0.5)
                lerp(mix * 0.72, s * [0.895, 0.884, 0.88] + [12, 8, 7])
                lerp(over * sm(up + 3, up - 1, Y) * 0.72, [91, 53, 43])
                tint(e(dd, 0.96) * under, [-38, -30, -24])
                tint(e(dd - 2, 1.64) * under, [14, 12, 9])
                lerp(sm(-6, -3, high) * sm(5, 1, high) * under * 0.78, [38, 18, 16])
                lerp(e(low - 0.55, 1.22) * under * 0.79, [130, 77, 68])
                tint(e(low - 1.12, 0.57) * under, [23, 20, 16])
                tint(e(low - 4.1, 0.92) * under, [-16, -16, -13])
                tint(e(low - 8.1, 2.3) * under, [3.5, 2.3, 1.8])
                lerp(e(A - 440, 6.65) * e(Y - 384, 3.4) * 0.79, [82, 35, 27])
                tint(e(A - 448, 2.4) * e(Y - 383.3, 0.72), [31, 23, 20])
                # Warm depth along the inside of the eyelid. Refine the crease and waterline.
                tint(e(dd, 0.87) * sm(438, 459, A) * sm(513, 502, A), [-37, -29, -25])
                tint(e(dd - 1.98, 1.57) * under, [13, 11, 10])
                tint(e(low - 1, 1.95) * under, [-24, -17, -15])
                tint(e(low - 2.6, 0.74) * under, [9, 6.5, 5.2])
                tint(e(low - 14, 8.4) * under, [-18, -19, -19])
                tint(e(A - 445, 3.78) * e(Y - 382, 0.87), [38, 29, 22])
                # taper tiny lower lash roots into skin
                q = (A - 451 - 0.51 * low) / 4.35
                tint(e((q + 0.5) % 1 - 0.5, 0.126) * e(low - 5.4, 2.45) * sm(442, 464, A) * sm(505, 497, A), [-19, -16, -14])
                tint(e(low - 7.3, 4.3) * under, [-12, -6, -6])
                taper = sm(442, 460, A) * sm(507, 494, A) * sm(3, 4.5, low) * sm(10.6, 6.25, low)
                vq = (A - 0.34 * low - 0.022 * (A - 470) * low + 0.11 * np.cos(A)) / 4.72
                tint(taper * e((vq + 0.5) % 1 - 0.5, 0.106), [-42, -32, -30])
                tint(e(high - 0.65, 4.7) * under, [10, 6, 4])
                tint(e(dd - 2.2, 2.2) * under, [-30, -17, -16])
                tint(e(low - 4, 2.72) * under, [6, 7, 7])
                tint(e(low - 15, 7.65) * under, [-16, -12, -11])
                tint(grain * mix, [1.82, 1.46, 1.16])
                R[:] += mix * (184 - 49 * e(low - 0.94, 1.7) + noise * 4.1 - R)
                d[:] = orig + scalar(sm(414, 433, A) * sm(539, 518, A) * sm(332, 347, Y) * sm(418, 410, Y)) * (d - orig)
            else:
                # Rebuild the albedo within the lip trace. Preserve micro striations and the central notch.
                y0 = path(top, X)
                y1 = path(line, X)
                y2 = path(bottom, X)
                dh = Y - y0
                dl = y2 - Y
                ds = Y - y1
                edge = sm(339, 352, X) * sm(453, 440, X)
                mask = sm(-2.8, 1.8, dh + 0.14 * grain) * sm(-3.5, 2.4, dl + 0.16 * grain) * edge
                cen = sm(324, 349, X) * sm(468, 443, X) * sm(492, 508, Y) * sm(579, 563, Y)
                # local target colour calibrated for the material's diffuse response
                tone = refskin * [0.82, 0.807, 0.8] + [6.6, 4.5, 4.2]
                lerp(cen * 0.91, tone)
                lerp(0.22 * mask * sm(2, -3, ds), [94, 41, 39])
                lerp(0.28 * mask * sm(-1, 5, ds), [130, 59, 58])
                tint(e(ds - 11, 6.5) * mask, [-5, -4, -3])
                tint(e(ds - 18, 5) * mask, [5, 5, 5])
                tint(e(dh + 0.85, 1.29) * e(X - 396, 17), [10, 8, 7])
                tint(e(Y - 559, 3.3) * e(X - 395, 19), [4, 3, 3])
                corners = e(X - 344, 5.6) * e(Y - 536, 2.31) + e(X - 448, 5.6) * e(Y - 536, 2.31)
                lerp(0.6 * corners, [46, 21, 20])
                lerp(0.78 * e(ds, 1.04) * sm(338, 351, X) * sm(455, 442, X), [35, 13, 12])
                q = (X - 395) * (1 + 0.0038 * ds) + 0.11 * grain
                fibers = 0.84 * np.sin(2.96 * q) + 0.57 * np.cos(q * 1.49 + 0.46 * np.sin(q)) + 0.41 * np.sin(5.3 * q)
                tint(fibers * mask + grain * 0.41 * cen, [3.05, 2.54, 2.27])
                tint(mask * sm(1.8, -3.6, ds), [-14, -7, -5])
                tint(mask * e(ds + 6, 5) * e(X - 395, 25), [-9, -6, -6])
                tint(mask * sm(0, 6, ds), [-3, 3, 6])
                tint(mask * e(ds - 13, 7.5), [-5, 0, 2])
                tint(e(ds - 25, 8.8) * e(X - 396, 23), [20, 15, 12])
                tint(e(ds - 32, 12) * e(X - 396, 26), [12, 10, 9])
                tint(e(ds - 11, 2.83) * e(X - 394, 25) * np.sin(X * 2.39 + 0.13 * Y), [8, 7, 6])
                tint(e(ds + 1.8, 2.95) * e(X - 397, 44), [4, -2, -4])
                tint(mask * sm(2, 7, ds), [-6, -6, -8])
                tint(mask * e(ds - 9.0, 2.15) * e(X - 396, 17) * (1.0 + 0.55 * np.cos(2.08 * X + 0.15 * Y)), [16, 12, 10])
                tint(e(ds - 33.7, 8.0) * e(X - 396, 22), [20, 15, 13])
                tint(mask * e(ds + 3.8, 3.5), [7, 2, 2])
                tint(e(dh - 3, 6.6) * sm(328, 358, X) * sm(466, 438, X), [-10, -5, -5])
                tint(e(ds, 2.7) * edge, [12, 4, 3])
                tint(e(ds - 7, 4.8) * mask, [3, -1, -3])
                tint(e(dl - 1, 6.7) * e(X - 396, 27) * cen, [-9, -6, -5])
                tint(e(X - 395, 23) * e(Y - 505, 6.75), [-19, -16, -15])
                tint(mask * e(ds - 3.45, 4.1) * e(abs(X - 396) - 32, 16), [9, 1, 0])
                R[:] += cen * (195 + 21 * mask - 35 * mask * sm(0.7, 7.4, ds) + 7.2 * grain + fibers * 5 * mask - R)
                depth = 0.176 * mask * fibers + 0.061 * grain - 0.48 * e(ds, 1.13) * edge + 0.092 * e(dh, 1.54) * edge
                dy, dx = np.gradient(depth)
                nm = normal[sl]
                nm[:] = nm + scalar(cen) * (norm(np.stack([-dx, dy, dx * 0 + 1], axis=2)) * 127.5 + 127.5 - nm)
                d[:] = orig + scalar(sm(321, 337, X) * sm(471, 455, X) * sm(487, 500, Y) * sm(583, 567, Y)) * (d - orig)
        pic(26, diffuse, 'SkinDetail')
        pic(25, normal, 'LipSurface')
        pic(40, rough, 'SkinRoughness')
        mats[31]['name'] = 'KGR_R31_Skin'
        # Lower lash UVs are separate from the brow.
        rgb = patch(0, 'f')
        yy, xx = np.mgrid[:rgb.shape[0], :rgb.shape[1]]
        rgb += scalar(sm(330, 395, yy)) * [17, 10, 9]
        pic(0, rgb, 'Brow_Lashes')

    move()
    eyes()
    finish()
    output.parent.mkdir(parents=True, exist_ok=True)
    write(output)
    if hashlib.sha256(output.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Output differs from R31. Check Python and image library versions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original Kagari-R30.glb")
    parser.add_argument("output", type=Path, help="New local GLB in output/")
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Use a different destination for R31")
    build(args.source, args.output)
    print(EXPECTED, args.output)
