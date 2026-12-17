"""Read-only decoded map scope check for the exact R18 runtime and R19 candidate.

The body uses a joint face/hands atlas. Freeze all non-portrait UV islands
including both hands, and preserve alpha, other maps and material factors.
"""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from transfer import R18, chunk, read, values


def check(a_path, b_path):
    a, ax, old = read(Path(a_path))
    b, bx, new = read(Path(b_path))
    assert old == R18
    assert len(a['images']) == len(b['images']) == 41
    assert a['textures'] == b['textures'] and len(a['textures']) == 41
    assert len(a['materials']) == len(b['materials']) == 54

    def data(doc, buf, j):
        return chunk(doc, buf, doc['images'][j]['bufferView'])

    def pixels(payload):
        with Image.open(BytesIO(payload)) as image:
            assert image.format == 'PNG'
            return np.asarray(image.convert('RGBA'))

    node, = [q for q in a['nodes'] if q['name'] == 'Superhero_Female']
    p, = a['meshes'][node['mesh']]['primitives']
    assert p['material'] == 31
    tidx = np.asarray(values(a, ax, p['indices']), dtype=int).reshape(-1, 3)
    positions = np.asarray(values(a, ax, p['attributes']['POSITION']))
    uv = np.asarray(values(a, ax, p['attributes']['TEXCOORD_0']))
    # Create conservative masks in the actual 2K texture coordinate system.
    # The face polygon shares no hand points but leave a 3px sampling guard.
    size = 2048
    allow = Image.new('1', (size, size))
    block = Image.new('1', (size, size))
    allow_pen, block_pen = ImageDraw.Draw(allow), ImageDraw.Draw(block)
    for t in tidx:
        world = positions[t]
        xy = [tuple(q) for q in (np.clip(uv[t], 0, 1) * size)]
        if (world[:, 1] > 1.535).all() and (np.abs(world[:, 0]) < .076).all():
            allow_pen.polygon(xy, fill=1)
        else:
            block_pen.polygon(xy, fill=1)
    permitted = np.asarray(allow.filter(ImageFilter.MaxFilter(19)), dtype=bool)
    blocked = np.asarray(block.filter(ImageFilter.MaxFilter(7)), dtype=bool)
    m = permitted & ~blocked
    changes = {}
    for j in range(41):
        src, trial = data(a, ax, j), data(b, bx, j)
        if trial == src:
            assert a['images'][j]['name'] == b['images'][j]['name']
            continue
        assert j in {25, 26}, j
        first, second = pixels(src), pixels(trial)
        assert first.shape == second.shape == (size, size, 4)
        assert np.array_equal(first[:, :, 3], second[:, :, 3])
        diff = np.any(first != second, axis=-1)
        assert diff.any() and not (diff & blocked).any(), (j, 'masked nonportrait UV island')
        # Unused island padding is allowed in the frontal region (up to 9 px).
        # Require the exact UV polygon coverage for anything outside this region.
        x0, x1, y0, y1 = 64, 699, 295, 633
        permitted_rect = np.zeros_like(m)
        permitted_rect[y0:y1, x0:x1] = True
        assert not (diff & ~(permitted_rect|m)).any(), (j, 'outside portrait')
        y, x = np.where(diff)
        changes[j] = {'pixels': len(y),
                      'bounds_xy': [int(x.min()), int(y.min()), int(x.max()), int(y.max())],
                      'sha256': sha256(trial).hexdigest(),
                      'nonportrait_texels_changed': 0}
    for k, (ma, mb) in enumerate(zip(a['materials'], b['materials'])):
        if ma != mb:
            assert k == 31 and changes and mb['name'].startswith('KGR_R19_')
            assert dict(mb, name=ma['name']) == ma
    return {'base': old, 'candidate': new, 'maps': changes,
            'protected_pixel_count': int(blocked.sum()),
            'roughness_exact': sha256(data(a, ax, 40)).hexdigest()}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run the checks with assertions')
    rec = check(*sys.argv[1:3])
    Path(sys.argv[3]).write_text(json.dumps(rec, indent=2) + '\n')
    print('R19_ATLAS_OK', rec['candidate'], rec['maps'])
