"""Kagari E: append face/hair deltas from a native Blender export onto exact B.

Rig, nodes, skins, animations and every other mesh stay byte-identical to B
(the whole B BIN is kept as an exact prefix). Changed:
  * Eyes, Eyebrows: POSITION + NORMAL (same topology/index order)
  * Superhero_Female: whole primitive (native export re-splits 3 normals); every
    vertex below the head is checked identical (position, UV, skin by bone name)
  * K_Hair: whole primitive (fringe has two extra card layers, same Head skin)
  JOINTS_0 of replaced primitives is remapped from native to B joint order.
  * MI_Superhero_Female base-colour texture (facial patch repaint)
  * MI_Eyes base-colour texture (Goal V1.2 iris) + roughnessFactor (crisper catchlight)
  * MI_Hair_2 baseColorFactor / roughnessFactor (darker, matte brows)
Usage: python finalize.py B.glb native.glb out.glb
"""
from copy import deepcopy
from pathlib import Path
import hashlib, json, struct, sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_goal_combat'))
from graft import read, dump, dense, max_delta  # noqa: E402

BASE = '02390cd3f06907a20a97243500e7b6e765580cf1cd71ec14a29e9275bb462730'
GEOM = {'Eyes', 'Eyebrows'}
FULL = {'Superhero_Female', 'K_Hair'}
COMP = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}
LANE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def values(g, b, i):
    a = g['accessors'][i]; q = g['bufferViews'][a['bufferView']]
    n = LANE[a['type']]; fmt = struct.Struct('<' + COMP[a['componentType']] * n)
    stride = q.get('byteStride', fmt.size); start = q.get('byteOffset', 0) + a.get('byteOffset', 0)
    assert q['buffer'] == 0 and 'sparse' not in a
    return [fmt.unpack_from(b, start + k * stride) for k in range(a['count'])]


