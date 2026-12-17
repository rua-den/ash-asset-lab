# Kagari R34 handoff

Open godot_scratch/project.godot and press F5 for the [53-clip sandbox](../scripts/kagari_r34/README.md). Select [R34 Motion v1.0](KAGARI_R34_MOTION.md) to generate output/kagari_d_preview/Kagari-R34-Motion.glb with 55 animations. Use that file for the [game integration plan](KAGARI_R34_INTEGRATION.md).

## Archived Kagari B at 40bfc46d19964f3666b90d270269aed2af20efc3

The following instructions apply only to that historical checkout.

**Kagari B (D face + right thigh strap refinement)** is the only starting model.
Its exact runtime GLB SHA-256 is
`02390cd3f06907a20a97243500e7b6e765580cf1cd71ec14a29e9275bb462730`.
This is an Asset Lab baseline, not production ASH REQUIEM approval.

1. Pull the repo, open `godot_scratch/project.godot` in Godot 4.7.2, then press
   **F5**. Keep the original Full HD viewer and controls. A clean checkout
   materializes only `output/kagari_d_preview/KAGARI_D_REFINEMENT.glb`.
2. Open Blender's UI and use **File → Import → glTF 2.0** on that GLB. Save a
   working .blend outside the tracked tree. This is an import of the exact
   runtime baseline, not the original authoring .blend. If you already have
   the original B authoring .blend, verify its SHA-256 against
   [the B report](../scripts/kagari_strap_face/README.md) before using it.
3. For the next face edit, place the Goal V1.2 front and three-quarter
   references alongside the model. Judge edits in Blender's viewport in
   both views before exporting or running tests. Use
   [Face, Hood and Clasp](art/characters/kagari/reference-v1.2/03_Details/01_Face_Hood_Clasp.png)
   and [Front Three Quarter](art/characters/kagari/reference-v1.2/01_Standing/02_Front_Three_Quarter.png).

B retains 65 bones and 53 clips. Do not build an older version to start work.
Prior baselines are for historical comparison only: [unrefined D](https://github.com/rua-den/ash-asset-lab/tree/b300b1f0),
[historical V2 handoff](https://github.com/rua-den/ash-asset-lab/blob/57ac5fb457438bbf2f3a3e0418707bcae59b6cc8/docs/KAGARI_CODEX_HANDOFF.md).
This cleanup does not remove existing local exports or rewrite Git history.
