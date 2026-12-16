# Kagari cloak V1.2 — candidate validation

**Art review candidate. No integration or release approval.** The goal sheet is
illustrative and the protected portions of the model are unchanged. See
[visual gap analysis](VISUAL_GAP_REPORT.md) for verified reference and baseline.

| Exact delivery | SHA-256 |
| --- | --- |
| V1.2 BLEND | 6011de3e735705ac4ebd76c292a07646e1d3d959c7078c36a676404b4a26f8b6 |
| V1.2 GLB | cefaa0ff0883c65b298cccd94b23f38f06aa5cef75516f5c2b3bfc5391001750 |
| Frozen front-pass BLEND | d6720a53f0f3dde1e8063d139447fcb51a7b5f02f56547a414f226e95849ba21 |
| Frozen front-pass GLB | 678f5e4bd65c28c9bcd81bd91567a04a3d518d263421406946737888d66cb684 |

## Physical cloth and scope

- Non-cloak meshes, skin, shared materials, textures and baked body tracks
  are identical under independent Blender and GLB locks. Bone hierarchy and
  body timing remain unchanged (**65 joints / 45 clips**). Exact GLB retains
  the original binary prefix, all base animation tracks and inverse binds.
- **38,971 → 39,391** total triangles; cloth **2,520 →
  2,940** triangles, 1,333 → 1,548 vertices. One flexible
  continuous cloth sheet and a connected five-ring return (~3.5 mm thick),
  not a near-coincident second shell. No duplicate or degenerate faces/vertices,
  no rest zero/nonfinite corner normals, at most two influences on original
  torso/pelvis bones. Actual additional dedicated shape channels: upper-tab
  guard, opposite reaching guard, and fast-sprint-only volume; zero new bones.
- Baked 2K woven base with 1K normal/roughness maps, one scoped two-sided
  nonemissive textile. Original front-pass materials and cloak emblem shape
  untouched; original main cloth UVs retained. The continuous edge and
  analogue stitching follow the original hem.
- Nominal drop **1.121 m** from attachment to
  lowest core hem (**29.4%**
  down the shaft), width **0.740 m**; highest rear /
  side retains cuff and ankle visibility at rest. Hem geometry does not
  shorten the cloth. Peak width relative to standing **1.403× Jog / 1.442×
  Sprint**. Target modeled by meridian bends, not by scaling the entire cape.
- Exact immutable owner input archive SHA-256
  24bae36738e7e101a526b60fb9696b349fbe7e53adb945302cd9eaf2f3546cab; all eleven
  images inspected. No AI imagery as after/before evidence.

## 45-clip geometric audit

**1,754 matched poses per asset** including half-frame
Jog/Sprint, exact fractional clip ends, root-motion variants, and rest.
Measured actual body intersections **39 → 0** and **0**
candidate poses with nonadjacent self-pairs. Library-wide gate:
**PASS at measured poses**. Intentional folded attachment contacts under the unchanged
collar/mantle are not counted as a boot, wrap, arm, torso or pouch collision.
No claim between unscored poses or in arbitrary mixtures.

| Clip | Evaluated poses | Baseline actual hits | V1.2 actual hits | V1.2 self-contact poses |
| --- | ---: | ---: | ---: | ---: |
| Death01 | 59 | 33 | 0 | 0 |
| Idle_Loop | 61 | 0 | 0 | 0 |
| Jog_Fwd_Loop | 46 | 0 | 0 | 0 |
| PickUp_Table | 21 | 1 | 0 | 0 |
| Pistol_Reload | 41 | 5 | 0 | 0 |
| Sprint_Loop | 33 | 0 | 0 | 0 |
| Sword_Attack | 38 | 0 | 0 | 0 |
| Sword_Attack_RM | 38 | 0 | 0 | 0 |
| Walk_Loop | 33 | 0 | 0 | 0 |

Extra legacy half-frame checks: **Death01 0/117, Pistol_Reload 0/81, PickUp_Table 0/41** intersected poses.
Exact Blender preview idle → run → stop: **0/91 intersected frames**. Standalone Turn
Left/Right and Dash clips are absent, therefore **NOT RUN**.

| Clip/heel | Highest frame | Peak side orthographic gap | Min 3D sample in entire clip |
| --- | ---: | ---: | ---: |
| Jog_Fwd_Loop L | 13 | 6.44 cm | 2.33 cm |
| Jog_Fwd_Loop R | 2 | 2.77 cm | 8.90 cm |
| Sprint_Loop L | 10 | 19.99 cm | 17.85 cm |
| Sprint_Loop R | 2.5 | 18.30 cm | 14.81 cm |

The approximate one-third-foot gap target is not reached consistently, and
actual evaluated skin/morph stacking still lengthens the centerline in certain
poses (~16% Jog and ~15% Sprint worst). No zero-stretch or perfect eight-angle
visual-match claim is made. Actively retained original face, protected collar,
hood, wraps, hardware and body pose, despite concept differences.

## Platform, evidence, and envelope

- **PASS** clean Blender 5.0.1 reimport, embedded GLB, 45 cloak tracks, 9 cloak
  morphs, correct skin and double-sided packed fabric. Individual joint TRS
  streams byte-preserved; original six cloak weights agree numerically within
  0.00e+00.
- **PASS** exactly imported Godot 4.7.2 runtime runs four 10-continuous-cycle
  checks (Jog/Sprint each 1× and 0.25×), matching timing and checking seams and
  an ordinary Godot blend. **PASS** genuine
  graphical Godot rendering: 121 matching Full-HD framebuffer captures
  on Linux Mesa llvmpipe, not a mocked scene or physical-GPU performance benchmark.
- Blender actual captures currently: **8/8 standing, 8/8 held
  Sprint, 17/17 macro/technical, 5/5 videos**. Technical sheet UV is
  plotted from mesh UV data. Before/after panels use matched projection, pose,
  framing and light; the owner's source reference pictures are not exactly
  pose- or lighting-identical.
- Candidate active RGBA8 texture set with mip allowance **150.3
  → 155.7 MiB**
  (upper estimate; not actual VRAM). Host headless kernel peak RSS:
  **260.0 MiB → 288.0 MiB**. 30k triangle target is exceeded by
  the immutable ~39k source; no out-of-scope reductions. 4 GB target-device
  performance, full game integration, and Windows input are **NOT RUN**.

**Overall V1.2:** review candidate, not ready to claim exact Goal V1 likeness.
Cloth geometry and runtime proof are separate from owner look approval.
