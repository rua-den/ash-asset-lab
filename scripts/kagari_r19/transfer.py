"""Package an R19 Blender MCP export; never generate or sculpt model data here.

Preserve animation accessors, skin, nodes and untouched geometry from R18.
Copy authored rows after comparing weights by joint name. No animation channels are edited.
"""
from copy import deepcopy
import json
from pathlib import Path
import sys
import struct

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_r7'))
from lock import ALIAS, CUT, dense, dump, max_delta, read, values, weight_names

R18 = 'ffe9cdd81094b77028d682f0830402d69a82cc49924fed79c874b3da4eb1f28f'
CHANGED = {'Superhero_Female'}
SURFACE = set()  # Eyes and every outfit material are immutable in this round.


def chunk(doc, data, i):
    view = doc['bufferViews'][i]
    start = view.get('byteOffset', 0)
    assert view['buffer'] == 0 and 'extensions' not in view
    return data[start:start + view['byteLength']]


def pack(source, native, dest):
    if not __debug__:
        raise RuntimeError('Checks must not be disabled')
    a, b, h = read(source)
    n, nb, hn = read(native)
    assert h == R18
    assert len(a['meshes']) == len(n['meshes']) == 22
    assert not n.get('animations') and not n.get('extensionsRequired')
    assert set(n.get('extensionsUsed', ())) <= set(a.get('extensionsUsed', ()))
    original, = a['skins']
    trial, = n['skins']
    old = [a['nodes'][i]['name'] for i in original['joints']]
    new = [n['nodes'][i]['name'] for i in trial['joints']]
    assert set(new) == set(old) and len(set(old)) == len(old) == len(new) == 65
    ib = dense(a, b, original['inverseBindMatrices'], 'MAT4')
    nbm = dense(n, nb, trial['inverseBindMatrices'], 'MAT4')
    delta = max_delta(ib, [nbm[new.index(j)] for j in old])
    assert delta < 2e-5
    g = deepcopy(a)
    out = bytearray(b[:CUT])
    av = next(i for i, v in enumerate(a['bufferViews']) if v.get('byteOffset', 0) >= CUT)
    assert av == 11605
    ac = 11470
    assert all(max(s['input'], s['output']) < ac for an in a['animations'] for s in an['samplers'])
    assert original['inverseBindMatrices'] < ac
    assert all(v.get('byteOffset', 0) + v['byteLength'] <= CUT for v in a['bufferViews'][:av])
    slot_views = [v['bufferView'] for v in a['accessors'][ac:] if 'bufferView' in v]
    assert len(slot_views) == len(set(slot_views)) and min(slot_views) >= av
    change = {}
    image_names = {}
    staged = {}

    def put(i, j=None, raw=None):
        view = deepcopy(n['bufferViews'][i])
        assert view['buffer'] == 0 and 'extensions' not in view and 'byteStride' not in view
        data = raw if raw is not None else chunk(n, nb, i)
        assert len(data) == view['byteLength']
        if j is None:
            j = len(g['bufferViews'])
            g['bufferViews'].append({})
        assert j >= av
        if j in change:
            assert change[j] == data
        g['bufferViews'][j] = view
        change[j] = data
        return j

    def preserve_untouched(p, q, name):
        """Only copy Blender rows inside the sculpt. Never accumulate round-trip drift."""
        d,s=p['attributes'],q['attributes']
        assert values(a,b,p['indices'])==values(n,nb,q['indices'])
        assert max_delta(values(a,b,d['TEXCOORD_0']),values(n,nb,s['TEXCOORD_0']))<1.e-6
        mapped=weight_names(n,nb,s,new)
        wi=weight_names(a,b,d,old)
        assert len(wi)==len(mapped)
        for x,y in zip(wi,mapped):
            assert len(x)==len(y) and all(k==j and abs(u-v)<1.e-5 for (k,u),(j,v) in zip(x,y))
        before=values(a,b,d['POSITION'])
        after=values(n,nb,s['POSITION'])
        mask=[max(abs(x-y) for x,y in zip(v,w))>1.e-6 for v,w in zip(before,after)]
        assert name=='Superhero_Female'
        assert 0 < sum(mask) < 3500
        for initial, moved, selected in zip(before, after, mask):
            if not selected:
                continue
            assert abs(initial[0]) < .066 and 1.544 < initial[1] < 1.668 and initial[2] > .014, initial
            assert sum((x-y)**2 for x,y in zip(initial,moved))**.5 < .008, (initial, moved)
        for key in ('POSITION','NORMAL'):
            k=d[key]
            acc=a['accessors'][k]
            assert k>=ac and acc['type']=='VEC3' and acc['componentType']==5126
            assert 'sparse' not in acc and not acc.get('byteOffset')
            slot=acc['bufferView']
            assert slot>=av and slot not in change
            raw=values(n,nb,s[key])
            orig=values(a,b,k)
            assert len(raw)==len(orig)==len(mask)
            data=[v if m else u for m,u,v in zip(mask,orig,raw)]
            buf=b''.join(struct.pack('<3f',*v) for v in data)
            assert len(buf)==a['bufferViews'][slot]['byteLength']
            change[slot]=buf
            if key=='POSITION':
                g['accessors'][k]['min']=[min(r) for r in zip(*data)]
                g['accessors'][k]['max']=[max(r) for r in zip(*data)]

    def material(p, q):
        oldmat = a['materials'][p['material']]
        mat = deepcopy(n['materials'][q['material']])
        # Exact scope: update existing texture slots, not the 78,875,016-byte shared prefix.
        if mat['name'] == oldmat['name']:
            return
        assert mat['name'].startswith('KGR_R19_')
        assert not set(mat) - {'name', 'doubleSided', 'extensions', 'normalTexture', 'pbrMetallicRoughness'}
        assert not set(mat.get('extensions', {})) - {'KHR_materials_specular'}
        assert not set(mat.get('extensions', {}).get('KHR_materials_specular', {})) - {'specularFactor'}
        for scope, label in ((None, 'normalTexture'), ('pbrMetallicRoughness', 'baseColorTexture')):
            now, orig = (mat, oldmat) if not scope else (mat[scope], oldmat[scope])
            assert (label in now) == (label in orig)
            if label not in now:
                continue
            i = n['textures'][now[label]['index']]['source']
            j = a['textures'][orig[label]['index']]['source']
            src = n['images'][i]
            dst = a['images'][j]
            assert 'uri' not in src and src['mimeType'] == dst['mimeType']
            if src['name'] != dst['name']:
                assert src['name'].startswith('KGR_R19_')
                assert image_names.setdefault(j, src['name']) == src['name']
                slot = g['images'][j]['bufferView']
                assert slot >= av
                put(src['bufferView'], slot)
                g['images'][j] = dict(src, bufferView=slot)
            now[label]['index'] = orig[label]['index']
        mid = p['material']
        # Preserve the R18 roughness map, material parameters and every slot.
        mat = dict(oldmat, name=mat['name'])
        assert staged.setdefault(mid, mat) == mat
        g['materials'][mid] = mat

    native_nodes = {node['name']: node for node in n['nodes'] if 'mesh' in node}
    assert len(native_nodes) == 22
    edited = set()
    for node in g['nodes']:
        name = node['name']
        if name not in CHANGED:
            continue
        dest_mesh = g['meshes'][node['mesh']]
        source_node = native_nodes[ALIAS.get(name, name)]
        assert set(source_node) <= {'name', 'mesh', 'skin'} and source_node['skin'] == node['skin'] == 0
        src_mesh = n['meshes'][source_node['mesh']]
        assert src_mesh.get('weights') == dest_mesh.get('weights')
        names = src_mesh.get('extras', {}).get('targetNames')
        assert names == dest_mesh.get('extras', {}).get('targetNames')
        assert len(dest_mesh['primitives']) == len(src_mesh['primitives'])
        for p, q in zip(dest_mesh['primitives'], src_mesh['primitives']):
            assert 'extensions' not in q and q.get('mode', 4) == 4
            d, s = p['attributes'], q['attributes']
            assert d.keys() == s.keys()
            assert 'targets' not in q and 'targets' not in p
            preserve_untouched(p,q,name)
            material(p,q)
        edited.add(name)
    assert edited == CHANGED

    # These material-only changes must not replace any source geometry.
    for name in sorted(SURFACE):
        node, = [o for o in g['nodes'] if o['name'] == name]
        original_groups = g['meshes'][node['mesh']]['primitives']
        trial_groups = n['meshes'][native_nodes[ALIAS.get(name,name)]['mesh']]['primitives']
        assert len(original_groups) == len(trial_groups)
        for i,(p,q) in enumerate(zip(original_groups,trial_groups)):
            assert a['accessors'][p['indices']]['count'] == n['accessors'][q['indices']]['count']
            material(p,q)
    assert set(image_names) <= {25,26} and set(staged) <= {31}
    assert bool(image_names) == bool(staged)
    for i, mat in enumerate(g['materials']):
        if i not in staged:
            for record in (mat,mat['pbrMetallicRoughness']):
                for k,v in record.items():
                    if k.endswith('Texture'):
                        assert g['textures'][v['index']]['source'] not in image_names

    for j in range(av, len(g['bufferViews'])):
        out.extend(bytes(-len(out) % 4))
        v = g['bufferViews'][j]
        v['byteOffset'] = len(out)
        raw = change[j] if j in change else chunk(a, b, j)
        assert len(raw) == v['byteLength']
        out.extend(raw)
    dump(dest, g, out)
    c, cb, digest = read(dest)
    for key in ('nodes', 'skins', 'animations', 'scenes', 'scene', 'samplers'):
        assert c.get(key) == a.get(key)
    assert a['textures'] == c['textures']
    assert cb[:CUT] == b[:CUT] and len(c['animations']) == 53
    assert c['accessors'][:ac] == a['accessors'][:ac]
    assert c['bufferViews'][:av] == a['bufferViews'][:av]
    for j in range(av, len(a['bufferViews'])):
        assert j in change or chunk(a, b, j) == chunk(c, cb, j)
    by_node = {}
    for node in c['nodes']:
        if 'mesh' not in node:
            continue
        mesh = c['meshes'][node['mesh']]
        if node['name'] not in CHANGED:
            before = a['meshes'][node['mesh']]
            assert mesh == before
            if node['name'] not in SURFACE:
                assert not any(p['material'] in staged for p in mesh['primitives'])
            for p in mesh['primitives']:
                assert not any(c['accessors'][k].get('bufferView') in change
                               for k in [p['indices'], *p['attributes'].values()])
        for p in mesh['primitives']:
            weight_names(c, cb, p['attributes'], old)
        by_node[node['name']] = sum(c['accessors'][p['indices']]['count'] // 3 for p in mesh['primitives'])
    receipt = {'source': h, 'native': hn, 'candidate': digest, 'bytes': dest.stat().st_size,
               'bin_prefix_preserved': CUT, 'skeleton': len(old), 'animations': len(c['animations']),
               'native_bind_delta': delta, 'images_replaced': image_names, 'materials': [v['name'] for v in staged.values()],
               'morphs': {m['name']: len(m['weights']) for m in c['meshes'] if 'weights' in m},
               'shape_edit': 'Facial rows only, all original morph deltas',
               'triangles': sum(by_node.values()), 'triangles_per_node': by_node}
    dest.with_suffix('.lock.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('R19_GRAFT_OK', digest, len(cb), sum(by_node.values()))


if __name__ == '__main__':
    pack(*map(Path, sys.argv[1:4]))
