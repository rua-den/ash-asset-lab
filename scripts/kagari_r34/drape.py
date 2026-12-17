"""Edit just Kagari's continuous long cape against Standing and Running 03_Profiles."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

import bpy
import numpy as np

SOURCE = '7ca785b4a5bb7551c536357f4d122838d46ab7b16e2049342a75010b8c56737b'


def fade(a, b, v):
    t = np.clip((v-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def pleat(v):
    # The UV grid runs from neck to seam, then turns under for five rows.
    # Give the rolled edge the exact same displacement as the last cloth row.
    row, column = np.indices((36, 43))
    r = np.minimum(row, 30)
    side = np.abs(column-21)/21
    # Control points at the sewn hem in mm, read from outside in. The outer
    # pleats return twice in depth so each presents a distinct edge in profile.
    lateral = [271, 296, 300, 275, 244, 234, 256, 253, 221, 194, 176,
               161, 143, 128, 110, 93, 77, 63, 49, 34, 19, 0]
    depth = [80, 89, 121, 142, 148, 162, 194, 227, 242, 249, 274,
             299, 308, 294, 266, 230, 202, 184, 155, 132, 125, 130]
    height = [452, 465, 469, 462, 446, 413, 385, 377, 388, 407, 421,
              413, 402, 395, 374, 361, 350, 344, 338, 334, 333, 335]
    index = 21-np.abs(column-21)
    edge = fade(.50, 1, side)
    cut = v[r, column]
    delta = np.zeros_like(v)
    # The centre clears the spine and seat. Depth increases continuously
    # below the shoulders instead of folding out and back at the waist.
    center = np.interp(r, [0, 2, 5, 9, 15, 21, 26, 30],
                      [164, 173, 188, 205, 232, 249, 263, 278])
    spread = fade(2, 30, r)**.64
    # The centre return curls in below the knee. Keep it behind the pelvis.
    roll = fade(17, 30, r)
    fold = spread + (roll-spread)*(1-fade(.18, .53, side))
    z = -center+(278-np.asarray(depth)[index])*fold
    z += 57*edge*fade(2, 6, r)*(1-spread)
    z += 7*np.cos(5*np.pi*side+.27)*(1-spread)
    delta[:, :, 2] = (z-cut[:, :, 2])*fade(2, 5, r)
    delta[:, :, 0] = (np.sign(column-21)*np.asarray(lateral)[index]-
                      v[30, :, 0])*spread
    delta[:, :, 1] = (np.asarray(height)[index]-v[30, :, 1])*fade(5, 30, r)
    return delta


def trail(wind_pose):
    # Shape the trailing hem in the pelvis coordinate frame. The edge
    # comes forward under the arm while the centre rises in the wake.
    row, column = np.indices((36, 43))
    r = np.minimum(row, 30)
    side = np.abs(column-21)/21
    edge = fade(.25, 1, side)
    t = np.clip((r-7)/23, 0, 1)
    phase = side*4.1*np.pi+.65*t
    wave = np.cos(phase)
    goal = np.empty_like(wind_pose)
    goal[:, :, 0] = (column-21)/21*(172+258*t) + np.sign(column-21)*(
        np.sin(phase)*21*t*fade(.05, .55, side))
    goal[:, :, 1] = 1210-592*t + 44*wave*t + 96*np.sin(np.pi*t)*(1-1.62*edge)
    goal[:, :, 2] = (-265-605*t + 534*edge*t -
                     (103+51*edge)*np.sin(np.pi*t) + 20*wave*t)
    # Leave the shoulder attachment and the original moving crease intact.
    weight = fade(6, 16, r)[:, :, None]
    # Retain a portion of the air-loaded folds. Bring the hanging edge
    # alongside the thigh instead of stretching it behind the heel.
    low = np.zeros_like(wind_pose)
    lift = fade(4, 30, r)
    carry = np.interp(r, [0, 5, 9, 12, 16, 22, 30], [0, 0, 109, 217, 321, 394, 486])
    low[:, :, 2] = 107*lift + carry*edge
    low[:, :, 1] = (-57+27*np.sin(4*np.pi*side+.42))*lift + edge*(
        51*fade(6, 15, r)+209*fade(15, 30, r))
    low[:, :, 0] = -np.sign(column-21)*edge*lift*53
    weight *= (1-.64*edge)[:, :, None]
    motion = (goal-wind_pose[r, column])*weight*.52 + low*(1-weight*.52)
    # Soften the central peak in the rear view. Two shallow folds run from
    # the shoulder down the flanks and curl into the trailing hem.
    middle = np.exp(-(side/.19)**2)
    flank = fade(.28, .65, side)
    scallop = np.sin(5.7*np.pi*side+.064*r)
    motion[:, :, 1] += fade(10, 30, r)*(-102*middle + 48*edge + 11*scallop)
    motion[:, :, 0] += np.sign(column-21)*lift*flank*(32*scallop-16*edge)
    motion[:, :, 2] += lift*(43*middle + 25*scallop)
    # Untwist the outer fan so the fabric never doubles back through the arm.
    across = (column-21)/21
    sweep = wind_pose+motion
    u = fade(3, 7, r)*fade(.38, .76, side)
    span = np.interp(r, [0, 5, 9, 15, 22, 30], [126, 168, 192, 248, 348, 456])
    sweep[:, :, 0] += u*(across*span-sweep[:, :, 0])
    drop = np.interp(r, [0, 6, 10, 16, 22, 30], [1462, 1195, 1045, 895, 776, 666])
    depth = np.interp(r, [0, 6, 10, 16, 22, 30], [141, 224, 221, 246, 310, 397])
    outside = fade(6, 12, r)*fade(.56, .9, side)
    sweep[:, :, 1] += outside*(drop+52*wave*lift-sweep[:, :, 1])
    sweep[:, :, 2] += outside*(-depth-420*(1-side)-sweep[:, :, 2])
    # Hold a high ridge over the trailing foot and a low return by the
    # thigh. Vary the ridge across the width to catch the side light.
    wake = fade(7, 20, r)*(1-fade(24, 31, r))
    ripples = np.cos(5.1*np.pi*side+.066*r-.55)
    core = 1-fade(.35, .59, side)
    sweep[:, :, 1] += core*(48*wake - 6*lift)*(1-edge)
    sweep[:, :, 1] += (34*ripples*core - 24)*fade(7, 19, r)
    sweep[:, :, 2] += -31*lift*core + 21*fade(8, 17, r)
    sweep[:, :, 0] += core*np.sign(across)*fade(.04, .53, side)*fade(7, 20, r)*(
        9*np.sin(5.1*np.pi*side+.066*r-.55))
    return sweep-wind_pose


def stride(close):
    # The idle and weapon stances plant one foot behind the body. The cuff
    # must follow that foot rather than cutting through the raised calf.
    row, col = np.indices((36, 43))
    r = np.minimum(30, row)
    side = np.abs(col-21)/21
    room = .35*fade(.45, 1, side)*fade(11, 18, r)*fade(30, 21, r)
    keep = .11*fade(6, 10, r)*(1-fade(16, 24, r)) + room
    keep += .24*fade(12, 30, r)*(1-fade(.12, .36, side))
    diff = close*keep[:, :, None]
    diff[:, :, 2] -= 25*np.exp(-((r-7)/3)**2)*fade(.40, .75, side)*fade(1, .78, side)
    diff[:, :, 2] -= 19*fade(18, 26, r)*fade(.16, .34, side)*fade(.85, .6, side)
    diff[:, :, 0] = 0
    return diff


def roll_hem(v):
    # Roll a five-row return off the current surface instead of translating
    # the old seam through the new folds. This also respects its original UVs.
    def unit(x):
        return x/np.linalg.norm(x, axis=1, keepdims=True)
    across = unit(np.gradient(v[30], axis=0))
    inward = unit(np.cross(v[30]-v[29], across))
    down = np.cross(across, inward)
    radius = np.array([.32, 1.2, 2.4, 3.12, 3.3])[:, None, None]
    turn = np.array([1.0, 1.48, 1.1, .15, -.95])[:, None, None]
    v[31:] = v[30]+turn*down+radius*inward
    return v


def add_stride(doc, buf, cape, p, pos, norm):
    # Extend only the cape weight vectors. Preserve shared sampler inputs,
    # all nine original weights and every skeletal animation channel.
    def append(data, kind):
        packed = np.asarray(data, dtype='<f4').tobytes()
        view = dict(buffer=0, byteOffset=len(buf), byteLength=len(packed))
        ac = dict(componentType=5126, bufferView=len(doc['bufferViews']),
                  count=len(data), type=kind)
        if kind == 'VEC3':
            view['target'] = 34962
            ac.update(min=data.min(0).tolist(), max=data.max(0).tolist())
        doc['bufferViews'].append(view)
        doc['accessors'].append(ac)
        buf.extend(packed)
        return len(doc['accessors'])-1

    p['targets'].append({'POSITION': append(pos.reshape(-1, 3).astype('f'), 'VEC3'),
                         'NORMAL': append(norm.astype('f'), 'VEC3')})
    cape['weights'].append(0.)
    cape['extras']['targetNames'].append('R34_StrideRoom')
    cache = {}
    for clip in doc['animations']:
        for chan in clip['channels']:
            target = chan['target']
            if target['path'] != 'weights' or doc['nodes'][target['node']].get('mesh') != 5:
                continue
            sampler = clip['samplers'][chan['sampler']]
            old = sampler['output']
            active = clip['name'] not in ('A_TPose', 'Sprint_Loop')
            key = (old, active)
            if key not in cache:
                ac = doc['accessors'][old]
                view = doc['bufferViews'][ac['bufferView']]
                start = view.get('byteOffset', 0)+ac.get('byteOffset', 0)
                values = np.frombuffer(buf, '<f4', ac['count'], start).copy().reshape(-1, 9)
                extra = 1-values[:, 0] if active else np.zeros(len(values), dtype='f')
                cache[key] = append(np.column_stack((values, extra)).ravel(), 'SCALAR')
            sampler['output'] = cache[key]
    doc['buffers'][0]['byteLength'] = len(buf)


def sculpt(points, triangles, label):
    mesh = bpy.data.meshes.new(label)
    try:
        co = points.reshape(-1, 3)[:, [0, 2, 1]]*[.001, -.001, .001]
        mesh.from_pydata(co, [], triangles.tolist())
        mesh.update()
        if mesh.validate():
            raise ValueError('Invalid cape mesh in '+label)
        normals = np.empty(co.shape, dtype='f')
        mesh.vertices.foreach_get('normal', normals.ravel())
        if not np.allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-4):
            raise ValueError('Degenerate normal in '+label)
        return normals[:, [0, 2, 1]]*[1, 1, -1]
    finally:
        bpy.data.meshes.remove(mesh)


def build(source, dest):
    src = source.read_bytes()
    if hashlib.sha256(src).hexdigest() != SOURCE:
        raise ValueError('Expected the verified R33 GLB')
    size = struct.unpack_from('<I', src, 12)[0]
    doc = json.loads(src[20:20+size])
    buf = bytearray(src[28+size:])

    def array(i):
        item = doc['accessors'][i]
        view = doc['bufferViews'][item['bufferView']]
        offset = view.get('byteOffset', 0)+item.get('byteOffset', 0)
        dtype = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[item['componentType']]
        cols = {'VEC3': 3, 'SCALAR': 1}[item['type']]
        assert 'byteStride' not in view
        return np.frombuffer(buf, dtype, item['count']*cols, offset).reshape(-1, cols)

    def put(i, values):
        item = doc['accessors'][i]
        out = array(i)
        out[:] = values.reshape(-1, 3)
        if 'min' in item:
            item.update(min=out.min(0).tolist(), max=out.max(0).tolist())

    cape = next(m for m in doc['meshes'] if m['name'] == 'K_Cape_R2_Seamed')
    p = cape['primitives'][0]
    a = p['attributes']
    targets = dict(zip(cape['extras']['targetNames'], p['targets']))
    air, fast = targets['AirLoad'], targets['V12_FastCurtain']
    triangles = array(p['indices']).reshape(-1, 3).copy()
    def grid(attr):
        return array(attr['POSITION']).astype(float).reshape(36, 43, 3)*1000

    rest, wind, sprint = grid(a), grid(air), grid(fast)
    edit = pleat(rest)
    # Extra room where the sleeve swings past the left return in PickUp_Table.
    row, col = np.indices((36, 43))
    wind[:, :, 2] -= 18*np.exp(-((row-7.6)/2.3)**2-((col-6)/3.3)**2)
    flowing = trail(rest+wind+.94*sprint)
    new = roll_hem(rest+edit)
    # Sprint_Loop is the only source clip with FastCurtain, at weight .94.
    gust_pose = roll_hem(rest+wind)
    fast_pose = roll_hem(rest+wind+.94*sprint+flowing)
    wind_new = gust_pose-new
    sprint_new = (fast_pose-gust_pose)/.94
    for name in ('LongLagPos', 'LongLagNeg', 'CurlPos', 'CurlNeg'):
        shape = targets[name]
        shift = grid(shape)
        shift[31:] = shift[30]
        put(shape['POSITION'], shift*.001)
    basis = sculpt(new, triangles, 'Standing')
    gust = sculpt(new+wind_new, triangles, 'Air load')
    run = sculpt(new+wind_new+.94*sprint_new, triangles, 'Sprint')
    for attr, pos, norm in [(a, new, basis), (air, wind_new, gust-basis),
                            (fast, sprint_new, (run-gust)/.94)]:
        put(attr['POSITION'], pos*.001)
        put(attr['NORMAL'], norm)

    # BrakeLift is sparse. Carry its last cloth row through the rolled hem.
    lift = doc['accessors'][targets['BrakeLift']['POSITION']]
    brake = lift['sparse']
    assert brake['indices']['componentType'] == 5123

    def sparse_view(kind, dtype, width):
        part = brake[kind]
        offset = doc['bufferViews'][part['bufferView']].get('byteOffset', 0)
        offset += part.get('byteOffset', 0)
        return np.frombuffer(buf, dtype, brake['count']*width, offset).reshape(-1, width)

    indices = sparse_view('indices', '<u2', 1).ravel().copy()
    values = sparse_view('values', '<f4', 3)
    lut = np.zeros((36*43, 3), 'f')
    lut[indices] = values
    seam = indices >= 27*43
    w = fade(26, 29, indices[seam]//43)[:, None]
    values[seam] += w*(lut[30*43+indices[seam]%43]-values[seam])
    lut[indices] = values
    lift.update(min=lut.min(0).tolist(), max=lut.max(0).tolist())
    del values

    walking = roll_hem(rest+stride(edit))
    walk_normals = sculpt(walking, triangles, 'Stride')
    add_stride(doc, buf, cape, p, (walking-new)*.001, walk_normals-basis)
    doc['asset']['generator'] = 'ASH Asset Lab / Kagari R34 / R33 ae625e61'
    header = json.dumps(doc, separators=(',', ':'), allow_nan=False).encode()
    header += b' '*(-len(header) % 4)
    dest.parent.mkdir(exist_ok=True, parents=True)
    with dest.open('wb') as f:
        f.write(struct.pack('<4s4I', b'glTF', 2, 28+len(header)+len(buf), len(header), 1313821514))
        f.write(header)
        f.write(struct.pack('<I4s', len(buf), b'BIN\0'))
        f.write(buf)
    print('R34 SHA-256', hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('dest', type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.dest.resolve():
        parser.error('Choose a separate output file')
    build(args.source, args.dest)
