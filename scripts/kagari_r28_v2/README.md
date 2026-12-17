# Kagari R28-V2 • visible lower lashes, lid shape unchanged
**Draft checkpoint only.** Pull `work/kagari-viewport-face-review`, then
open `godot_scratch/project.godot` in **Godot 4.7.2** and press **F5**.
No CMD, ZIP, separate model picker or asset build. B/main and the
original 1920×1080 Motion Studio and controls are untouched.

- [Exact before/after and original Goal face, with eye inset](../../reports/kagari_r28_v2/front-and-eyes.jpg)
- [Exact frontal / ±39° views](../../reports/kagari_r28_v2/front-and-threequarter.jpg)
- Compare prior [L7 ba1edda](https://github.com/rua-den/ash-asset-lab/tree/ba1edda4005979a2402bb8c1a744190fb02be0ca).
  Fit is judged against the original left/front in the
  [Goal V1.2 face sheet](../../docs/art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png);
  angled images check naturalness. This is a progress checkpoint for
  missing lash visibility, **not** an approval of the rounded/open eye
  shape. The actual opening and upper eyelid still need work.

Astra 6.3 Extra High reseated fourteen already-present lower lash
ribbons in **live Blender GUI via Blender MCP**. Their tapered shafts
now project just visibly under the waterline, instead of sitting mostly
behind the first visible skin surface. They read as separate fine
marks, not a drawn dark bar. The change remains modest at normal
portrait scale; the iris, lid skin/form, upper lashes, brow, existing
colors, body, rig and actions are unchanged. This does not move the
prior rough total likeness score band or reach the owner's goal.

## Exact testing and scope

- Packed GLB SHA256:
  `94183efc961321671e5a12e077cdd80779fe4184a0674f2b41efd892645215dc`.
- [Live author scope](../../reports/kagari_r28_v2/live-author-scope.json) ·
  [Packed corner transport proof](../../reports/kagari_r28_v2/scoped-transport.json).
  84 source rows in existing lower lash ribbons. Preserve the native
  export's authored per-corner normals instead of flattening them;
  triangulation stays at 1,064 Eyebrows triangles, 1,008 original
  triangles retain exact attributes/indices and all previous runtime
  binary bytes are unchanged. Only one existing lace primitive uses
  the new append-only views. All 65 joints and 53 motions retained.
- [Live native 659 pose checks](../../reports/kagari_r28_v2/native-motion-659.json):
  no added lash contacts against globe, skin, self, hood/hair, and no
  new sampled globe visibility blocks at 0° / ±39°. Worst real
  skin-nearest root seat distance 0.12319 mm.
- [Independent packed 659 proof](../../reports/kagari_r28_v2/packed-motion-659.json) and
  [extra seven exact posed visibility checks](../../reports/kagari_r28_v2/packed-seat-occlusion.json).
  No new sampled physical or optical eye interruptions; no new
  lash/globe, skin/globe or lash/skin pair identities versus exact L7.
  The extra seven visibility rows preserve the prior exact counts.
- [Cold Godot 4.7.2 Linux/X11](../../reports/kagari_r28_v2/godot-4.7.2.txt):
  F5-equivalent verified this exact GLB, with 53 default clips and
  eight Motion Studio checks. This is not a Windows or FPS benchmark.