def run(orig, native, out):
    a, b, sha_b = read(orig); n, nb, sha_n = read(native)
    assert sha_b == BASE, sha_b
    g = deepcopy(a); binary = bytearray(b)
    idx = lambda lst: {r.get('name'): i for i, r in enumerate(lst)}
    an, nn = idx(a['nodes']), idx(n['nodes'])
    (as_,), (ns_,) = a['skins'], n['skins']
    joints = lambda d, s: [d['nodes'][x]['name'] for x in s['joints']]
    jn = joints(a, as_)
    jnat = joints(n, ns_)
    assert len(jn) == 65 and sorted(jn) == sorted(jnat), 'joint set differs'
    remap = [jn.index(x) for x in jnat]  # native joint index -> B joint index
    ia, inn = dense(a, b, as_['inverseBindMatrices'], 'MAT4'), dense(n, nb, ns_['inverseBindMatrices'], 'MAT4')
    assert max_delta(ia, [inn[jnat.index(x)] for x in jn]) < 2e-5, 'inverse binds differ'
    take = {}

    def spill(src, kind):
        k = (kind, src)
        if k in take: return take[k]
        q = deepcopy(n[kind][src])
        if kind == 'bufferViews':
            s0 = q.get('byteOffset', 0); span = q['byteLength']
            binary.extend(b'\0' * (-len(binary) % 4))
            q['byteOffset'] = len(binary); binary.extend(nb[s0:s0 + span])
        else:
            assert 'sparse' not in q and 'uri' not in q
            q['bufferView'] = spill(q['bufferView'], 'bufferViews')
        i = len(g[kind]); g[kind].append(q); take[k] = i; return i

    am_ = idx(a['materials']); nm_ = idx(n['materials'])

    def norm(d, bb, acc_i, key):
        acc = d['accessors'][acc_i]; v = values(d, bb, acc_i)
        if key.startswith('COLOR') and acc.get('normalized'):
            m = {5121: 255.0, 5123: 65535.0}[acc['componentType']]
            v = [tuple(c / m for c in t) for t in v]
        return [t[:3] if key.startswith('COLOR') else t for t in v]

    def wnames(d, bb, prim, perm):
        js = values(d, bb, prim['attributes']['JOINTS_0']); ws = values(d, bb, prim['attributes']['WEIGHTS_0'])
        return [tuple(sorted((jn[perm[j]], round(w, 4)) for j, w in zip(J, W) if w > 1e-6)) for J, W in zip(js, ws)]

    ident = list(range(65))
    stats = {}; allowed_meshes = set()
    for name in sorted(GEOM | FULL):
        am = a['nodes'][an[name]]['mesh']; nm = n['nodes'][nn[name]]['mesh']
        allowed_meshes.add(am)
        (op,), (src,) = a['meshes'][am]['primitives'], n['meshes'][nm]['primitives']
        dst, = g['meshes'][am]['primitives']
        x, y = op['attributes'], src['attributes']
        assert x.keys() == y.keys(), (name, x.keys(), y.keys())
        assert n['materials'][src['material']]['name'] == a['materials'][op['material']]['name']
        wa, wn = wnames(a, b, op, ident), wnames(n, nb, src, remap)
        if name in GEOM:
            assert values(a, b, op['indices']) == values(n, nb, src['indices']), (name, 'index order')
            assert wa == wn, (name, 'skin weights')
            for k in x.keys() - {'POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0'}:
                assert max_delta(norm(a, b, x[k], k), norm(n, nb, y[k], k)) < 2e-3, (name, k)
            av, nv = values(a, b, x['POSITION']), values(n, nb, y['POSITION'])
            assert max_delta(av, nv) < 0.012, (name, max_delta(av, nv))
            moved = [i for i, (v, w) in enumerate(zip(av, nv)) if max(abs(t - u) for t, u in zip(v, w)) > 1e-6]
            assert moved and all(av[i][1] > 1.50 for i in moved), name  # head only (glTF Y-up)
            for k in ('POSITION', 'NORMAL'): dst['attributes'][k] = spill(y[k], 'accessors')
            stats[name] = {'mode': 'position+normal', 'vertices_moved': len(moved), 'max_mm': round(max_delta(av, nv) * 1000, 2)}
            continue
        # full primitive: every native vertex must carry a B (uv0 -> skin) pair; body below the head unchanged
        ua, un = values(a, b, x['TEXCOORD_0']), values(n, nb, y['TEXCOORD_0'])
        pa_, pn_ = values(a, b, x['POSITION']), values(n, nb, y['POSITION'])
        ref = {}
        for u, w in zip(ua, wa): ref.setdefault(tuple(round(c, 5) for c in u), set()).add(w)
        bad = [i for i, (u, w) in enumerate(zip(un, wn)) if w not in ref.get(tuple(round(c, 5) for c in u), ())]
        assert not bad, (name, 'skin/uv mismatch', len(bad))
        # below-head body: two-way cover within 0.1 mm / 1e-4 UV and identical skin (native may add exact duplicate splits)
        def grid(P, U, W):
            G = {}
            for i, (q, u, w) in enumerate(zip(P, U, W)):
                if q[1] <= 1.50: G.setdefault(tuple(int(c * 1000) for c in q), []).append((q, u, w))
            return G
        def covered(q, u, w, G):
            k = tuple(int(c * 1000) for c in q)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for q2, u2, w2 in G.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                            if max(abs(s_ - t) for s_, t in zip(q, q2)) < 1e-4 and max(abs(s_ - t) for s_, t in zip(u, u2)) < 1e-4 and w == w2:
                                return True
            return False
        Ga, Gn = grid(pa_, ua, wa), grid(pn_, un, wn)
        miss_n = sum(not covered(q, u, w, Ga) for q, u, w in zip(pn_, un, wn) if q[1] <= 1.50)
        miss_a = sum(not covered(q, u, w, Gn) for q, u, w in zip(pa_, ua, wa) if q[1] <= 1.50)
        assert miss_n == 0 and miss_a == 0, (name, 'below-head vertices changed', miss_n, miss_a)
        body_a = [1 for q in pa_ if q[1] <= 1.50]; body_n = [1 for q in pn_ if q[1] <= 1.50]
        dst['attributes'] = {k: spill(v, 'accessors') for k, v in y.items() if k != 'JOINTS_0'}
        ja_ = n['accessors'][y['JOINTS_0']]
        nj = [tuple(remap[j] for j in js) for js in values(n, nb, y['JOINTS_0'])]
        raw = b''.join(struct.pack('<4' + COMP[ja_['componentType']], *js) for js in nj)
        binary.extend(b'\0' * (-len(binary) % 4))
        g['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(raw), 'target': 34962})
        binary.extend(raw)
        acc = {k: v for k, v in ja_.items() if k not in ('bufferView', 'byteOffset')}
        acc['bufferView'] = len(g['bufferViews']) - 1
        g['accessors'].append(acc); dst['attributes']['JOINTS_0'] = len(g['accessors']) - 1
        dst['indices'] = spill(src['indices'], 'accessors')
        stats[name] = {'mode': 'full primitive', 'vertices_b': len(ua), 'vertices_e': len(un),
                       'below_head_vertices_identical': len(body_a), 'native_duplicate_splits': len(body_n) - len(body_a)}

    allowed_mat = set()
    for mname in ('MI_Superhero_Female', 'MI_Eyes'):
        i, j = am_[mname], nm_[mname]; allowed_mat.add(i)
        slot = g['materials'][i]['pbrMetallicRoughness']['baseColorTexture']
        other = n['materials'][j]['pbrMetallicRoughness']['baseColorTexture']
        tex = deepcopy(g['textures'][slot['index']])
        tex['source'] = spill(n['textures'][other['index']]['source'], 'images')
        slot['index'] = len(g['textures']); g['textures'].append(tex)
    pe = n['materials'][nm_['MI_Eyes']]['pbrMetallicRoughness']
    if 'roughnessFactor' in pe:
        g['materials'][am_['MI_Eyes']]['pbrMetallicRoughness']['roughnessFactor'] = pe['roughnessFactor']
    i, j = am_['MI_Hair_2'], nm_['MI_Hair_2']; allowed_mat.add(i)
    pa, pn = g['materials'][i]['pbrMetallicRoughness'], n['materials'][j]['pbrMetallicRoughness']
    for k in ('baseColorFactor', 'roughnessFactor'):
        if k in pn: pa[k] = pn[k]

    for k in ('nodes', 'skins', 'scenes', 'scene', 'animations', 'samplers'):
        assert a.get(k) == g.get(k), k
    assert all(x == y for q, (x, y) in enumerate(zip(a['meshes'], g['meshes'])) if q not in allowed_meshes)
    assert all(x == y for q, (x, y) in enumerate(zip(a['materials'], g['materials'])) if q not in allowed_mat)
    for k in ('images', 'textures', 'accessors', 'bufferViews'):
        assert a[k] == g[k][:len(a[k])], k
    assert bytes(binary[:len(b)]) == b
    dump(out, g, binary)
    q, z, sha = read(out)
    assert q['animations'] == a['animations'] and len(q['animations']) == 53 and z[:len(b)] == b
    lock = {'base_b': sha_b, 'candidate': sha, 'native': sha_n, 'b_bin_exact_prefix_bytes': len(b),
            'appended_bin_bytes': len(z) - len(b), 'exact_rig_nodes_animations': True,
            'mesh_deltas': stats, 'materials_changed': ['MI_Superhero_Female(baseColorTexture)', 'MI_Eyes(baseColorTexture, roughnessFactor)', 'MI_Hair_2(factors)'],
            'mi_eyes_roughness': g['materials'][am_['MI_Eyes']]['pbrMetallicRoughness'].get('roughnessFactor'),
            'mi_hair_2': {k: pa.get(k) for k in ('baseColorFactor', 'roughnessFactor')}}
    out.with_name('exact-b-lock.json').write_text(json.dumps(lock, indent=2) + '\n')
    print('KAGARI_E_EXACT_B_LOCK', sha, len(z) - len(b))


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:4]))
