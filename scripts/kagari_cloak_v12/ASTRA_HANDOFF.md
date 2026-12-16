# ASTRA handoff: Kagari cloak V1.2

Executor: Astra 6.3 Extra High. Repo: rua-den/ash-asset-lab. Continue isolated
cloak branch by fast-forward only. Front pass b5890ed26f4db6ed1ef7af6140d87c7e1c16af96
and frozen V1.1 fbb60ee72aa50a4201fd947f7e1f6b0feb9fc8f0 remain addressable.
No production ASH modifications; do not merge or set defaults from this report.

The pure P0 upper/forearm clipping correction is checkpoint
a52a5561302ce8fe832a84583429194728c0078f. It addressed the three legacy
clips and is not the final hem candidate. The first rolled-hem geometry
variant was rejected due to new boot contacts; later V1.2 included an
away-from-boot lower meridian correction instead of shortening the garment.
The final kept assets are pinned by content digests in CLOAK_VALIDATION_REPORT.md.
Matching rendered Godot examples use an original body pose, not proprietary
production assets renumbered as official new action clips.

Rebuild from exact external front-pass BLEND and GLB, with Blender 5.0.1 and
Godot 4.7.2. Run from Asset Lab root; do not run scripts from the reference
archive. Use new artifact directories. For shell examples use Bash.

```bash
S=scripts/kagari_cloak_v12
blender -b --factory-startup --python-exit-code 2 -P "$S/fit.py" -- \
 --baseline "$BASE/KAGARI_FRONT_MATCH.blend" --glb "$BASE/KAGARI_FRONT_MATCH.glb" \
 --out "$OUT" --stage final --depth .95 --clear .042 --native-export
python -I "$S/graft.py" "$BASE/KAGARI_FRONT_MATCH.glb" "$OUT/native_blender5.glb" "$OUT/KAGARI_CLOAK_V1_2.glb"
python -I scripts/validate_glb.py "$OUT/KAGARI_CLOAK_V1_2.glb" --embedded-textures --json "$OUT/glb.json"
SHA="$(sha256sum "$OUT/KAGARI_CLOAK_V1_2.glb" | cut -d' ' -f1)"
godot --headless --path godot_scratch --script "$PWD/scripts/kagari_cloak_v11/roundtrip.gd" -- \
 "$SHA" "$OUT/KAGARI_CLOAK_V1_2.glb" "$OUT/godot.json"
blender -b --factory-startup --python-exit-code 2 -P "$S/reimport.py" -- \
 "$OUT/KAGARI_CLOAK_V1_2.glb" "$SHA" "$OUT/reimport.json"
blender -b "$BASE/KAGARI_FRONT_MATCH.blend" --python-exit-code 2 -P "$S/full_audit.py" -- "$OUT/base-dense.json"
blender -b "$OUT/KAGARI_CLOAK_V1_2.blend" --python-exit-code 2 -P "$S/full_audit.py" -- "$OUT/dense.json"
blender -b "$OUT/KAGARI_CLOAK_V1_2.blend" --python-exit-code 2 -P "$S/localize.py" -- "$OUT/half-confirm.json" --half
python "$S/budget.py" "$BASE/KAGARI_FRONT_MATCH.glb" "$OUT/KAGARI_CLOAK_V1_2.glb" "$OUT/budget.json"
python -I "$S/rss.py" "$BASE/KAGARI_FRONT_MATCH.glb" "$OUT/rss-baseline.json"
python -I "$S/rss.py" "$OUT/KAGARI_CLOAK_V1_2.glb" "$OUT/rss-candidate.json"
bash "$S/run_godot_proof.sh" "$BASE/KAGARI_FRONT_MATCH.glb" "$OUT/KAGARI_CLOAK_V1_2.glb" "$SHA" "$OUT/godot-visual"
python -I "$S/report.py" "$OUT" "$OUT/base-dense.json" "$OUT/CLOAK_VALIDATION_REPORT.md"
```

For additional inspection, turntable.py makes the matched eight angles
(standing or --clip Sprint_Loop --frame 7); specify the same --workbench
flag and lighting for both assets in a paired comparison. The original
pre-edit standing capture used Cycles. details.py provides geometric macro
and technical views. motion.py samples the actual loop at quarter-frame
steps and evaluates an ordinary Idle/Sprint crossfade; --audit-only records
its surface intersections. evidence.py builds the locked boards, actual UV
plot and checked 24 fps videos from existing render arrays. Only the source
and review notes are versioned in Git; reference assets and rendered results
are retained in authorized artifact storage. Never treat stills or video
playback rate as a GPU benchmark, body pose edit authorization, or a
replacement for the official Windows gameplay check.
