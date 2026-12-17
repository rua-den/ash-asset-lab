"""Optional local-only stdio MCP for the reproducer. Supply KANE_INPUT, KANE_WORK_DIR, and BLENDER executable."""
import os,sys,subprocess,shutil
from pathlib import Path
from mcp.server.fastmcp import FastMCP
A=Path(__file__).resolve().parent
B=Path(os.environ['KANE_INPUT']).resolve(strict=True)
D=Path(os.environ['KANE_WORK_DIR']).resolve(strict=True)
BLENDER=shutil.which(os.environ.get('BLENDER','blender'))
if not BLENDER: raise SystemExit('Set BLENDER to an installed Blender 5.0.1 executable.')
M=FastMCP('Kane Lab Rework')
CHECKPOINT={'face':('sculpt_face.py',None),'hair':('sculpt_hair.py','Face'),'body':('sculpt_body.py','Hair'),'register':('register.py','Body'),'align':('polish.py','Registered'),'pose_asset':('pose_asset.py','Aligned'),'rear':('sculpt_nape.py','Aligned'),'temples':('refine_temples.py','Nape'),'handoff':('handoff.py','Temples')}
@M.tool()
def run_kane_stage(stage:str)->dict:
 """Run one fixed, documented stage locally; no shell, arbitrary command, input path or network listener."""
 if stage not in CHECKPOINT:raise ValueError('Unknown stage')
 script,prev=CHECKPOINT[stage];src=B if prev is None else (D/'delivery'/('Kane-R4-'+prev+'.blend')).resolve(strict=True)
 cmd=[BLENDER,'--background','--disable-autoexec','--threads','6',str(src),'--python-exit-code','1','--python',str(A/script),'--',str(D)]
 r=subprocess.run(cmd,cwd=D,capture_output=True,text=True,timeout=1800);return {'stage':stage,'exit':r.returncode,'result':(r.stdout+r.stderr)[-2000:]}
if __name__=='__main__':M.run(transport='stdio')
