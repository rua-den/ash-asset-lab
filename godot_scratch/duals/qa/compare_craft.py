#!/usr/bin/env python3
"""Compare two **actual** viewer_qa.gd outputs, 120 Hz. Same Lab cameras/rig.
Screen fractions describe projected lengths, not occlusion, image quality or a grade.
"""
import argparse, json, math
from pathlib import Path
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def length(a): return math.sqrt(dot(a,a))
def unit(a): return tuple(i/length(a) for i in a)
def distance(a,b): return length(sub(a,b))
def dataset(path):
    d=json.loads(Path(path).read_text())
    assert d['fps']==120 and d['source_fps']==30 and len(d['samples'])==445
    return d['samples']
def sample(rows,f): return rows[round(f*4)]
def project(row,side,cam):
    axis=unit(sub(row[side]['tip'],row[side]['grip']))
    ray=unit(sub(cam,(0,1.02,.1)))
    return round(math.sqrt(max(0,1-dot(axis,ray)**2)),4)
def mean_tip_step(rows,side,lo,hi):
    path=[sample(rows,q/4)[side]['tip'] for q in range(round(4*lo),round(4*hi)+1)]
    return round(1000*sum(distance(a,b) for a,b in zip(path,path[1:]))/(hi-lo),3)
def stats(rows):
    out={}
    for side,c,prep,snap,window in [('r',50,(43,46),(48,51),(38,58)),('l',66,(60,63),(64,67),(56,73))]:
        active=rows[round(window[0]*4):round(window[1]*4)+1]; pose=sample(rows,c)
        heights=[s['hips'][1] for s in active]
        row={'contact_frame':c,'contact_blade_projection':{
                'front':project(pose,side,(1.15,1.64,6.0)),
                'oblique':project(pose,side,(-4.2,2.05,5.2))},
             'pelvis_y_range_mm':round(1000*(max(heights)-min(heights)),2),
             'setup_mm_per_source_frame':mean_tip_step(rows,side,*prep),
             'accent_mm_per_source_frame':mean_tip_step(rows,side,*snap)}
        out['J3' if side=='r' else 'J4']=row
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('baseline');ap.add_argument('candidate');ap.add_argument('out')
    args=ap.parse_args()
    a,b=map(dataset,(args.baseline,args.candidate));out={'baseline':stats(a),'study':stats(b)}
    keys=['hips','shoulder_r','shoulder_l','foot_r','foot_l']
    peak=0
    for i,(x,y) in enumerate(zip(a,b)):
        if 38<i/4<76: continue
        for k in keys: peak=max(peak,distance(x[k],y[k]))
        for side in ['l','r']:
            for k in ['tip','grip','edge']:peak=max(peak,distance(x[side][k],y[side][k]))
    out['outside_study_max_delta']=peak
    Path(args.out).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
    if peak>2e-6: raise SystemExit('unexpected motion outside the two study beats')
if __name__=='__main__':main()
