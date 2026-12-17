"""Reconstruct a private local art folder from the verified owner input; no unsafe ZIP extract-all."""
from pathlib import Path
import argparse,shutil,hashlib,json,zipfile
from PIL import Image
import subprocess,sys
p=argparse.ArgumentParser();p.add_argument('work',type=Path);p.add_argument('repo',type=Path);p.add_argument('--inferred-zip',type=Path);args=p.parse_args()
w=args.work.resolve();g=w/'goal';dst=w/'work'/'inferred';base=args.repo.resolve()/'docs/art/characters/kane/Kane-R3-Blender/Kane-R3/PNG';g.mkdir(parents=True,exist_ok=True);dst.mkdir(parents=True,exist_ok=True);(w/'delivery').mkdir(exist_ok=True)
for x in ['Head-Front','Head-Side','Portrait','Body-Front','Body-Side','Body-Back']:
 f=base/('Kane-R3-'+x+'.png');shutil.copy2(f,g/f.name)
assert hashlib.sha256((g/'Kane-R3-Body-Back.png').read_bytes()).hexdigest()=='822ced4b7ab365f3601743490e6d46e620a4165471530f269d08f612cc35aa0a'
subprocess.run([sys.executable,str(Path(__file__).with_name('pigment_crop.py')),str(w)],check=True)
subprocess.run([sys.executable,str(Path(__file__).with_name('temple_maps.py')),str(w)],check=True)
# Optional generated studies: the original six files above always take priority.
manifest=json.loads(Path(__file__).with_name('inferred-manifest.json').read_text());used=[]
if args.inferred_zip:
 with zipfile.ZipFile(args.inferred_zip) as z:
  for rec in manifest:
   name=rec['filename'];matches=[k for k in z.infolist() if Path(k.filename).name==name and k.file_size<5_000_000]
   if len(matches)!=1:raise ValueError('Archive does not uniquely contain '+name)
   raw=z.read(matches[0]);assert hashlib.sha256(raw).hexdigest()==rec['sha256']
   path=dst/name;path.write_bytes(raw);im=Image.open(path);im.verify();assert im.size==(1254,1254);used.append(rec)
(w/'work/approved-inferred.json').write_text(json.dumps(used,indent=2));print('Verified owner references: 6. Optional inferred packed if used:',len(used))
