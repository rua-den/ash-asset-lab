# Kagari shoulder + leg refit D: Asset Lab only

**Verdict:** Exact technical checks passed; this is a review candidate, not an art PASS or production integration. The shoulders still flare during high-guard poses, and the character does **not** yet match the owner sheet at the collar, face, or fine cloth tailoring. No visual match percentage is asserted.

## Frozen baselines and artifacts

- K means **Goal Combat V2 K**, not historical frozen Kagari V2 and not the V3 material pass. Exact K source [3a1ab07](https://github.com/rua-den/ash-asset-lab/commit/3a1ab074089169b3d3b4c74462bbe0c8549df93f). K BLEND SHA-256 `c4ba5ebd862b82116065465a807139b94b37d32cdbe4ae6fd04d761e6f9922b9`; K GLB `c5ca2434ddaeaeab86d33df361e5495bcfc9e47e4bc30dbfb77cc9b172207884`; K motion manifest `89775c20f861358866b77f143cbe48ae94f497e784c3a3b53e8d3bcb329bca33`.
- Owner Goal reference pin [ffd2357](https://github.com/rua-den/ash-asset-lab/tree/ffd2357a81db3c8fe90bd49c62dc85434593a640/docs/art/characters/kagari/reference-v1.2): `01_Standing/02_Front_Three_Quarter.png`, `03_Details/01_Face_Hood_Clasp.png` plus the supplied profiles. Original ZIP SHA-256 `24bae36738e7e101a526b60fb9696b349fbe7e53adb945302cd9eaf2f3546cab`. These inform comparison, not new face canon or editable motion keys.
- D `KAGARI_SHOULDER_LEG.blend` `ffac7cbd33e5e8715934a3a2b7fd7f1f45ffa7414ce8705280d359becfb88968`; `KAGARI_SHOULDER_LEG.glb` `adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d`; D `motion.json` `70e4527568ad01ec83bc32de65899f928bc7a88dac89e738a9d34fa7414d165b`. Binary assets and previews are not Git blobs. Exact GLB has 77,443,520 bytes, 65 bones, 53 clips, embedded images.
- Branch `work/kagari-shoulder-leg-rebuild`; no merge, gameplay, main, Windows playtest or performance claim.

## What materially changed

- Replaced the short mantle with three actual sewing domains (front left/right, rear saddle), 1,500 control vertices and 1,498 quads; closed thin lining and bound hem; two existing timed shoulder correction channels retained. Wider shoulder drape, narrow relief seams instead of broad metallic radial stripes. Ends distribute movement through the upper arms/clavicles, rather than using a lift-only cloth fix. Torso/hood/face/lap/long cloak geometry and all existing materials were not reauthored.
- Refit all eight KGR clips' lower bodies: pose keys for lift/chamber/extend/recoil/replant on each kick; independent stance, foot twist and heel/sole handling; bounded controlled heel movement on rear punch. Freeze all original 45 clip streams. In each new clip, change **only** 10 local lower-bone rotations and pelvis translation. Upper-body rotation, pose timing and prop-relative grip are preserved; pelvis lift moves the upper body in world space. This is not a motion-capture study, physics balance validation, controller/damage test or a measured gameplay stance blend.
- The median planted-knee flex changed front kick 64.8°→43.4° (max 73.3°→53.0°), side kick 67.2°→48.9° (max 74.5°→57.7°). Across planned plant keys of the eight clips, sampled ankle XY range was 0 mm and largest calibrated point-of-sole error ≤0.001 mm rounded. This uses the authored floor at -0.017 m with the same ground in both views, not a continuous collision guarantee. The original segmented boot surface/weights are unchanged; some hard boot shapes still show even with better limb alignment.

## Exact tests and residuals

| Gate | Observed in D |
|---|---|
| Rig and textures | Exact K GLB BIN prefix + all 65 skeleton/rest and inverse binds retained; all 45 legacy clip descriptors and every protected KGR channel identical; non-mantle mesh payloads/material/texture arrays unchanged. Embedded GLB validator passed; fresh Blender 5.0.1 GLB reimport saw 65 joints, 53 clips, 41 embedded Blender images, all 8 one-shot durations within check tolerance. |
| Dense new clips and legacy | Blender 5.0.1 dense swept 568 half-frame poses across 8, zero scored long-cape/body or self crossings. Separate broader evaluation 1,754 poses over the 45 legacy clips + 235 over all 8: no long cape/boot, outfit, face, glove, wrap, pouch or self crossings. Long-to-short cape contacts at sewn zones are tracked separately: legacy 1,754→551, KGR 235→28 vs K. Persistent collar stitch overlap is present in K and D. The pre-existing proxy outlier on PickUp_Table at Blender frame 16.0 recurs, not a new mesh intersection in the measured contacts. |
| **Short mantle / sleeve (not clear)** | 70/288 sampled frames (same new topology A had 288/288); no witnesses in front kick and lead punch. D per clip (same sequence as proof): 12/31, 12/32, **18/35**, 0/24, 10/29, 0/36, **15/40**, 3/61. The spatial-centroid heuristic is topology-dependent and different from visual pixels. Observed real Godot risk shots show more lifted/rigid rim through high cross-guard and side-kick poses, notably near .67–.77 s side-kick recoil and around .73–.77 s rising slash. Occlusion under a sleeve was not assumed to be clearance. Keep this gate open. |
| Godot raster proof | Actual X11, Godot 4.7.2 GL Compatibility with llvmpipe. Every key of all 8 pose manifests checked at 30 Hz; max tracked pose error 0.00257 mm, max expected grip/nock error 0.00131 mm, max tested sword axis disagreement 0.000058°. Visual held sword and bow/range prop are scratch scene only. Sampled upper risk angles plus matched leg proof. Three MP4 files fully decoded before handoff. |

## Reproduction

From the repo root, supply the exact frozen K BLEND, GLB and manifest; use a fresh output folder. `$out` may be absolute. Tools: Blender 5.0.1; Python/Pillow for contact sheets; Godot 4.7.2 on an actual graphical backend; ffmpeg. Preserve generated scratch outputs outside Git.

```bash
path=scripts/kagari_fit_v4
blender -b --python-exit-code 12 -P "$path/build.py" -- "$K_BLEND" "$K_MOTION" "$out" --native
python "$path/graft.py" "$K_GLB" "$out/native.glb" "$out/KAGARI_SHOULDER_LEG.glb"
d="$out/KAGARI_SHOULDER_LEG.glb"
sha="$(sha256sum "$d" | cut -d' ' -f1)"
python -I scripts/validate_glb.py --embedded-textures "$d" --json "$out/validate-glb.json"
blender -b --python-exit-code 12 -P scripts/kagari_goal_combat/reimport.py -- "$d" "$sha" "$out/reimport.json"
new="$out/KAGARI_SHOULDER_LEG.blend"
blender -b "$new" --python-exit-code 12 -P scripts/kagari_goal_combat/check_editor.py -- "$out/editor-check.json"
blender -b "$new" --python-exit-code 12 -P scripts/kagari_goal_combat/check_mantle.py -- "$out/mantle-check.json"
blender -b "$new" --python-exit-code 12 -P scripts/kagari_cloak_v12/full_audit.py -- "$out/legacy-check.json"
blender -b "$new" --python-exit-code 12 -P scripts/kagari_goal_combat/studio_views.py -- "$out/views"
bash "$path/run_compare.sh" "$K_GLB" "$d" "$sha" "$out/render_smooth" smooth
bash "$path/run_compare.sh" "$K_GLB" "$d" "$sha" "$out/render_proof" proof
bash "$path/run_compare.sh" "$K_GLB" "$d" "$sha" "$out/render_risk" risk
bash "$path/encode.sh" "$out/render_smooth" "$out/footwork.mp4" 15
bash "$path/encode.sh" "$out/render_proof" "$out/three_angles.mp4" 15/2
python "$path/footwork_board.py" "$out/render_proof" "$out/footwork.jpg"
python "$path/goal_board.py" "$K_VIEWS" "$out/views" "$OWNER_V12_ROOT" "$out/goal.jpg"
godot --rendering-method gl_compatibility --path godot_scratch \
  --script "$PWD/scripts/kagari_goal_combat/motion_view.gd" -- "$d" "$sha" "$out/motion.json" "$out/actions" lite
bash "$path/encode.sh" "$out/actions" "$out/eight_actions.mp4" 15
```

Render labels are animation phase evidence, not where damage occurs. The 7.0-second primary footwork proof is real half-speed: source sampled at 30 Hz, different frames shown at 15 Hz; output H.264 30fps holds each image twice with no generated in-betweens. The 20-second multi-angle diagnostic holds more frames (7.5 unique samples per second) at the same half-speed clock. The 13.2-second all-actions proof uses distinct 15 Hz samples plus explicit start/end holds. Renderer performance was not measured.
