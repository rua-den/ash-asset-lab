"""Pack a live Blender MCP export onto the immutable R6 rig and motion streams.

No modelling, skin painting, UV or texture edits take place here. Blender writes
its own node names/order, indexes, split vertices and potentially re-keyed clips.
Map the authored attributes by node, repoint joint indices by joint *name* and
retain the original 65-joint / 53-action animation and morph accessors exactly.
Only the disposable R6 overlay is replaced. D and its first patch remain intact.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_face_e'))
from finalize import read, dump, dense, values, max_delta, COMP  # noqa: E402

R6 = '06641b27af56b77b2de7a54094b39a7da6be2ca996baf91b1c56d7bfd735c207'
CUT = 74_897_360 + 3_977_656
ALIAS = {'K_Mantle': 'KGR_V4_Three_Panel_Mantle',
         'K_Cape': 'K_Cape_R2_Seamed', 'K_Outfit': 'K_Outfit.001'}


def weight_names(doc, data, attrs, names):
    assert 'JOINTS_1' not in attrs
    jj = values(doc, data, attrs['JOINTS_0'])
    ww = values(doc, data, attrs['WEIGHTS_0'])
    assert len(jj) == len(ww) == doc['accessors'][attrs['POSITION']]['count']
    assert all(min(ws) >= 0 and abs(sum(ws) - 1) < 1.e-5 for ws in ww)
    return [tuple(sorted((names[i], w) for i, w in zip(js, ws) if w > 1.e-6))
            for js, ws in zip(jj, ww)]


def view_indices(acc):
    if 'bufferView' in acc:
        yield acc['bufferView']
    if 'sparse' in acc:
        for k in ('indices', 'values'):
            yield acc['sparse'][k]['bufferView']


def pack(source, exported, output):
    if not __debug__:
        raise RuntimeError('Run the checks without -O or -OO')
    a, b, h = read(source)
    n, nb, hn = read(exported)
    assert h == R6
    assert len(a['meshes']) == len(n['meshes']) == 22
    assert set(n.get('extensionsUsed', ())) <= set(a.get('extensionsUsed', ()))
    assert not n.get('extensionsRequired') and not n.get('animations')
    ns, = n['skins']
    os, = a['skins']
    old = [a['nodes'][i]['name'] for i in os['joints']]
    new = [n['nodes'][i]['name'] for i in ns['joints']]
    assert len(old) == len(new) == len(set(old)) == 65 and set(old) == set(new)
    remap = [old.index(j) for j in new]
    ib = dense(a, b, os['inverseBindMatrices'], 'MAT4')
    nbm = dense(n, nb, ns['inverseBindMatrices'], 'MAT4')
    delta = max_delta(ib, [nbm[new.index(j)] for j in old])
    assert delta < 2e-5
    g = deepcopy(a)
    out = bytearray(b[:CUT])
    av = next(i for i, x in enumerate(a['bufferViews']) if x.get('byteOffset', 0) >= CUT)
    ac = next(i for i, x in enumerate(a['accessors']) if max(view_indices(x)) >= av)
    g['bufferViews'] = g['bufferViews'][:av]
    g['accessors'] = g['accessors'][:ac]
    assert all(x.get('byteOffset', 0) + x['byteLength'] <= CUT for x in g['bufferViews'])
    assert all(max(view_indices(x)) < av for x in g['accessors'])
    assert all(max(s['input'], s['output']) < ac for an in a['animations'] for s in an['samplers'])
    assert os['inverseBindMatrices'] < ac
    index = {}

    def view(i, remapped=None):
        key = (i, remapped is not None)
        if key not in index:
            q = deepcopy(n['bufferViews'][i])
            assert q['buffer'] == 0 and 'extensions' not in q
            start = q.get('byteOffset', 0)
            data = nb[start:start + q['byteLength']] if remapped is None else remapped
            assert len(data) == q['byteLength']
            out.extend(bytes(-len(out) % 4))
            q['byteOffset'] = len(out)
            out.extend(data)
            index[key] = len(g['bufferViews'])
            g['bufferViews'].append(q)
        return index[key]

    def acc(i, joints=False):
        key = ('joint' if joints else 'attr', i)
        if key not in index:
            q = deepcopy(n['accessors'][i])
            if joints:
                assert q['type'] == 'VEC4' and q['componentType'] in (5121, 5123)
                assert not q.get('byteOffset') and 'sparse' not in q
                s = struct.Struct('<4' + COMP[q['componentType']])
                raw = b''.join(s.pack(*(remap[c] for c in row)) for row in values(n, nb, i))
                q['bufferView'] = view(q['bufferView'], raw)
            elif 'bufferView' in q:
                q['bufferView'] = view(q['bufferView'])
            if 'sparse' in q:
                for k in ('indices', 'values'):
                    t = q['sparse'][k]
                    t['bufferView'] = view(t['bufferView'])
            index[key] = len(g['accessors'])
            g['accessors'].append(q)
        return index[key]

    # The image payloads in D are reused when the native image is byte-identical.
    def image_key(doc, data, row):
        assert 'uri' not in row
        v = doc['bufferViews'][row['bufferView']]
        off = v.get('byteOffset', 0)
        return row['mimeType'], sha256(data[off:off + v['byteLength']]).digest()

    previous = {image_key(a, b, row): row['bufferView'] for row in a['images']
                if row['bufferView'] < av}
    for name in ('images', 'materials', 'textures', 'samplers'):
        g[name] = deepcopy(n[name])
    reused = 0
    for row in g['images']:
        key = image_key(n, nb, row)
        if key in previous:
            reused += 1
        else:
            previous[key] = view(row['bufferView'])
        row['bufferView'] = previous[key]
    nn = {node['name']: node for node in n['nodes'] if 'mesh' in node}
    assert len(nn) == 22
    edits = {}
    for obj in a['nodes']:
        if 'mesh' not in obj:
            continue
        name = obj['name']
        source_node = nn[ALIAS.get(name, name)]
        assert set(source_node) <= {'name', 'mesh', 'skin'}
        assert obj['skin'] == source_node['skin'] == 0
        native = n['meshes'][source_node['mesh']]
        mesh = g['meshes'][obj['mesh']]
        old_parts = mesh['primitives']
        assert native.get('weights') == mesh.get('weights')
        assert native.get('extras', {}).get('targetNames') == mesh.get('extras', {}).get('targetNames')
        parts = []
        for j, q in enumerate(native['primitives']):
            assert 'extensions' not in q and q.get('mode', 4) == 4
            attr = q['attributes']
            skins = weight_names(n, nb, attr, new)
            if name in ALIAS:
                assert len(old_parts) == len(native['primitives'])
                t = deepcopy(old_parts[j])
                base = t['attributes']
                ii = values(a, b, t['indices'])
                jj = values(n, nb, q['indices'])
                assert len(ii) == len(jj) and len(q['targets']) == len(t['targets'])
                if name == 'K_Outfit':
                    # Only the material changed. Blender re-split 23 vertices.
                    for channel in ('POSITION', 'TEXCOORD_0', 'TEXCOORD_1'):
                        before = values(a, b, base[channel])
                        after = values(n, nb, attr[channel])
                        assert max_delta([before[k] for k, in ii], [after[k] for k, in jj]) < 1e-6
                else:
                    assert ii == jj
                    sw = weight_names(a, b, base, old)
                    for row, row2 in zip(sw, skins):
                        assert len(row) == len(row2)
                        assert all(k == k2 and abs(w-w2) < 1e-5 for (k,w), (k2,w2) in zip(row,row2))
                    for key in ('POSITION', 'NORMAL', 'TEXCOORD_0'):
                        base[key] = acc(attr[key])
                    if name == 'K_Mantle':
                        assert 'COLOR_0' not in attr
                        base.pop('COLOR_0')
                t['material'] = q['material']
                assert all(max(row.values()) < ac for row in t['targets'])
            else:
                assert 'targets' not in q
                t = deepcopy(q)
                t['indices'] = acc(q['indices'])
                t['attributes'] = {k: acc(v, k == 'JOINTS_0') for k, v in attr.items()}
            parts.append(t)
        mesh['primitives'] = parts
        edits[name] = sum(g['accessors'][p['indices']]['count'] // 3 for p in parts)
    assert len(edits) == 22
    dump(output, g, out)
    doc, payload, digest = read(output)
    for name in ('nodes', 'skins', 'scenes', 'scene', 'animations'):
        assert doc.get(name) == a.get(name)
    assert len(doc['animations']) == 53 and payload[:CUT] == b[:CUT]
    assert doc['accessors'][:ac] == a['accessors'][:ac]
    assert doc['bufferViews'][:av] == a['bufferViews'][:av]
    for row, native in zip(doc['images'], n['images']):
        assert image_key(doc, payload, row) == image_key(n, nb, native)
    receipt = {'source': h, 'native': hn, 'candidate': digest, 'bytes': output.stat().st_size,
               'bin_prefix_preserved': CUT, 'skeleton': len(old), 'animations': len(doc['animations']),
               'native_bind_delta': delta, 'exact_images': len(doc['images']), 'reused_images': reused,
               'morphs_preserved': {name: len(mesh['weights']) for name, mesh in
                                    ((m['name'], m) for m in doc['meshes']) if 'weights' in mesh},
               'triangles': sum(edits.values()), 'triangles_per_node': edits}
    output.with_suffix('.lock.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print('R7_GRAFT_OK', digest, len(payload), sum(edits.values()))


if __name__ == '__main__':
    pack(*map(Path, sys.argv[1:4]))
