"""Validate and package only selected exact V1.2 review deliverables."""
import argparse,hashlib,json,subprocess
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image

def parse():
    p=argparse.ArgumentParser()
    p.add_argument('candidate',type=Path)
    p.add_argument('baseline_stills',type=Path)
    p.add_argument('archive',type=Path)
    return p.parse_args()

def png_ok(f):
    with Image.open(f)as p:
        assert p.format=='PNG' and p.width>=1920 and p.height>=1080,(f.name,p.size)
        p.verify()
def vids(f,n,fps):
    raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=width,height,r_frame_rate,nb_frames,codec_name','-of','json',str(f)])
    r=json.loads(raw)['streams'][0]
    assert [r['width'],r['height'],r['r_frame_rate'],int(r['nb_frames']),r['codec_name']]==[1920,1080,fps,n,'h264'],(f.name,r)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-xerror','-i',str(f),'-f','null','-'],check=True)
    return r
def main():
    a=parse();p=a.candidate
    touches={};counts={}
    for name,d,t in [
        ('Baseline standing',a.baseline_stills,8),('V1.2 standing',p/'standing',8),
        ('V1.2 running',p/'running',8),('V1.2 macro and technical',p/'details',17)]:
        g=sorted(d.glob('*.png'));assert len(g)==t,(name,len(g))
        for f in g:png_ok(f);touches[name+'/'+f.name]=f
    video={'11_standing_360.mp4':60,'12_running_360.mp4':60,
        '13_run_loop_realtime.mp4':230,'14_run_loop_slowmotion.mp4':920,'15_idle_run_stop_transition.mp4':91}
    for f,z in video.items():
        v=p/'video'/f;counts[f]=vids(v,z,'24/1');touches['Blender video/'+f]=v
    gf=p/'godot-visual'/'KAGARI_CLOAK_V1_2_GODOT.mp4'
    counts[gf.name]=vids(gf,121,'30/1')
    touches['Godot video/'+gf.name]=gf
    for f in ('KAGARI_CLOAK_V1_2_COMPARISON.png','KAGARI_CLOAK_V1_2_PREVIEW.jpg',
              'ASTRA_HANDOFF.md','VISUAL_GAP_REPORT.md','CLOAK_VALIDATION_REPORT.md'):
        touches[f]=p/f
    def clean(x):
        if isinstance(x,list):return [clean(j)for j in x]
        if isinstance(x,dict):return {k:clean(v)for k,v in x.items()}
        if isinstance(x,str) and (x.startswith('..') or '/workspace/' in x):return Path(x).name
        return x
    raw={'full-match-all-clips.json':p/'dense.json','legacy-refined-frames.json':p/'half-confirm.json',
         'GLB-material-and-morph-lock.json':p/'v12-glb-lock.json','GLB-validator.json':p/'glb.json',
         'Blender-clean-import.json':p/'reimport.json','Godot-sequential-loops.json':p/'godot.json',
         'Godot-exact-visual-render.json':p/'godot-visual'/'frames'/'godot-visual.json',
         'Blender-transition-geometry.json':p/'transition-audit'/'receipt.json',
         'Texture-envelope.json':p/'budget.json','Godot-headless-RSS-baseline.json':p/'rss-baseline.json',
         'Godot-headless-RSS-candidate.json':p/'rss-candidate.json'}
    manifest={}
    with ZipFile(a.archive,'x',compression=ZIP_DEFLATED,compresslevel=6) as pack:
        for name,f in touches.items():
            manifest[name]=hashlib.sha256(f.read_bytes()).hexdigest()
            pack.write(f,arcname=name)
        for n,path in raw.items():
            content=json.dumps(clean(json.loads(path.read_text())),indent=2)+'\n'
            manifest['QA receipts/'+n]=hashlib.sha256(content.encode()).hexdigest()
            pack.writestr('QA receipts/'+n,content)
        pack.writestr('Media validation.json',json.dumps(counts,indent=2)+'\n')
        pack.writestr('SHA256SUMS.txt',''.join(f'{digest}  {name}\n' for name,digest in sorted(manifest.items())))
    with ZipFile(a.archive) as z:
        assert z.testzip() is None
        print('V12_PROOF_ARCHIVE_OK',len(z.infolist()),a.archive.stat().st_size,flush=True)
if __name__=='__main__':main()
