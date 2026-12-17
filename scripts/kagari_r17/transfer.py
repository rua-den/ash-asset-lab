"""Package an R17 Blender MCP export; never generate or sculpt model data here.

Preserve all geometry, UVs, morph offsets, animation accessors, skin and nodes from R16.
Copy only scoped images and BSDF records. No animation channels are edited.
"""
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_r7'))
from lock import ALIAS, CUT, dense, dump, max_delta, read, weight_names

R16 = 'cbf58c0e72ea8d59dadc564836b61d65bd3b87cef4dd74fceba3561549f2ab5d'
SURFACE = {'K_Mantle','K_Hood','K_Collar','K_Cape','K_MantleLap',
           'K_Boots','K_BootWelts','K_Belt','Superhero_Female'}
BOOT_GROUP = {'K_Boots','K_BootWelts','K_Belt'}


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
    assert h == R16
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

    def material(p, q):
        oldmat = a['materials'][p['material']]
        mat = deepcopy(n['materials'][q['material']])
        # Exact scope: update existing texture slots, not the 78,875,016-byte shared prefix.
        if mat['name'] == oldmat['name']:
            return
        assert mat['name'].startswith('KGR_R17_')
        assert not set(mat) - {'name', 'doubleSided', 'extensions', 'normalTexture', 'pbrMetallicRoughness'}
        assert not set(mat.get('extensions', {})) - {'KHR_materials_specular'}
        assert not set(mat.get('extensions', {}).get('KHR_materials_specular', {})) - {'specularFactor'}
        for scope, label in ((None, 'normalTexture'), ('pbrMetallicRoughness', 'baseColorTexture'),
                             ('pbrMetallicRoughness', 'metallicRoughnessTexture')):
            now, orig = (mat, oldmat) if not scope else (mat[scope], oldmat[scope])
            if label=='metallicRoughnessTexture' and label in now and label not in orig:
                # Optional single small roughness map for the portrait. No sampler,
                # channel or image growth outside the dedicated portrait slot.
                assert oldmat['name']=='KGR_R16_HandsAndFace'
                assert len(g['textures'])==len(a['textures'])
                raw=n['textures'][now[label]['index']]
                assert set(raw)=={'source','sampler'} and raw['sampler']==0 and n['samplers']==a['samplers']
                src=n['images'][raw['source']]
                assert src['name'].startswith('KGR_R17_') and src['mimeType']=='image/png'
                j=len(g['images'])
                image_names[j]=src['name']
                g['images'].append(dict(src,bufferView=put(src['bufferView'])))
                now[label]['index']=len(g['textures'])
                g['textures'].append(dict(raw,source=j))
                continue
            assert (label in now) == (label in orig)
            if label not in now:
                continue
            i = n['textures'][now[label]['index']]['source']
            j = a['textures'][orig[label]['index']]['source']
            src = n['images'][i]
            dst = a['images'][j]
            assert 'uri' not in src and src['mimeType'] == dst['mimeType']
            if src['name'] != dst['name']:
                assert src['name'].startswith('KGR_R17_')
                assert image_names.setdefault(j, src['name']) == src['name']
                slot = g['images'][j]['bufferView']
                assert slot >= av
                put(src['bufferView'], slot)
                g['images'][j] = dict(src, bufferView=slot)
            now[label]['index'] = orig[label]['index']
        mid = p['material']
        assert staged.setdefault(mid, mat) == mat
        g['materials'][mid] = mat

    native_nodes = {node['name']: node for node in n['nodes'] if 'mesh' in node}
    assert len(native_nodes) == 22
    # Blender merges multiple indexed groups which share the same material.
    # Compare each original material's total corner count before matching:
    # boots/sash share slots 40/41/42. Do not re-export the actual meshes.
    for name in sorted(SURFACE):
        node,=[o for o in a['nodes'] if o['name']==name]
        groups=a['meshes'][node['mesh']]['primitives']
        native_node=native_nodes[ALIAS.get(name,name)]
        assert native_node['skin']==node['skin']==0
        other=n['meshes'][native_node['mesh']]['primitives']
        by_slot={}
        for prim in groups:
            by_slot.setdefault(prim['material'],[]).append(prim)
        assert len(other)==len(by_slot)
        if name not in BOOT_GROUP:
            assert len(groups)==len(other)
        for repeated,q in zip(by_slot.values(),other):
            assert sum(a['accessors'][p['indices']]['count'] for p in repeated)==n['accessors'][q['indices']]['count']
            material(repeated[0],q)
    assert set(staged) == {9,10,13,19,22,29,31,40,41,42,43}
    assert set(image_names) == {6,8,11,15,16,23,25,26,32,33,34,36,40}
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
    assert a['textures'] == c['textures'][:len(a['textures'])]
    assert a['meshes'] == c['meshes'] and c['accessors']==a['accessors']
    assert len(c['textures'])-len(a['textures']) in (0,1)
    assert len(c['images'])-len(a['images'])==len(c['textures'])-len(a['textures'])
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
        if node['name'] not in SURFACE:
            before = a['meshes'][node['mesh']]
            assert mesh == before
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
               'shape_edit': 'None. Preserve all indexed vertices, normals, weights and morphs',
               'triangles': sum(by_node.values()), 'triangles_per_node': by_node}
    dest.with_suffix('.lock.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('R17_GRAFT_OK', digest, len(cb), sum(by_node.values()))


if __name__ == '__main__':
    pack(*map(Path, sys.argv[1:4]))
