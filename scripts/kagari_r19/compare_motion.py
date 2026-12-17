"""Compare exact R18 and R19 contact diagnostics without hiding inherited pairs."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


TABLES = {
    'yoke': ('total_samples', 658), 'trim': ('total_samples', 658),
    'leather': ('total_samples', 658), 'dense': ('total_samples', 3616),
    'sprint': ('sprint_samples', 97), 'extras': ('sample_count', 658)
}
R18 = 'ffe9cdd81094b77028d682f0830402d69a82cc49924fed79c874b3da4eb1f28f'


def checksum(q):
    return sha256(json.dumps(q, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


def contact(q):
    for k, n in q.get('rest', {}).items():
        if n:
            yield ('rest', 0, k), n
    for row in q.get('motion', []):
        for f, hits in row['hits']:
            for k, n in hits.items():
                if n:
                    yield (row['name'], f, k), n


def compare(root, left, right, digest):
    result = {'R18': R18, 'R19': digest, 'tables': {}, 'new_touch_states': 0}
    for name, (samples_key, expected) in TABLES.items():
        a, b = [json.loads((root / f'{who}.{name}.json').read_text()) for who in (left, right)]
        assert a.pop('sha256') == R18 and b.pop('sha256') == digest, name
        assert a[samples_key] == b[samples_key] == expected, name
        rec = {'samples': expected, 'strict_payload_equal': a == b,
               'source_payload': checksum(a), 'final_payload': checksum(b)}
        if name in ('yoke', 'trim', 'leather'):
            A, B = (dict(contact(q)) for q in (a, b))
            changed = []
            pa = Counter()
            pb = Counter()
            for (clip, frame, pair), n in sorted({**A, **B}.items()):
                key = (clip, frame, pair)
                prior = A.get(key, 0)
                now = B.get(key, 0)
                pa[pair] += prior
                pb[pair] += now
                if prior != now:
                    changed.append({'clip': clip, 'frame': frame, 'pair': pair,
                                    'before': prior, 'after': now,
                                    'new_presence': not prior and bool(now)})
            added = sorted(set(B)-set(A))
            rec.update({'added': added, 'removed': sorted(set(A)-set(B)),
                        'pair_changes': changed, 'count_before': dict(pa), 'count_after': dict(pb)})
            result['new_touch_states'] += len(added)
            # Visibility checks are necessary even when the count falls.
        else:
            # The R19 edit does not reach any non-facial sprint or collar
            # region. Differences here require an explicit review.
            assert a == b, f'Changed frozen {name} payload'
        result['tables'][name] = rec
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    ap = argparse.ArgumentParser()
    ap.add_argument('root', type=Path)
    ap.add_argument('source')
    ap.add_argument('trial')
    ap.add_argument('digest')
    ap.add_argument('receipt', type=Path)
    args = ap.parse_args()
    result = compare(args.root, args.source, args.trial, args.digest)
    args.receipt.write_text(json.dumps(result, indent=2) + '\n')
    for name, info in result['tables'].items():
        print('R19 MOTION', name, info['samples'], info['strict_payload_equal'],
              'changed contacts', len(info.get('pair_changes', ())),
              'new pose/pair states', len(info.get('added', ())))
    if result['new_touch_states']:
        raise SystemExit('New contact states require a fixed asset or explicit review')
