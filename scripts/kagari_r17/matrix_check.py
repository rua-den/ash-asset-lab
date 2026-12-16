"""Read-only field parity against R16. A matching matrix is not a zero-contact claim."""
from hashlib import sha256
from pathlib import Path
import json

OLD='cbf58c0e72ea8d59dadc564836b61d65bd3b87cef4dd74fceba3561549f2ab5d'
NEW='9c0f8490a38afe7b57a5a5ebd1939faf0adb6fe5b7f106c9650b7c7504d7eb6f'


def compare(root):
    report={'baseline':OLD,'candidate':NEW,'fields_except_sha256_equal':{}}
    for name,code,samples in (
        ('yoke','total_samples',658),('trim','total_samples',658),
        ('leather','total_samples',658),('reimport','total_samples',658),
        ('extra','sample_count',658),('sprint','sprint_samples',97),
        ('dense','total_samples',3616)):
        before,after=(json.loads((root/rev/(name+'.json')).read_text())
                      for rev in ('kagari_r16','kagari_r17'))
        assert before.pop('sha256')==OLD and after.pop('sha256')==NEW
        assert before==after and after[code]==samples,name
        digest=sha256(json.dumps(after,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        report['fields_except_sha256_equal'][name]={'samples':samples,'digest':digest}
    return report


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Checks must be enabled')
    print(json.dumps(compare(Path(__file__).resolve().parents[2]/'reports'),indent=2))
