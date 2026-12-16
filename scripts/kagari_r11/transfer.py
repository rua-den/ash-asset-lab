"""Package an R11 Blender MCP export; never generate or sculpt model data here.

Preserve animation accessors, skin, nodes and untouched geometry from R10.
Copy edited primitives exactly, translating joint indices by name. No shape channels are edited.
"""
from copy import deepcopy
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_r7'))
from lock import ALIAS, COMP, CUT, dense, dump, max_delta, read, values, weight_names

R10 = '6d8045c5cfb7900d9905ef937200f7a0f6d5eab6deb4003f0764f62355052070'
CHANGED = {'K_Collar', 'K_Hood', 'K_Pouch', 'K_Hair', 'Eyes', 'Eyebrows', 'Superhero_Female'}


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
    assert h == R10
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
        assert mat['name'].startswith('KGR_R11_')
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
            if chunk(n, nb, src['bufferView']) != chunk(a, b, dst['bufferView']):
                assert src['name'].startswith('KGR_R11_')
                assert image_names.setdefault(j, src['name']) == src['name']
                # A few old normal/ORM maps live in immutable D; repoint their
                # references, never rewrite the original packed D bytes.
                slot = g['images'][j]['bufferView']
                slot = put(src['bufferView'], slot if slot >= av else None)
                g['images'][j] = dict(src, bufferView=slot)
            now[label]['index'] = orig[label]['index']
        mid = p['material']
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
        if name == 'K_Pouch':
            # The four old leather groups share a slot. Blender concatenates
            # them in order. Verify indexed corners and split native attributes
            # back into those exact old groups instead of changing draw order.
            dst, src = dest_mesh['primitives'], src_mesh['primitives']
            assert len(dst)==5 and len(src)==2
            for run, q in ((dst[:4],src[0]), (dst[4:],src[1])):
                assert len({p['material'] for p in run})==1
                assert a['materials'][run[0]['material']]['name']==n['materials'][q['material']]['name']
                s=q['attributes']
                src_idx=values(n,nb,q['indices'])
                mapped=weight_names(n,nb,s,new)
                vi=fi=0
                for p in run:
                    d=p['attributes']
                    assert d.keys()==s.keys()
                    count=a['accessors'][d['POSITION']]['count']
                    indices=values(a,b,p['indices'])
                    assert [i+vi for (i,) in indices]==[j for (j,) in src_idx[fi:fi+len(indices)]]
                    assert values(a,b,d['TEXCOORD_0'])==values(n,nb,s['TEXCOORD_0'])[vi:vi+count]
                    assert all(k in ('pelvis','thigh_l') for row in mapped[vi:vi+count] for k,v in row)
                    for key in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0'):
                        old_ac=d[key]
                        ac_dest=g['accessors'][old_ac]
                        rows=values(n,nb,s[key])[vi:vi+count]
                        assert ac_dest['count']==len(rows)==count and old_ac>=ac
                        assert not ac_dest.get('byteOffset') and 'sparse' not in ac_dest
                        if key=='JOINTS_0':
                            rows=[tuple(remap[i] for i in row) for row in rows]
                        if key=='POSITION':
                            ac_dest['min']=list(map(min, zip(*rows)))
                            ac_dest['max']=list(map(max, zip(*rows)))
                        layout=struct.Struct('<'+str(len(rows[0]))+COMP[ac_dest['componentType']])
                        payload=b''.join(layout.pack(*row) for row in rows)
                        view=ac_dest['bufferView']
                        assert view>=av and view not in change and len(payload)==g['bufferViews'][view]['byteLength']
                        change[view]=payload
                    vi+=count
                    fi+=len(indices)
                assert vi==len(mapped) and fi==len(src_idx)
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
                    assert norm < (1.e-6 if u0[ia][1]<1.54 else .008)
            replace(q['indices'], p['indices'])
            for key in s:
                replace(s[key], d[key], key == 'JOINTS_0')
            material(p, q)
        edited.add(name)
    assert edited == CHANGED

    for j in range(av, len(g['bufferViews'])):
        out.extend(bytes(-len(out) % 4))
        v = g['bufferViews'][j]
        v['byteOffset'] = len(out)
        raw = change[j] if j in change else chunk(a, b, j)
        assert len(raw) == v['byteLength']
        out.extend(raw)
    dump(dest, g, out)
    c, cb, digest = read(dest)
    for key in ('nodes', 'skins', 'animations', 'scenes', 'scene', 'textures', 'samplers'):
        assert c.get(key) == a.get(key)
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
            assert mesh == a['meshes'][node['mesh']]
            assert not any(p['material'] in staged for p in mesh['primitives'])
            for p in mesh['primitives']:
                assert not any(c['accessors'][k].get('bufferView') in change
                               for k in [p['indices'], *p['attributes'].values()])
        for p in mesh['primitives']:
            weight_names(c, cb, p['attributes'], old)
        by_node[node['name']] = sum(c['accessors'][p['indices']]['count'] // 3 for p in mesh['primitives'])
    receipt = {'source': h, 'native': hn, 'candidate': digest, 'bytes': dest.stat().st_size,
               'bin_prefix_preserved': CUT, 'skeleton': len(old), 'animations': len(c['animations']),
               'native_bind_delta': delta, 'images_replaced': image_names,
               'morphs': {m['name']: len(m['weights']) for m in c['meshes'] if 'weights' in m},
               'shape_edit': 'none',
               'triangles': sum(by_node.values()), 'triangles_per_node': by_node}
    dest.with_suffix('.lock.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print('R11_GRAFT_OK', digest, len(cb), sum(by_node.values()))


if __name__ == '__main__':
    pack(*map(Path, sys.argv[1:4]))
