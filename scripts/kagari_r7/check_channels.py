"""Fail if legacy rig checker rejects anything except the same three R6 mesh morph channels.

This does not alter or waive the legacy result. It separately checks the
non-skeletal targets and the exact immutable clip+rig data against R6.
"""
from collections import Counter
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lock import read, R6, CUT

if not __debug__:
    raise RuntimeError('Run the checks without -O or -OO')
before, after, base_rig, trial_rig = map(Path,sys.argv[1:5])
a,b,h = read(before)
d,e,k = read(after)
assert h == R6 and e[:CUT] == b[:CUT]
for kind in ('nodes','skins','animations','scenes','scene'):
    assert a.get(kind) == d.get(kind)
legacy = [json.loads(path.read_text()) for path in (base_rig, trial_rig)]
assert legacy[0]['animations'] == legacy[1]['animations']
assert legacy[0]['skeleton'] == legacy[1]['skeleton']
for entry in legacy:
    assert entry['errors'] == ['animation channels with invalid or non-original joint targets']
    assert not entry['rigid_primitives'] and entry['animations']['bad_targets'] == 0
    assert set(entry['animations']['targets_not_in_original_skeleton']) == {'K_Cape','K_Mantle','K_Outfit'}
    assert all(not v['influences_out_of_range'] and not v['unweighted']
               and not v['verts_sum_off_by_over_0_01'] for v in entry['primitives'])
weights = Counter()
bones = set(d['skins'][0]['joints'])
for an in d['animations']:
    for ch in an['channels']:
        t=ch['target']
        sampler=an['samplers'][ch['sampler']]
        source=d['accessors'][sampler['input']]
        target=d['accessors'][sampler['output']]
        if t['node'] in bones:
            assert t['path'] in {'rotation','translation','scale'}
        else:
            assert t['path']=='weights'
            node=d['nodes'][t['node']]
            name=node['name']
            count={'K_Cape':9,'K_Mantle':2,'K_Outfit':2}[name]
            m=d['meshes'][node['mesh']]
            assert len(m['weights'])==count==len(m['extras']['targetNames'])
            assert all(len(p['targets'])==count for p in m['primitives'])
            assert target['type']=='SCALAR'
            assert target['count']==source['count']*count*(3 if sampler.get('interpolation')=='CUBICSPLINE' else 1)
            weights[name]+=1
assert len(bones)==65 and len(d['animations'])==53 and len(weights)==3
print('R7_CHANNELS_OK',k,dict(weights),'nonjoint channels are original weight tracks, not missing bones')
