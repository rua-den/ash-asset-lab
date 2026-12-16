"""Package an R15 Blender MCP export; never generate or sculpt model data here.

Preserve animation accessors, skin, nodes and untouched geometry from R14.
Copy edited primitives exactly, translating joint indices by name. No shape channels are edited.
"""
from copy import deepcopy
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_r7'))
from lock import ALIAS, COMP, CUT, dense, dump, max_delta, read, values, weight_names

R14 = 'd83b752cd30070cc50edf8153fa97d22a40aabe29dd5f7d18fb325a54d973c95'
CHANGED = {'K_Hood','K_Collar','Superhero_Female','Eyebrows','K_Belt','K_Boots'}
SURFACE = {'K_Mantle','K_MantleLap','K_BootWelts','K_Hardware','K_LeatherRig','K_TrouserDetail','K_Pouch'}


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
    assert h == R14
    assert len(a['meshes']) == len(n['meshes']) == 22
    assert not n.get('animations') and not n.get('extensionsRequired')
    assert set(n.get('extensionsUsed', ())) <= set(a.get('extensionsUsed', ()))
    original, = a['skins']
    trial, = n['skins']
    old = [a['nodes'][i]['name'] for i in original['joints']]
    new = [n['nodes'][i]['name'] for i in trial['joints']]
    assert set(new) == set(old) and len(set(old)) == len(old) == len(new) == 65
    remap = [old.index(j) for j in new]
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

    def replace(i, j, joint=False):
        src = deepcopy(n['accessors'][i])
        dst = a['accessors'][j]
        assert j >= ac and 'sparse' not in src and not src.get('byteOffset')
        assert src['type'] == dst['type']
        raw = None
        if joint:
            assert src['type'] == 'VEC4' and src['componentType'] in (5121, 5123)
            code = struct.Struct('<4' + COMP[src['componentType']])
            raw = b''.join(code.pack(*(remap[z] for z in row)) for row in values(n, nb, i))
        src['bufferView'] = put(src['bufferView'], dst['bufferView'], raw)
        g['accessors'][j] = src

    def material(p, q):
        oldmat = a['materials'][p['material']]
        mat = deepcopy(n['materials'][q['material']])
        # Exact scope: update existing texture slots, not the 78,875,016-byte shared prefix.
        if mat['name'] == oldmat['name']:
            return
        assert mat['name'].startswith('KGR_R15_')
        assert not set(mat) - {'name', 'doubleSided', 'extensions', 'normalTexture', 'pbrMetallicRoughness'}
        assert not set(mat.get('extensions', {})) - {'KHR_materials_specular'}
        assert not set(mat.get('extensions', {}).get('KHR_materials_specular', {})) - {'specularFactor'}
        for scope, label in ((None, 'normalTexture'), ('pbrMetallicRoughness', 'baseColorTexture'),
                             ('pbrMetallicRoughness', 'metallicRoughnessTexture')):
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
                assert src['name'].startswith('KGR_R15_')
                assert image_names.setdefault(j, src['name']) == src['name']
                slot = g['images'][j]['bufferView']
                assert slot >= av
                put(src['bufferView'], slot)
                g['images'][j] = dict(src, bufferView=slot)
            now[label]['index'] = orig[label]['index']
        mid = p['material']
        assert staged.setdefault(mid, mat) == mat
        g['materials'][mid] = mat

    # Blender merges adjacent primitives sharing a material. Restore original
    # indexed corners via the stable order *within each material*, verified by
    # all UVs, rather than changing the original draw list or bind assignments.
    # No geometry is generated here. Keep R14 bytes on the untouched islands.
    lower = {'K_Belt','K_Boots','K_BootWelts','K_Hardware','K_LeatherRig','K_TrouserDetail','K_Pouch'}

    def leather(name, dest_mesh, src_mesh):
        by_label = {n['materials'][q['material']]['name']:q for q in src_mesh['primitives']}
        offsets = {label:0 for label in by_label}
        assert len(by_label)==len(src_mesh['primitives'])
        for p in dest_mesh['primitives']:
            label = a['materials'][p['material']]['name']
            label = label.replace('KGR_R12_Cordovan_','KGR_R15_AnkleLeather_')
            label = label.replace('KGR_R9_Lower_','KGR_R15_SatchelAndRig_')
            q = by_label[label]
            material(p,q)
            ix = [j for j, in values(a,b,p['indices'])]
            start = offsets[label]
            offsets[label] += len(ix)
            iy = [j for j, in values(n,nb,q['indices'])][start:offsets[label]]
            assert len(iy)==len(ix)
            old_uv = values(a,b,p['attributes']['TEXCOORD_0'])
            new_uv = values(n,nb,q['attributes']['TEXCOORD_0'])
            assert all(max(abs(x-y) for x,y in zip(old_uv[i],new_uv[j]))<1.e-6 for i,j in zip(ix,iy))
            if name != 'K_Boots' and not (name=='K_Belt' and label.endswith('_Brass')):
                continue
            active=set()
            for key in ('POSITION','NORMAL'):
                k=p['attributes'][key]
                ref=a['accessors'][k]
                assert k>=ac and ref['type']=='VEC3' and ref['componentType']==5126
                assert not ref.get('byteOffset') and 'sparse' not in ref
                slot=ref['bufferView']
                assert slot>=av and slot not in change
                keep=values(a,b,k)
                raw=values(n,nb,q['attributes'][key])
                corners={}
                for i,j in zip(ix,iy):
                    row=corners.setdefault(i,raw[j])
                    # Custom normals can split by 0.00023 on GLB roundtrip.
                    limit=1.e-8 if key=='POSITION' else 3.e-4
                    assert max(abs(x-y) for x,y in zip(row,raw[j]))<limit
                assert len(corners)==len(keep)
                if key=='POSITION':
                    active={i for i,j in enumerate(keep) if max(abs(x-y) for x,y in zip(j,corners[i]))>1.e-6}
                result=[corners[i] if i in active else r for i,r in enumerate(keep)]
                payload=b''.join(struct.pack('<3f',*v) for v in result)
                assert len(payload)==a['bufferViews'][slot]['byteLength']
                change[slot]=payload
                if key=='POSITION':
                    g['accessors'][k]['min']=[min(col) for col in zip(*result)]
                    g['accessors'][k]['max']=[max(col) for col in zip(*result)]
        assert all(offsets[label]==n['accessors'][q['indices']]['count'] for label,q in by_label.items())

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
        if name in lower:
            leather(name,dest_mesh,src_mesh)
            edited.add(name)
            continue
        assert len(dest_mesh['primitives']) == len(src_mesh['primitives'])
        for p, q in zip(dest_mesh['primitives'], src_mesh['primitives']):
            assert 'extensions' not in q and q.get('mode', 4) == 4
            d, s = p['attributes'], q['attributes']
            assert d.keys() == s.keys()
            mapped = weight_names(n, nb, s, new)
            assert 'targets' not in q and 'targets' not in p
            if name in ('Eyes', 'Eyebrows', 'Superhero_Female'):
                # Upper portrait permits small sculpt deltas only.
                wi = weight_names(a, b, d, old)
                u0, u1 = values(a, b, d['POSITION']), values(n, nb, s['POSITION'])
                ix, jx = values(a, b, p['indices']), values(n, nb, q['indices'])
                assert len(ix) == len(jx)
                for (ia,), (ib_,) in zip(ix, jx):
                    assert len(wi[ia]) == len(mapped[ib_])
                    assert all(k==k2 and abs(v-v2)<1.e-5 for (k,v),(k2,v2) in zip(wi[ia],mapped[ib_]))
                    norm = max(abs(x-y) for x,y in zip(u0[ia],u1[ib_]))
                    assert norm < (1.e-6 if u0[ia][1]<=1.548 else .008)
            replace(q['indices'], p['indices'])
            for key in s:
                replace(s[key], d[key], key == 'JOINTS_0')
            material(p,q)
        edited.add(name)
    assert edited == CHANGED

    # These material-only changes must not replace any source geometry.
    for name in sorted(SURFACE):
        node, = [o for o in g['nodes'] if o['name'] == name]
        original_groups = g['meshes'][node['mesh']]['primitives']
        trial_groups = n['meshes'][native_nodes[ALIAS.get(name,name)]['mesh']]['primitives']
        if name in lower:
            leather(name,{'primitives':original_groups},{'primitives':trial_groups})
            continue
        assert len(original_groups) == len(trial_groups)
        for i,(p,q) in enumerate(zip(original_groups,trial_groups)):
            assert a['accessors'][p['indices']]['count'] == n['accessors'][q['indices']]['count']
            material(p,q)
    assert len(image_names)==14 and len(staged)==13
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
               'shape_edit': 'none',
               'triangles': sum(by_node.values()), 'triangles_per_node': by_node}
    dest.with_suffix('.lock.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('R15_GRAFT_OK', digest, len(cb), sum(by_node.values()))


if __name__ == '__main__':
    pack(*map(Path, sys.argv[1:4]))
