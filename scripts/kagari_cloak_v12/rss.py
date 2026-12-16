"""Measure separate headless engine-process host RSS, not physical GPU VRAM."""
import argparse,hashlib,json,resource,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('glb',type=Path)
p.add_argument('output',type=Path)
v=p.parse_args()
source=v.glb.resolve();out=v.output.resolve()
h=hashlib.sha256(source.read_bytes()).hexdigest()
now=time.perf_counter()
subprocess.run(['godot','--headless','--path','godot_scratch','--script',
      str(Path('scripts/kagari_cloak_v11/roundtrip.gd').resolve()),'--',str(h),str(source),
      str(out.with_suffix('.loop.json'))],check=True)
u=resource.getrusage(resource.RUSAGE_CHILDREN)
out.write_text(json.dumps({'sha256':h,'kernel_peak_RSS_KiB':u.ru_maxrss,
    'wall_elapsed_s':time.perf_counter()-now,'child_user_cpu_s':u.ru_utime,
    'child_kernel_cpu_s':u.ru_stime,'mode':'headless runtime four-loop probe / Linux'},indent=2)+'\n')
