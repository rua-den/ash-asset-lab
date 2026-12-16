"""Run exact canonical 45-clip full matched pose sampling."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'kagari_cloak_v11'))
import audit as A

if __name__=='__main__':
    output=Path(sys.argv[sys.argv.index('--')+1])
    output.write_text(json.dumps(A.audit(),allow_nan=False)+'\n')
