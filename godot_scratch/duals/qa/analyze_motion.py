#!/usr/bin/env python3
"""Summarize raw transforms from the actual Lab viewer, not an artist's prebaked summary.

Input: JSON object, {"fps":120,"marker_frames":{"ready":0,"recovered":..., "actions":[
  {"name":"opening", "hand":"r", "begin":14, "contact":17, "end":20}, ... ]},
  "source_fps":30, "samples":[{"time":0.0,"r":{"palm":[x,y,z], "wrist_quat":
  [x,y,z,w], "prop_quat":[x,y,z,w], "grip":[x,y,z],"base":[x,y,z],"tip":[x,y,z],
  "edge":[x,y,z]}, "l":{...}, "foot_r":[x,y,z], "foot_l":[x,y,z], "hips":[x,y,z],
  "shoulder_r":[x,y,z], "shoulder_l":[x,y,z]}, ...]}.
A contact window can list both hands, e.g. "hand":"rl". Edge is a world-space
unit vector pointing out of the designated bevel, not the unsigned blade normal.
To diagnose clearance, use the start of sharpened mesh for base, not the pommel.
Optional {"stage_floor_y":0}. Bone feet are not soles, so show groundedness as
a relative support test; rendered soles determine vertical floor clipping.
"""
from __future__ import annotations
import argparse
import json
import math
import sys
from pathlib import Path

