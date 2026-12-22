# Independent review | Kane JawPinned × Ember & Rime V5/E · pilot

**Verdict: OK to show the owner as a Lab pilot, not final art or a shipping approval.** Technical and motion checks passed. Game integration, in-game hit data, device FPS, and complete armor/finger/cloth collision validation were not in scope.

The viewer uses the existing Kane R4 JawPinned body/helmet and the original V5/E prop GLB. No need to relabel a punch or one-handed move as a dual strike. QA exercised the actual keyboard entry, sampled the same evaluator used by the viewer and independently checked the physical source mesh. The latest authoring key file SHA-256 is 24bbd296e7ad77fc8d2ec7f92251515d241a7188f6cac51dba1f6d8b6bb0d6bb; motion evaluator SHA-256 is be97a1728cf18358936a86d781d00cec8122008c9baf62a620abdaa9a67acea6.

| Beat / source frame at 30 fps | Active blade | Mean edge lead (cosine) | Angular travel during active window |
|---|---|---:|---:|
| Opening diagonal / 17 | Ember | +0.985 | 107.2° |
| Return / 33 | Rime | +0.876 | 107.5° |
| Downward / 50 | Ember | +0.974 | 118.4° |
| Low sweep / 66 | Rime | +0.871 | 117.8° |
| Crossing / 86 | Ember, Rime | +0.919, +0.615 | 118.4°, 114.9° |

The active measurement window is ±3 source frames around each contact marker (120 samples/sec); 24 meaningful positive edge steps per active blade. The test does not claim edge-weight through unrelated recovery frames. Hips shift 8.4–11.5 cm across these windows; a support-foot marker is stationary each time. Both ready edges face outward (cosines .790 and .581); frame 111 returns to the exact observed frame-0 hand/prop orientation. Prop rotation relative to its hand stayed within ≤0.000027° relative roll; tip markers are within 0.155 mm of actual model vertices. Viewer controls reached all five contacts and passed the 15-check keyboard test.

Physical separation: across all 445 evaluated 120 Hz samples, 435 full-prop capsule bounds were disjoint and 10 near frames were checked against the actual V5/E triangles directly. **Zero inter-prop intersection frames.** An earlier draft failed at four frames around the guard/pommel crossing; the final targeted correction affects only sampled frames 86.25 through 90.75, preserving both neighboring authored poses and contact frame 86.

Visual: in the actual capture, the sequence reads as two blades with noticeable hip weight transfer rather than two punches. The near-front angle shortens Ember at lunge contacts; oblique shows the stroke better. The final cross still briefly hides one blade behind the arm/blade from some angles; Rime's cross edge lead is the least strong. No obvious body clip in reviewed keyframes. This does not prove body, armor, fingers, cape or ground collision across the full runtime. Give the owner both angles; if they want a more readable last beat, add silhouette separation without changing the contact.

## Reproduction and reviewer delivery

- [Viewer and editable source](../../../godot_scratch/duals/README.md) · [independent sampler, mesh clearance and controls](../../../godot_scratch/duals/qa/REPRODUCE.md).
- [Motion metrics](motion-check.json) · [exact V5/E geometry report](two-prop-clearance.json) · [live keyboard checks](viewer-controls.txt).
- Final two-prop check was independently repeated in **Blender 5.0.1** against the exact published V5/E shape and the actual Godot transforms. Animation authoring and playback were native Godot, not Blender MCP.
- Published as an **Asset Lab pilot**, not owner visual approval or production integration. No edits to ASH REQUIEM. The full rendered MP4 is owner-facing chat media rather than a tracked render batch. Only the tight follow-through was refreshed after clearance; unchanged cuts and camera were preserved.

**Latest grip-only follow-up:** [Measured hand-to-hilt correction and new QA](GRIP-FIT.md). This original pilot evidence remains an archive of the previous version.
