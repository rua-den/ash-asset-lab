"""Read-only field parity against R17. A zero delta is not a zero-contact claim.
No switches: strict comparison. --report-only: print every field difference
without exiting for changed numbers. Sample targets and input digests remain
mandatory in either mode.
"""
from hashlib import sha256
from pathlib import Path
import argparse
import json

OLD = '9c0f8490a38afe7b57a5a5ebd1939faf0adb6fe5b7f106c9650b7c7504d7eb6f'
NEW = 'ffe9cdd81094b77028d682f0830402d69a82cc49924fed79c874b3da4eb1f28f'


def differences(x, y, path=''):
    if x == y:
        return
    if isinstance(x, dict) and isinstance(y, dict):
        for key in sorted(set(x) | set(y)):
            p = path + '/' + key
            if key not in x or key not in y:
                yield {'path': p, 'before': x.get(key), 'after': y.get(key), 'key_changed': True}
            else:
                yield from differences(x[key], y[key], p)
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for j, (a, b) in enumerate(zip(x, y)):
            yield from differences(a, b, path + '/' + str(j))
    else:
        yield {'path': path, 'before': x, 'after': y}


def compare(root):
    result = {'baseline': OLD, 'candidate': NEW, 'strict_parity': True, 'tables': {}}
    for name, code, samples in (
        ('yoke', 'total_samples', 658), ('trim', 'total_samples', 658),
        ('leather', 'total_samples', 658), ('reimport', 'total_samples', 658),
        ('extra', 'sample_count', 658), ('sprint', 'sprint_samples', 97),
        ('dense', 'total_samples', 3616)):
        a, b = (json.loads((root / rev / (name + '.json')).read_text())
                for rev in ('kagari_r17', 'kagari_r18'))
        assert a.pop('sha256') == OLD and b.pop('sha256') == NEW
        assert a[code] == b[code] == samples
        changed = list(differences(a, b))
        assert bool(changed) == (a != b)
        for row in changed:
            path = row['path'].split('/')
            if len(path) == 7 and path[1] == 'motion' and path[3] == 'hits':
                m, h = int(path[2]), int(path[4])
                row['clip'] = b['motion'][m]['name']
                row['frame'] = b['motion'][m]['hits'][h][0]
        result['strict_parity'] &= not changed
        hashes = [sha256(json.dumps(q, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
                  for q in (a, b)]
        result['tables'][name] = {'samples': samples, 'source': hashes[0],
                                  'candidate': hashes[1], 'changed_fields': changed}
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Checks must be enabled')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--report-only', action='store_true')
    args = cli.parse_args()
    receipt = compare(Path(__file__).resolve().parents[2] / 'reports')
    print(json.dumps(receipt, indent=2))
    if not args.report_only and not receipt['strict_parity']:
        raise SystemExit('Strict field parity failed: inspect changed_fields')
