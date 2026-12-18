"""Compare two actual Blender capture logs. Counts are native polygon pairs, not number of visible collisions."""
from pathlib import Path
from statistics import mean
import argparse,json
import numpy as np
W=Path('work')
def read(file):
 return json.loads((W/file).read_text())
def metrics(tag):
 R=read('armor-metrics-'+tag+'.json')
 Y={}
 for key,q in R.items():
  row=q['rows']
  Y[key]={}
  for kind,(lo,hi) in {'upper_shoulder':(86,121),'lower_shoulder':(122,160),'forearm':(175,230)}.items():
   x=[abs(np.asarray(row[str(y)]['mesh_outer'])-row[str(y)]['goal_outer']) for y in range(lo,hi+1)]
   avg=round(float(np.mean(x)),3)
   Y[key][kind]=avg
 return Y
def compare(a,b):
 assert a['schedule']==b['schedule'] and a['cases']==b['cases'] and a['frames'].keys()==b['frames'].keys()
 same_joint_samples=a['world_joint_heads']==b['world_joint_heads']
 increments=[];novel=[];less=0;total_a=total_b=0
 for frame,x in a['frames'].items():
  y=b['frames'][frame];assert x.keys()==y.keys()
  for p,(typ,n) in x.items():
   typB,m=y[p];assert typB==typ
   if typ!='cross_part':continue
   total_a+=n;total_b+=m
   add=(m-n,frame,p,n,m)
   if n<m:increments.append(add)
   if not n and m:novel.append(add)
   if n>m:less+=1
 return {'frames':len(a['frames']),'clips':len(a['cases']),'same_sampled_world_joint_heads':same_joint_samples,'new_cross_part_contacts':novel,'increased_cross_part_contacts_gt1':sorted([i for i in increments if i[0]>1],reverse=True),'increased_cross_part_contacts_1':sorted([i for i in increments if i[0]==1],reverse=True),'decreased_cross_part_samples':less,'cross_part_polygon_overlap_sum':[total_a,total_b]}
def score(m):
 return round(sum(m[y]['upper_shoulder']+m[y]['forearm']*.60 for y in ('Front','Back'))+.6*(m['Side']['upper_shoulder']+m['Side']['forearm']*.8),4)
def pass_samp(b,strict=False):
 return b['same_sampled_world_joint_heads'] and not b['new_cross_part_contacts'] and not b['increased_cross_part_contacts_gt1'] and (not strict or not b['increased_cross_part_contacts_1'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('compare',nargs='+');p.add_argument('--strict',action='store_true');z=p.parse_args()
 benchmark=read('armor-clearance-'+z.base+'.json')
 for lab in z.compare:
  C=compare(benchmark,read('armor-clearance-'+lab+'.json'))
  diff={k:v if not k.startswith(('increased','new_')) else len(v) for k,v in C.items()}
  print(lab,'PASS' if pass_samp(C,z.strict) else 'HOLD', diff)
  (W/('armor-observed-vs-'+lab+'.json')).write_text(json.dumps(C,indent=2))
