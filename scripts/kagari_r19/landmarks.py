"""Read-only R18/R19 frontal mesh depth probes in canonical GLTF axes.

Positions are millimetres in the exact neutral mesh. X is left/right,
the second component is height and the third is forward. These probes
describe localized edits, not a metric match to the rendered reference.
"""
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from transfer import R18, read, values


PROBES = {
    'bridge': (0., 1640.), 'lower_nose': (0., 1623.), 'nasal_base': (0., 1612.),
    'philtrum': (0., 1604.), 'lip_center': (0., 1594.), 'lower_lip': (0., 1585.),
    'under_lip': (0., 1577.), 'chin': (0., 1560.),
    'left_alar': (-10., 1621.), 'right_alar': (10., 1621.),
    'left_cheek': (-41., 1621.), 'right_cheek': (41., 1621.),
    'left_buccal': (-43., 1601.), 'right_buccal': (43., 1601.),
    'left_jaw': (-36., 1581.), 'right_jaw': (36., 1581.)
}


def front(tris, x, z):
    a, b, c = tris[:, :, :2].swapaxes(0, 1)
    s = b-a
    t = c-a
    d = np.subtract((x, z), a)
    det = s[:, 0]*t[:, 1] - s[:, 1]*t[:, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        u = (d[:, 0]*t[:, 1] - d[:, 1]*t[:, 0])/det
        v = (s[:, 0]*d[:, 1] - s[:, 1]*d[:, 0])/det
    use = (u >= -1.e-9) & (v >= -1.e-9) & (u+v <= 1.+1.e-9)
    assert use.any(), (x, z)
    _, _, tp = tris.swapaxes(0, 1)
    base = tris[:, 0, 2]
    s_z = tris[:, 1, 2]-base
    t_z = tp[:, 2]-base
    return float((base[use]+u[use]*s_z[use]+v[use]*t_z[use]).max())


def measure(path):
    doc, raw, digest = read(path)
    model, = [node for node in doc['nodes'] if node['name'] == 'Superhero_Female']
    part, = doc['meshes'][model['mesh']]['primitives']
    points = np.asarray(values(doc, raw, part['attributes']['POSITION']))*1000.
    ix = np.asarray(values(doc, raw, part['indices']), dtype=int).reshape(-1, 3)
    assert len(points) == 5893 and len(ix) == 10470
    tri = points[ix]
    return digest, {k: front(tri, *xz) for k, xz in PROBES.items()}


if __name__ == '__main__':
    before, after, dest = map(Path, sys.argv[1:])
    h0, first = measure(before)
    h1, second = measure(after)
    assert h0 == R18
    receipt = {'source': h0, 'candidate': h1, 'unit': 'mm', 'depth_probes': {}}
    for k, p in PROBES.items():
        a, b = first[k], second[k]
        receipt['depth_probes'][k] = {'xheight': list(p), 'R18': round(a, 3),
                                      'R19': round(b, 3), 'delta': round(b-a, 3)}
    dest.write_text(json.dumps(receipt, indent=2) + '\n')
    print('R19_PROBES', receipt['candidate'], len(PROBES))
