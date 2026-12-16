"""Carry live Blender face, hair and hood edits into the single B runtime GLB.

Use with Python -I, passing exact B, the Blender native GLB (no clips)
and the output path. The original animation buffers are never re-encoded.
"""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_face_e'))
from finalize import BASE, read, dump, run, values, max_delta  # noqa: E402


def parts(doc, name):
    node = next(x for x in doc['nodes'] if x.get('name') == name)
    return doc['meshes'][node['mesh']]['primitives']


def weights(doc, buf, primitive):
    joints = [doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    attr = primitive['attributes']
    js = values(doc, buf, attr['JOINTS_0'])
    ws = values(doc, buf, attr['WEIGHTS_0'])
    return [sorted((joints[k], round(w, 4)) for k, w in zip(j, ww) if w > .00001)
            for j, ww in zip(js, ws)]


def finish(base, native, output):
    assert __debug__, 'Do not suppress validation assertions'
    with tempfile.TemporaryDirectory() as td:
        temp = Path(td) / 'face.glb'
        # The existing export checks exact inverse binds, joint names,
        # lower body UV+weight coverage and each original hair skin pair.
        run(base, native, temp)
        receipt = json.loads(temp.with_name('exact-b-lock.json').read_text())
        g, body, _ = read(temp)
    a, ab, sha = read(base)
    n, nb, n_sha = read(native)
    assert sha == BASE and n_sha == receipt['native']
    binout = bytearray(body)

    def copy_vector(index):
        acc = deepcopy(n['accessors'][index])
        assert 'sparse' not in acc and acc['type'] == 'VEC3' and acc['componentType'] == 5126
        bv = deepcopy(n['bufferViews'][acc['bufferView']])
        assert bv['buffer'] == 0
        offset = bv.get('byteOffset', 0)
        binout.extend(bytes(-len(binout) % 4))
        bv['byteOffset'] = len(binout)
        binout.extend(nb[offset:offset+bv['byteLength']])
        acc['bufferView'] = len(g['bufferViews'])
        g['bufferViews'].append(bv)
        g['accessors'].append(acc)
        return len(g['accessors']) - 1

    hood = parts(g, 'K_Hood')
    source = parts(n, 'K_Hood')
    identity = (('KGR_Look_WineOuter', 'KGR_Frame_Oxblood'),
                ('K_WineDark', 'KGR_Frame_Shade'),
                ('K_Brass', 'K_Brass.001'),
                ('K_Thread', 'KGR_Frame_Piping'))
    assert len(hood) == len(source) == len(identity)
    stats = {}
    for dst, src, (old, new) in zip(hood, source, identity):
        d, s = dst['attributes'], src['attributes']
        assert d.keys() == s.keys()
        assert values(a, ab, dst['indices']) == values(n, nb, src['indices'])
        assert weights(a, ab, dst) == weights(n, nb, src)
        for k in ('TEXCOORD_0', 'TEXCOORD_1'):
            assert max_delta(values(a, ab, d[k]), values(n, nb, s[k])) < 1e-6
        av, nv = values(a, ab, d['POSITION']), values(n, nb, s['POSITION'])
        assert max_delta(av, nv) < .07
        assert all(max(abs(x-y) for x,y in zip(p,q)) < 1e-6
                   for p,q in zip(av,nv) if p[1] <= 1.49)
        for key in ('POSITION', 'NORMAL'):
            dst['attributes'][key] = copy_vector(s[key])
        mat = deepcopy(a['materials'][dst['material']])
        edited = n['materials'][src['material']]
        assert (mat['name'],edited['name']) == (old,new)
        if old != 'K_Brass':
            # Local factors only. Reuse B textures, never alter the
            # original cloth material shared with cape and shoulders.
            tint = edited['pbrMetallicRoughness']['baseColorFactor']
            assert len(tint) == 4 and tint[3] == 1 and all(0 < c <= 1 for c in tint)
            mat['pbrMetallicRoughness']['baseColorFactor'] = tint
            if old == 'K_Thread':
                pbr = mat['pbrMetallicRoughness']
                linen = edited['pbrMetallicRoughness']
                assert 'metallicRoughnessTexture' not in linen
                pbr.pop('metallicRoughnessTexture', None)
                pbr['metallicFactor'] = linen['metallicFactor']
                pbr['roughnessFactor'] = linen['roughnessFactor']
            mat['name'] = new
            dst['material'] = len(g['materials'])
            g['materials'].append(mat)
        stats[old] = {'vertices':len(av), 'max_component_mm':round(1000*max_delta(av,nv),3)}
    hp, = parts(g, 'K_Hair')
    hs, = parts(n, 'K_Hair')
    assert all(row == [('Head',1.)] for row in weights(g,body,hp))
    roughness = n['materials'][hs['material']]['pbrMetallicRoughness']['roughnessFactor']
    assert .45 < roughness < .85
    g['materials'][hp['material']]['pbrMetallicRoughness']['roughnessFactor'] = roughness
    count = len(g['materials'])
    assert count == len(a['materials'])+3
    assert all(a[k] == g[k] for k in ('nodes','skins','animations','scenes','samplers'))
    for name in ('K_LeatherRig', 'K_Collar','K_Boots','K_Wraps'):
        assert parts(g,name) == parts(a,name)
    assert binout[:len(ab)] == ab and len(g['animations']) == 53
    dump(output,g,binout)
    check, result, sha = read(output)
    assert result[:len(ab)] == ab and check['nodes'] == a['nodes']
    assert check['animations'] == a['animations'] and check['skins'] == a['skins']
    receipt['candidate'] = sha
    receipt['appended_bin_bytes'] = len(result)-len(ab)
    receipt['mesh_deltas']['K_Hood'] = {'mode':'position+normal, original UV/skin/indices', 'parts':stats}
    receipt['materials_changed'].extend(['K_Hair(roughnessFactor)', 'K_Hood(3 isolated tints)'])
    output.with_name('exact-b-lock.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('FRAME_GRAFT_OK',sha)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Validation requires assertions')
    finish(*map(Path, sys.argv[1:4]))