def vadd(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def times(a,s): return tuple(s*x for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def mag(a): return math.sqrt(dot(a,a))
def unit(a):
    return times(a,1.0/mag(a)) if mag(a)>1e-12 else times(a,0)
def angle(a,b):
    return math.degrees(math.acos(max(-1,min(1,dot(unit(a),unit(b))))))
def l2(a,b): return mag(sub(a,b))
def horizontal(a): return (a[0],0,a[2])
def round_obj(v):
    if isinstance(v, dict): return {k:round_obj(i) for k,i in v.items()}
    if isinstance(v, list): return [round_obj(i) for i in v]
    return round(v,6) if isinstance(v,float) else v
def qmul(p,q):
    x,y,z,w=p; a,b,c,d=q
    return (w*a+x*d+y*c-z*b,w*b-x*c+y*d+z*a,w*c+x*b-y*a+z*d,w*d-x*a-y*b-z*c)
def qrel(p,q):
    x,y,z,w=unit(p)
    return unit(qmul((-x,-y,-z,w),unit(q)))
def qangle(p,q):
    return 2*math.degrees(math.acos(max(0,min(1,abs(dot(unit(p),unit(q)))))))
def closest_segments(a,b,p,q):
    # Analytic unconstrained minimum plus each of the four finite boundaries.
    u=sub(b,a); v=sub(q,p); d=sub(a,p)
    uu=dot(u,u); vv=dot(v,v); uv=dot(u,v); ud=dot(u,d); vd=dot(v,d)
    def clamp(t): return max(0.,min(1.,t))
    domain=[(g,clamp((vd+uv*g)/vv) if vv>1e-12 else 0.) for g in (0.,1.)]
    domain += [(clamp((uv*h-ud)/uu) if uu>1e-12 else 0.,h) for h in (0.,1.)]
    den=uu*vv-uv*uv
    if den>1e-12:
        g=(uv*vd-vv*ud)/den; h=(uu*vd-uv*ud)/den
        if 0<=g<=1 and 0<=h<=1: domain.append((g,h))
    return min(l2(vadd(a,times(u,g)),vadd(p,times(v,h))) for g,h in domain)
def finite_num(x): return isinstance(x,(float,int)) and math.isfinite(x)
def checks(data):
    source_fps=data["source_fps"]; fps=data["fps"]; samples=data["samples"]
    phase=data["marker_frames"]; actions=phase["actions"]
    if not (fps>=60 and source_fps>0 and len(samples)>30):
        raise ValueError("need a >=60Hz evaluated viewer timeline")
    ts=[e["time"] for e in samples]
    if any(not finite_num(t) for t in ts):
        raise ValueError("nonfinite time")
    if abs(ts[0])>1e-5 or any(abs(b-a-1/fps)>5e-5 for a,b in zip(ts,ts[1:])):
        raise ValueError("missing/duplicate timestamps or inconsistent start/rate")
    by_frame=lambda f:min(samples,key=lambda s:abs(s["time"]-f/source_fps))
    ready=by_frame(phase["ready"]); end=by_frame(phase["recovered"])
    physical_ready=l2(ready["r"]["grip"], ready["l"]["grip"])
    report={"fps":fps,"sample_count":len(samples),"ready_grip_separation_m":physical_ready,"hands":{},"actions":[]}
    failed=[]; flags=[]
    errors=data.get("tip_marker_error_mm")
    if errors is not None:
        report["tip_to_actual_mesh_vertex_mm"]=errors
        if any(errors[s]>3 for s in ("r","l")):
            failed.append("trail/tip marker missed actual geometry on one or both blades")
    if physical_ready<.18:
        failed.append("ready grip markers insufficiently separated for two hands")
    for side in ("r","l"):
        ref=qrel(ready[side]["wrist_quat"],ready[side]["prop_quat"])
        grip_error=0.; slip_peak=0.; stale=0.; max_step_angle=0.; max_root_step=0.
        p=None
        for s in samples:
            h=s[side]
            if not all(finite_num(x) for val in h.values() if isinstance(val,list) for x in val):
                raise ValueError(f"nonfinite transform at {s['time']}, hand {side}")
            current=qrel(h["wrist_quat"],h["prop_quat"])
            grip_error=max(grip_error,l2(h["grip"],h["palm"]))
            slip_peak=max(slip_peak,qangle(current,ref))
            if p:
                max_step_angle=max(max_step_angle,angle(sub(h["tip"],h["grip"]),sub(p["tip"],p["grip"])))
                max_root_step=max(max_root_step,l2(h["grip"],p["grip"]))
            if not .95<=mag(h["edge"])<=1.05: stale+=1
            p=h
        def outward(s):
            other=("l" if side=="r" else "r")
            axis=unit(sub(s[f"shoulder_{side}"],s[f"shoulder_{other}"]))
            return dot(unit(s[side]["edge"]),axis)
        out=outward(ready); out_end=outward(end)
        recovery_angle=angle(sub(ready[side]["tip"],ready[side]["grip"]),sub(end[side]["tip"],end[side]["grip"]))
        report["hands"][side]={"grip_error_mm":1000*grip_error,"max_relative_slip_deg":slip_peak,
            "ready_outward_cos":out,"recovery_outward_cos":out_end,"recovery_delta_deg":recovery_angle,
            "max_commanded_angle_step_deg":max_step_angle,"max_grip_world_step_m":max_root_step}
        if grip_error>.003 or slip_peak>1:
            failed.append(f"{side} lost palm-socket attachment")
        if min(out,out_end)<.5:
            failed.append(f"{side} physical edge is not outward in the ready/settled pose")
        if stale: failed.append(f"{side} invalid edge vector in {stale} frames")
        if max_step_angle>30 or max_root_step>.14:
            flags.append(f"{side} high 120-Hz adjacent pose step, inspect for snap")
        if recovery_angle>20:
            flags.append(f"{side} ends more than 20° from ready; confirm intentional ready variant")
    near=[]
    for x in samples:
        r=x["r"]; l=x["l"]
        near.append((closest_segments(r["base"],r["tip"],l["base"],l["tip"]),x["time"]))
    distance,t=min(near); report["min_blade_centerline_distance_m"]=distance; report["closest_blade_time_s"]=t
    if distance<.05:
        flags.append(f"blade-core proximity {distance*1000:.1f} mm at {t:.3f}s; inspect actual geometry at front and side")
    staged=[]
    for a in actions:
        lo,hi=a["begin"]/source_fps,a["end"]/source_fps
        if not (0<=lo<a["contact"]/source_fps<hi<=ts[-1]+.0001):
            raise ValueError(f"invalid phase window: {a}")
        chunk=[x for x in samples if lo-1e-5<=x["time"]<=hi+1e-5]
        rec={"name":a["name"],"contact_source_frame":a["contact"],"active_hands":{}}
        for side in a["hand"]:
            staged.append(side)
            values=[]; total_deg=0.
            for p,n in zip(chunk,chunk[1:]):
                sin0=unit(sub(p[side]["tip"],p[side]["grip"]))
                sin1=unit(sub(n[side]["tip"],n[side]["grip"]))
                step=angle(sin0,sin1)
                if step<.15: continue
                motion=sub(sin1,sin0)
                tangent=sub(motion,times(sin1,dot(motion,sin1)))
                weight=mag(tangent)
                values.append((dot(unit(tangent),unit(n[side]["edge"])),weight))
                total_deg+=step
            lead=sum(x*w for x,w in values)/max(1e-9,sum(w for _,w in values))
            start=chunk[0][side]["tip"]; strokes=[l2(x[side]["tip"],start) for x in chunk]
            rec["active_hands"][side]={"edge_lead":lead,"positive_steps":sum(x>0 for x,_ in values),
                "meaningful_steps":len(values),"arc_total_deg":total_deg,"tip_displacement_m":max(strokes)}
            if len(values)<4 or total_deg<20 or max(strokes)<.18:
                failed.append(f"{a['name']}/{side}: no substantial angular cut in declared window")
            if lead<.30: failed.append(f"{a['name']}/{side}: chosen cutting edge does not lead its declared stroke")
        rec["hips_shift_m"]=max(l2(horizontal(s["hips"]),horizontal(chunk[0]["hips"])) for s in chunk)
        rec["minimum_foot_drift_within_window_m"]=min(max(l2(horizontal(s[f"foot_{side}"]),horizontal(chunk[0][f"foot_{side}"])) for s in chunk) for side in ("r","l"))
        if rec["minimum_foot_drift_within_window_m"]>.08:
            flags.append(f"{a['name']}: both foot markers move >80 mm in active window; inspect support/platform")
        report["actions"].append(rec)
    if set(staged)!={"r","l"}:
        failed.append("both shoulders must lead a real stroke in this paired pilot")
    report["flags"]=flags
    report["failures"]=failed
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("timeline",type=Path)
    p.add_argument("--report", type=Path)
    a=p.parse_args()
    report=round_obj(checks(json.loads(a.timeline.read_text(encoding="utf-8"))))
    message=json.dumps(report,indent=2)
    if a.report: a.report.write_text(message+"\n",encoding="utf-8")
    print(message)
    sys.exit(1 if report["failures"] else 0)
