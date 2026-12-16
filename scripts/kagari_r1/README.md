# KAGARI / R1 • Blender character study

**Open the packed Kagari_R1.blend** in Blender 4.3.2. Space plays Idle_Loop; F12 renders the studio camera. Enable Overlays to show the armature. In the NLA editor, mute Idle_Loop and unmute a single other strip to inspect another clip. Set the timeline to the strip’s frame range. The turntable uses an unkeyed presentation stance applied equally to V2 and R1, not an alteration to any animation.

**Kagari_R1.glb** is the separate animated export for a fresh Godot project. Do not overwrite V1 or V2. The production game was not touched. The existing lab viewer's Open V2 slot correctly rejects R1 because it is a different mesh. This was verified with the actual viewer loader against a positive V2 control. The studio file was reopened, rendered and re-exported: the binary chunk is byte-identical, only the scene name in the JSON differs.

## Design review
- Rebuilt hood as an overhanging, piped horseshoe opening with temple studs; layered cowl, shoulder capelet, lighter collar and linked rosette fasteners. New swept clumps, cheek, nose, mouth and brow shaping on the original Quaternius body. Hair remains chunkier and eyes more stylized than the painted reference.
- Cut a new flared train with fan folds and geometric embroidery following the same UVs as the fabric. Replaced the V2 surface check with a dedicated 2K dyed atlas, 1K roughness and normal relief. More contrast and less worn than the concept. No scar, weapon, combat logic or VFX added.
- Fitted the forearm wraps, torso, thighs and boot shafts. Matte charcoal fabric is separate from turned leather straps, shin welts and brass hardware. The wraps still read thicker and the shoes simpler than the sheet. The suspended bag now follows the thigh while its loop roots stay at the belt.
- Original character references and pinned source: https://github.com/rua-den/ash-asset-lab/tree/4351b13413cf8f832516e82579559c587f6430b8 . The visual goal is docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png. Compare only the two Blender renders as matched-camera output; concept crops are illustrative.

## Validation and limits
- V2 local control: Blender 4.3.2 rebuild verified against c18967b22448582d8ae4e778b65d90d69e00cbf5c58c3e7b30d390ea782dceb2. R1: 39,053 triangles (V2 39,643), 22 meshes, 50 primitives, 18 materials, one skin, 30 embedded maps at most 2048 px. R1 is not a V2 release or an approved in-game asset.
- Strict GLB and rig validators, candidate technical gate, 9 gate regression tests. Same 65 joints, no extra, missing, parent or out-of-tolerance bind position errors. No unweighted costume vertices; maximum four influences. Exact match on all 8,775 keyed TRS channels across 45 clips (raw time/value/interpolation comparison).
- Godot 4.7.2 on Linux, **headless** GLTFDocument import and per-clip pose sampling of V2 and R1. Matching motion counts for 41 moving clips plus 4 intentionally static pose clips. Not an FPS, viewport, Windows GPU or ASH test. All attached renders are Blender Cycles, not Godot. The installed Blender reports unavailable optional Draco, unused vertex color and merged sampler warnings. The uncompressed GLB was validated independently; no Draco dependency.
- 514 regular sample frames across 45 clips and 400 dense frame checks in 11 high-motion clips. Worst tunic nearest-body proxy percentage 1.99% regular / 2.45% dense. This is a heuristic at 3 mm tolerance, not collision or screen coverage. A first trial failed the seated tunic proxy, so the front ease was reduced and the full audit repeated.
- Still open: stiff cape in roll, hand/bag proximity in walk (peak 46.15% bag vertices inside proxy in Walk_Loop frame 18, vs 0% in sampled Sword_Attack and 1.71% in Swim_Fwd_Loop), hood/hair intersections and shoulder overlap at extreme poses. Do not infer visual, runtime, or gold approval from technical gate success. See evidence/kagari_goal_v1_audit.json (the original lab script always uses that filename; this is the R1 run).

## Source and provenance
Unpack the included scripts/kagari_r1 folder into a separate checkout at 4351b13413cf8f832516e82579559c587f6430b8. Use Blender 4.3.2 with bundled NumPy and glTF IO, Godot 4.7.2, Python 3 and Bash. From the repository root, run:

    bash scripts/kagari_r1/rebuild.sh ../Kagari_Rebuild_New

Only use a non-existing output directory. The recipe runs the individual steps used in the lab. If the fresh V2 binary differs, stop and do not overwrite the frozen source. Binary .blend file hashes need not reproduce across machines; compare animation streams and geometry. Use the studio subfolder for the prepared file. No paid services or downloads are used by the build.

Licensed Quaternius CC0 Female body, supplied skin/eyes and UAL1 Standard; leather, metal and fabric scan derivatives from the pinned lab's ambientCG and Poly Haven inputs. See licenses/ for the original license and source records. The script pack contains no V2 binaries; it requires that precise lab checkout.

## Godot motion comparison
Run `bash scripts/kagari_r1/render_motion.sh VERIFIED_V2.glb Kagari_R1.glb NEW_OUTPUT_DIR` on a desktop with Godot 4.7.2 and FFmpeg. It renders two real 3D viewports to a 1920×1080 board, samples both models at the same time and confirms matching right-hand transforms before capturing each frame. It encodes 238 frames at 30 FPS. Linux with Xorg and Mesa llvmpipe is adequate; `--headless` is not a rendering mode in this build. Neither model, game, nor frozen viewer is modified.

Cuts: 0:00 run, 0:02.37 slash, 0:03.93 reverse-angle run, 0:05.77 reverse-angle slash at 0.72× to show the windup and follow-through. `Sprint_Loop` runs in place; the scroll on the stage is for visual context only. Both slash cuts equip exactly the same simple scratch-only prop attached to `hand_r`. No hit reactions, effects, or production combat. The 30 FPS is the MP4 playback rate; not a GPU benchmark.
