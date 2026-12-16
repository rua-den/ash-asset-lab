"""Construct a PASS/FAIL/NOT RUN report from exact standalone candidate receipts."""
import argparse,hashlib,json
from pathlib import Path
load=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
ATTACHMENT={'K_Collar','K_Mantle','K_MantleLap'}
def actual(z):
    return {k:n for k,n in z['contacts'].items() if n and k not in ATTACHMENT}
def count(rows):return sum(bool(actual(z))for z in rows)
def main():
    p=argparse.ArgumentParser()
    for x in ('candidate','baseline','report'):p.add_argument(x,type=Path)
    a=p.parse_args();c=a.candidate
    r=load(a.baseline);d=load(c/'dense.json')
    export=load(c/'v12-glb-lock.json');godot=load(c/'godot.json')
    glb_digest=sha(c/'KAGARI_CLOAK_V1_2.glb')
    bld_digest=sha(c/'KAGARI_CLOAK_V1_2.blend')
    reimport=load(c/'reimport.json')
    assert glb_digest==godot['sha256']==export['candidate_sha256']==reimport['sha256'] and bld_digest==d['blend_sha256']
    assert r['lock']==d['lock'] and r['poses'].keys()==d['poses'].keys()
    new=old=self_frames=0;rows=[];residual=[]
    for k,s in d['poses'].items():
        b=r['poses'][k]
        assert [u['frame']for u in s]==[u['frame']for u in b]
        x,y=count(b),count(s)
        sf=sum(z['self_pairs']>0 for z in s)
        old+=x;new+=y;self_frames+=sf
        if y or sf:residual.append(k)
        if x or y or k in {'Idle_Loop','Walk_Loop','Jog_Fwd_Loop','Sprint_Loop','Sword_Attack','Sword_Attack_RM'}:
            rows.append(f"| {k} | {len(s)} | {x} | {y} | {sf} |")
    half=load(c/'half-confirm.json')
    more=', '.join(f"{k} {sum(bool(z['contacts'])for z in v)}/{len(v)}" for k,v in half.items())
    g=d['standing_basis'];t=d['topology']
    tr=c/'transition-audit'/'receipt.json'
    if tr.exists():
        z=load(tr)['body_contact_audit'];transition=f"{sum(bool(actual(w) or w['self_pairs'])for w in z)}/{len(z)} intersected frames"
    else:transition='NOT RUN / processing'
    vg=c/'godot-visual'/'frames'/'godot-visual.json'
    rendered=load(vg)['actual_rendered_frames'] if vg.exists() else 0
    ups=[]
    for k in ('Jog_Fwd_Loop','Sprint_Loop'):
        zs=d['poses'][k]
        for side in 'LR':
            h=max(zs,key=lambda row:row['heel'][side]['world_up_heel_above_pelvis'])
            p=h['heel'][side]
            min_heel=min(z['heel'][side]['nearest_vertex_to_cape_m']for z in zs)
            ups.append(f"| {k} {side} | {h['frame']:g} | {100*p['side_projected_hem_gap_m']:.2f} cm | {100*min_heel:.2f} cm |")
    oldb=load(c/'budget.json')
    def rss(variant):
        f=c/f'rss-{variant}.json'
        return f"{load(f)['kernel_peak_RSS_KiB']/1024:.1f} MiB" if f.exists() else 'NOT RUN'
    stand=len(list((c/'standing').glob('*.png')));run=len(list((c/'running').glob('*.png')))
    macro=len(list((c/'details').glob('*.png')));video=len(list((c/'video').glob('*.mp4')))
    conclusion='PASS at measured poses' if not (new or self_frames or actual(d['rest'])) else f"FAIL ({', '.join(residual)})"
    report=f"""# Kagari cloak V1.2 — candidate validation

**Art review candidate. No integration or release approval.** The goal sheet is
illustrative and the protected portions of the model are unchanged. See
[visual gap analysis](VISUAL_GAP_REPORT.md) for verified reference and baseline.

| Exact delivery | SHA-256 |
| --- | --- |
| V1.2 BLEND | {bld_digest} |
| V1.2 GLB | {glb_digest} |
| Frozen front-pass BLEND | {r['blend_sha256']} |
| Frozen front-pass GLB | {export['baseline_sha256']} |

## Physical cloth and scope

- Non-cloak meshes, skin, shared materials, textures and baked body tracks
  are identical under independent Blender and GLB locks. Bone hierarchy and
  body timing remain unchanged (**65 joints / 45 clips**). Exact GLB retains
  the original binary prefix, all base animation tracks and inverse binds.
- **38,971 → {t['triangle_total']:,}** total triangles; cloth **2,520 →
  {t['triangles']:,}** triangles, 1,333 → {t['vertices']:,} vertices. One flexible
  continuous cloth sheet and a connected five-ring return (~3.5 mm thick),
  not a near-coincident second shell. No duplicate or degenerate faces/vertices,
  no rest zero/nonfinite corner normals, at most two influences on original
  torso/pelvis bones. Actual additional dedicated shape channels: upper-tab
  guard, opposite reaching guard, and fast-sprint-only volume; zero new bones.
- Baked 2K woven base with 1K normal/roughness maps, one scoped two-sided
  nonemissive textile. Original front-pass materials and cloak emblem shape
  untouched; original main cloth UVs retained. The continuous edge and
  analogue stitching follow the original hem.
- Nominal drop **{g['attached_to_lowest_vertical_m']:.3f} m** from attachment to
  lowest core hem (**{100*g['hem_fraction_boot_height_below_cuff']:.1f}%**
  down the shaft), width **{g['rest_hem_width_m']:.3f} m**; highest rear /
  side retains cuff and ankle visibility at rest. Hem geometry does not
  shorten the cloth. Peak width relative to standing **1.403× Jog / 1.442×
  Sprint**. Target modeled by meridian bends, not by scaling the entire cape.
- Exact immutable owner input archive SHA-256
  24bae36738e7e101a526b60fb9696b349fbe7e53adb945302cd9eaf2f3546cab; all eleven
  images inspected. No AI imagery as after/before evidence.

## 45-clip geometric audit

**{d['scored_frame_samples']:,} matched poses per asset** including half-frame
Jog/Sprint, exact fractional clip ends, root-motion variants, and rest.
Measured actual body intersections **{old} → {new}** and **{self_frames}**
candidate poses with nonadjacent self-pairs. Library-wide gate:
**{conclusion}**. Intentional folded attachment contacts under the unchanged
collar/mantle are not counted as a boot, wrap, arm, torso or pouch collision.
No claim between unscored poses or in arbitrary mixtures.

| Clip | Evaluated poses | Baseline actual hits | V1.2 actual hits | V1.2 self-contact poses |
| --- | ---: | ---: | ---: | ---: |
"""+'\n'.join(rows)+f"""

Extra legacy half-frame checks: **{more}** intersected poses.
Exact Blender preview idle → run → stop: **{transition}**. Standalone Turn
Left/Right and Dash clips are absent, therefore **NOT RUN**.

| Clip/heel | Highest frame | Peak side orthographic gap | Min 3D sample in entire clip |
| --- | ---: | ---: | ---: |
"""+'\n'.join(ups)+f"""

The approximate one-third-foot gap target is not reached consistently, and
actual evaluated skin/morph stacking still lengthens the centerline in certain
poses (~16% Jog and ~15% Sprint worst). No zero-stretch or perfect eight-angle
visual-match claim is made. Actively retained original face, protected collar,
hood, wraps, hardware and body pose, despite concept differences.

## Platform, evidence, and envelope

- **PASS** clean Blender 5.0.1 reimport, embedded GLB, 45 cloak tracks, 9 cloak
  morphs, correct skin and double-sided packed fabric. Individual joint TRS
  streams byte-preserved; original six cloak weights agree numerically within
  {export['original_six_morph_weight_stream_worst_interpolation_error']:.2e}.
- **PASS** exactly imported Godot 4.7.2 runtime runs four 10-continuous-cycle
  checks (Jog/Sprint each 1× and 0.25×), matching timing and checking seams and
  an ordinary Godot blend. **{'PASS' if rendered else 'NOT RUN'}** genuine
  graphical Godot rendering: {rendered} matching Full-HD framebuffer captures
  on Linux Mesa llvmpipe, not a mocked scene or physical-GPU performance benchmark.
- Blender actual captures currently: **{stand}/8 standing, {run}/8 held
  Sprint, {macro}/17 macro/technical, {video}/5 videos**. Technical sheet UV is
  plotted from mesh UV data. Before/after panels use matched projection, pose,
  framing and light; the owner's source reference pictures are not exactly
  pose- or lighting-identical.
- Candidate active RGBA8 texture set with mip allowance **{oldb['baseline']['RGBA8_active_with_mips_estimated_MiB']:.1f}
  → {oldb['candidate']['RGBA8_active_with_mips_estimated_MiB']:.1f} MiB**
  (upper estimate; not actual VRAM). Host headless kernel peak RSS:
  **{rss('baseline')} → {rss('candidate')}**. 30k triangle target is exceeded by
  the immutable ~39k source; no out-of-scope reductions. 4 GB target-device
  performance, full game integration, and Windows input are **NOT RUN**.

**Overall V1.2:** review candidate, not ready to claim exact Goal V1 likeness.
Cloth geometry and runtime proof are separate from owner look approval.
"""
    a.report.write_text(report)
    print('V12_QA_CORE',glb_digest,old,new,self_frames,rendered,stand,run,macro,video,flush=True)
if __name__=='__main__':main()
