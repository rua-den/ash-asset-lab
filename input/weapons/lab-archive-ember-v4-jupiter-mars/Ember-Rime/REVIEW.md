# ASH Asset Lab | Ember & Rime V4
An editable Blender surface and shape pass on the twin fantasy props. No Ash Requiem game integration, gameplay change, or main-branch upload. The approved painting, not a stylized stand-in, is the comparison target.

**Art-direction match estimate: 86%**, not an algorithmic likeness measurement. Common brief: form 91/100 (weight 45%); materials/detail 80/100 (35%); on-character readability 85/100 (20%). Total 85.95/100; owner is the final judge. This is an estimate against a single painting. There is no painted three-quarter/back reference, so no claim that all angles match.

## What changed
- Reformed the projected faces of 62 pre-existing blade meshes (both props; both sides), not only shaders. Their dorsal silver scales have a sharper leading point, a lighter uphill face and darker downhill facet. Front and reverse caps now meet at the spine and the leading tip tapers when seen edge-on.
- Broad plates replace the rounded dark pockets and repeat-cloud bands of R3. Each of the seven overlaps has its own packed mineral pattern. The wine and teal colors sit inside the tapered recesses, not in an emission effect. The lower curved bevel is thinner and matte.
- The blade-scale paint is authored for 3D meshes. No Goal pixels are projected as a facade. Hilt, grip and pose were not remodelled.
- Differences that remain: the Goal has more crisp broken silver chips/high-contrast etched borders along its graphite scales; the painted gem and guard retain a more intricate character than the inherited R3 hilt. The rear, moving poses and final game lighting lack direct painted references.

## Evidence
- V4-Goal-R3-V4-Comparison.jpg: registered blade close-up; same orthographic camera and lights in R3 / V4.
- V4-Ember-Rime-Full-Kane.jpg: the full Goal, both renditions of both blades, and the original Blender Kane scene at its saved pose (frame 10). These are Cycles framebuffer renders, not Godot captures.
- Each input pinned; real Blender 4.3.2 ran over an stdio MCP tool with a fixed, hash-checked artistic pass.
- Godot 4.8 headless verified the exported GLB imports, produces 130 mesh instances, 40,580 triangles, both named roots, and zero emissive surfaces. This is an import test, not a gameplay render.
- Unchanged grip/hilt/posed-armature check matched R3. Full posed-mesh BVH intersections against Kane armor matched R3; existing contacts only on glove/grip. All comparisons are static, not animation tests.
- Calibrated close-up, identical camera and lights: spatially aligned mean absolute displayed luminance error on the common interior ROI: R3 27.50 versus V4 24.15 (0–255). Goal median 51.22; R3 median 58.16; V4 median 59.51. These measurements do not establish a similarity percentage. See QA-projected-color.json.
- NOT_RUN: live gameplay, animation sweep/clipping, physical GPU and performance, back/three-quarter match to an unavailable painted reference. The historical 98.x contour scores were never whole-object likeness and are not restated as V4 artwork scores.
