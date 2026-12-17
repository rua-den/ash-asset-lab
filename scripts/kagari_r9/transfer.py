"""R9 mesh package: transfer native Blender streams without touching R8 clips."""
from copy import deepcopy
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kagari_r8'))
from pack import COMP, CUT, chunk, dense, dump, max_delta, read, values, weight_names

R8 = '2a2f375ed474fb7547114efb7d6ba39af68933a6097b391f17af9ec754c3d876'
LOWER = {'K_Boots','K_BootWelts','K_Belt','K_Pouch','K_Hardware','K_LeatherRig','K_TrouserDetail'}
FACE = {'Eyebrows','Eyes','K_Hair','Superhero_Female'}
UPPER = {'K_Gloves','K_Wraps','K_Tailoring','K_Filigree'}
ALL = LOWER | FACE | UPPER


def transfer(source, native, dest):
    if not __debug__:
        raise RuntimeError('Checks must not be disabled')
    a,b,h = read(source)
    n,nb,hn = read(native)
    assert h == R8 and len(a['meshes']) == len(n['meshes']) == 22
    assert not n.get('animations') and not n.get('extensionsRequired')
    assert set(n.get('extensionsUsed', ())) <= set(a.get('extensionsUsed', ()))
    base, = a['skins']
    trial, = n['skins']
    old = [a['nodes'][i]['name'] for i in base['joints']]
    new = [n['nodes'][i]['name'] for i in trial['joints']]
    assert set(old) == set(new) and len(set(old)) == len(old) == len(new) == 65
    remap = [old.index(j) for j in new]
    ib = dense(a,b,base['inverseBindMatrices'],'MAT4')
    bm = dense(n,nb,trial['inverseBindMatrices'],'MAT4')
    delta = max_delta(ib, [bm[new.index(j)] for j in old])
    assert delta < 2.e-5
    g = deepcopy(a)
    out = bytearray(b[:CUT])
    av = next(i for i,r in enumerate(g['bufferViews']) if r.get('byteOffset',0) >= CUT)
    assert av == 11605
    assert all(v.get('byteOffset',0)+v['byteLength']<=CUT for v in a['bufferViews'][:av])
    assert all(max(s['input'], s['output']) < 11470 for x in a['animations'] for s in x['samplers'])
    assert base['inverseBindMatrices'] < 11470
    attr_views = [x['bufferView'] for x in a['accessors'][11470:] if 'bufferView' in x]
    assert len(set(attr_views)) == len(attr_views) and min(attr_views) >= av
    change = {}
    mats = {}
    texture_map = {}
    image_map = {}

    def place(i, j=None, payload=None):
        v = deepcopy(n['bufferViews'][i])
        assert v['buffer'] == 0 and 'extensions' not in v and 'byteStride' not in v
        raw = chunk(n,nb,i) if payload is None else payload
        if j is None:
            j = len(g['bufferViews'])
            g['bufferViews'].append({})
        assert j >= av and j not in change and v['byteLength'] == len(raw)
        g['bufferViews'][j] = v
        change[j] = raw
        return j

    def copy_attr(i, j, joints=False):
        src = deepcopy(n['accessors'][i])
        dst = a['accessors'][j]
        assert j >= 11470 and src['type'] == dst['type'] and 'sparse' not in src
        assert not src.get('byteOffset')
        payload = None
        if joints:
            assert src['type'] == 'VEC4' and src['componentType'] in (5121,5123)
            s = struct.Struct('<4'+COMP[src['componentType']])
            payload = b''.join(s.pack(*(remap[k] for k in row)) for row in values(n,nb,i))
        src['bufferView'] = place(src['bufferView'], dst['bufferView'], payload)
        g['accessors'][j] = src

    def atlas(k):
        if k in texture_map:
            return texture_map[k]
        tex = deepcopy(n['textures'][k])
        assert set(tex) == {'source','sampler'}
        sampler = n['samplers'][tex['sampler']]
        if sampler not in g['samplers']:
            g['samplers'].append(sampler)
        tex['sampler'] = g['samplers'].index(sampler)
        original = tex['source']
        if original not in image_map:
            im = deepcopy(n['images'][original])
            assert im['name'].startswith('KGR_R9_') and im['mimeType'] == 'image/png' and 'uri' not in im
            im['bufferView'] = place(im['bufferView'])
            image_map[original] = len(g['images'])
            g['images'].append(im)
        tex['source'] = image_map[original]
        if tex not in g['textures']:
            g['textures'].append(tex)
        texture_map[k] = g['textures'].index(tex)
        return texture_map[k]

    def material(i):
        if i in mats:
            return mats[i]
        mat = deepcopy(n['materials'][i])
        assert mat['name'].startswith('KGR_R9_')
        for scope,key in ((mat,'normalTexture'),(mat['pbrMetallicRoughness'],'baseColorTexture'),
                          (mat['pbrMetallicRoughness'],'metallicRoughnessTexture')):
            if key in scope:
                scope[key]['index'] = atlas(scope[key]['index'])
        mats[i] = len(g['materials'])
        g['materials'].append(mat)
        return mats[i]

    node_map = {x['name']:x for x in n['nodes'] if 'mesh' in x}
    assert len(node_map) == 22
    used = set()
    max_moves = {}
    for node in g['nodes']:
        name = node['name']
        if name not in ALL:
            continue
        src_node = node_map[name]
        assert src_node['skin'] == node['skin'] == 0 and set(src_node) <= {'name','mesh','skin'}
        before = g['meshes'][node['mesh']]
        after = n['meshes'][src_node['mesh']]
        assert 'weights' not in before and 'weights' not in after
        assert len(before['primitives']) == len(after['primitives'])
        for p,q in zip(before['primitives'],after['primitives']):
            assert q.get('mode',4) == 4 and not set(q)-{'material','indices','attributes','mode'}
            src, dst = q['attributes'], p['attributes']
            assert set(src) <= set(dst)
            if name != 'K_Gloves':
                assert set(src) == set(dst)
            mapped = weight_names(n,nb,src,new)
            if name in LOWER | FACE:
                ii = values(a,b,p['indices'])
                jj = values(n,nb,q['indices'])
                assert len(ii) == len(jj)
                previous = weight_names(a,b,dst,old)
                for (u,), (v,) in zip(ii,jj):
                    one, two = previous[u], mapped[v]
                    assert len(one) == len(two)
                    assert all(k==key and abs(w-wt)<1.e-5 for (k,w),(key,wt) in zip(one,two))
                pos = values(a,b,dst['POSITION'])
                newpos = values(n,nb,src['POSITION'])
                move = max_delta([pos[u] for u, in ii],[newpos[v] for v, in jj])
                max_moves[name] = max(max_moves.get(name,0), move)
                if name in LOWER:
                    assert move < .004
                if name == 'Superhero_Female':
                    assert all(max_delta([pos[u]],[newpos[v]])<1.e-6
                               for (u,),(v,) in zip(ii,jj) if pos[u][1] < 1.54)
            copy_attr(q['indices'], p['indices'])
            for key,i in src.items():
                copy_attr(i, dst[key], key=='JOINTS_0')
            p['attributes'] = {key:dst[key] for key in src}
            mat = n['materials'][q['material']]
            if mat['name'].startswith('KGR_R9_'):
                p['material'] = material(q['material'])
            else:
                assert name not in LOWER
                old_name = a['materials'][p['material']]['name']
                assert mat['name'] == old_name or mat['name'].startswith(old_name+'.')
        used.add(name)
    assert used == ALL
    for j in range(av,len(g['bufferViews'])):
        out.extend(bytes(-len(out)%4))
        g['bufferViews'][j]['byteOffset'] = len(out)
        raw = change[j] if j in change else chunk(a,b,j)
        assert len(raw) == g['bufferViews'][j]['byteLength']
        out.extend(raw)
    dump(dest,g,out)
    c, cb, sha = read(dest)
    assert len(c['animations']) == 53 and cb[:CUT] == b[:CUT]
    for key in ('nodes','skins','scenes','scene','animations'):
        assert c.get(key) == a.get(key)
    for key in ('images','textures','samplers','materials'):
        assert c[key][:len(a[key])] == a[key]
    assert c['accessors'][:11470] == a['accessors'][:11470]
    assert c['bufferViews'][:av] == a['bufferViews'][:av]
    for j in range(av,len(a['bufferViews'])):
        assert j in change or chunk(a,b,j) == chunk(c,cb,j)
    counts = {}
    for node in c['nodes']:
        if 'mesh' not in node:
            continue
        name = node['name']
        m = c['meshes'][node['mesh']]
        if name not in ALL:
            assert m == a['meshes'][node['mesh']]
            for p in m['primitives']:
                assert not any(c['accessors'][z].get('bufferView') in change
                               for z in [p['indices'], *p['attributes'].values()])
        for p in m['primitives']:
            weight_names(c,cb,p['attributes'],old)
        counts[name] = sum(c['accessors'][p['indices']]['count']//3 for p in m['primitives'])
    receipt = dict(source=h,native=hn,candidate=sha,bytes=dest.stat().st_size,
                   bin_prefix_preserved=CUT,skeleton=len(old),animations=len(c['animations']),
                   native_bind_delta=delta,exact_morph_meshes=['K_Cape','K_Mantle','K_Outfit'],
                   new_images=[im['name'] for im in c['images'][len(a['images']):]],
                   max_abs_component_shift_m=max_moves,
                   triangles=sum(counts.values()),triangles_per_node=counts)
    dest.with_suffix('.lock.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('R9_TRANSFER_OK',sha,len(cb),sum(counts.values()))


if __name__ == '__main__':
    transfer(*map(Path,sys.argv[1:4]))
