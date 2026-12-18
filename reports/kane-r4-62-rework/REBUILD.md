# Rebuild the editable from the exact R4

The actual run used official Blender 5.0.1 build `a3db93c5b259`, CPU Cycles, on Linux via a local private stdio MCP. The service negotiated MCP `2025-11-25`, listed its one fixed stage tool and called it against real Blender processes. No user's Windows Blender session or OS GUI screenshot is implied. Every input .blend was opened with auto-execution disabled. The Python sculpt files are ordinary bpy scripts; the local MCP is optional.

1. Obtain the editable R4 matching SHA-256 `e202b3b161f0875e79e0f232455c8e96c3f03ebad4322e86d0ed4ecffe80f4e4`. The GLB alone cannot recover the editable sources.
2. With Python, numpy, scipy and Pillow already installed, run `python scripts/kane_r4_rework/prepare_refs.py WORK REPO [--inferred-zip ARTIST-STUDIES.zip]`. It copies the six existing owner originals and reconstructs the rear crop/pigment and protected skin-only / hair-only donors. Omitting the private four-view ZIP still rebuilds all of the game mesh; its four optional cameras do not participate in the sculpt or atlas.
3. Run each stage from this checkout using `blender -b --disable-autoexec INPUT.blend --python-exit-code 1 --python SCRIPT.py -- /absolute/WORK`. Stage order (each .blend in WORK/delivery):
   - `sculpt_face.py` on exact input → Face
   - `sculpt_hair.py` on Face → Hair
   - `sculpt_body.py` on Hair → Body
   - `register.py` on Body → Registered
   - `polish.py` on Registered → Aligned
   - `sculpt_nape.py` on Aligned → Nape
   - `refine_temples.py` on Nape → Temples
   - `handoff.py` on Temples → Kane-R4-62-Rework.blend.
   `pose_asset.py` on Aligned builds a **separate** one-pose library; it does not alter the game clips.
4. Optional local MCP using Python MCP SDK: set `KANE_INPUT`, `KANE_WORK_DIR`, `BLENDER` and use `studio_mcp.py` as a local stdio server. This runs fixed stages only; it does not listen on a network interface.
5. With the same Blender command, run `check_stage.py -- WORK baseline` against R4 and `check_stage.py -- WORK Final` against the candidate. For runtime export run `bake_deltas.py -- WORK baseline` against R4 and `bake_deltas.py -- WORK rework` against the candidate. Call `python runtime.py WORK /absolute/original/Kane-R4.glb GODOT_DIR/KaneR4` with numpy, scipy, Pillow and a C compiler (`cc`; tested Linux). The compiler is only for reproducing the two 2K atlas bakes, not needed to open an existing Godot project. Source SHA and bounds checks reject an incompatible R4. Blender file hashes describe this delivered binary, not a promise that resaving a .blend produces byte-identical bytes. See the [Godot smoke](GODOT.md).

### Reproduce the final comparison frames (optional)

The delivery does not depend on the camera illumination rendered into any overlay. To generate the same clean plates with the exact file, run these with the same Blender and substitute WORK and the repository paths, or use the equivalent argument array in PowerShell. The pipe-delimited text in the .blend camera names is not a shell command.

```
blender -b --disable-autoexec Kane-R4-62-Rework.blend --python-exit-code 1 -P scripts/kane_r4_rework/render.py -- WORK ship color h0,h45,h90,h135,h180,h225,h270,h315,h32 448 5
blender -b --disable-autoexec Kane-R4-62-Rework.blend --python-exit-code 1 -P scripts/kane_r4_rework/overlay.py -- WORK ship-overlay "Face Front,Face Side" 0.38 wire
blender -b --disable-autoexec Kane-R4-62-Rework.blend --python-exit-code 1 -P scripts/kane_r4_rework/render.py -- WORK ship-poses color "b0@GoalStance@2,b90@GoalStance@2,b180@GoalStance@2,b36@Walk_Loop@9,b30@Jump_Start@21,b40@Sword_Attack@21" 448 4
blender -b --disable-autoexec Kane-R4-62-Rework.blend --python-exit-code 1 -P scripts/kane_r4_rework/helmet_probe.py -- WORK ship
```

Use an absolute WORK path. Outputs from these calls go to `WORK/render/` and `WORK/work/`; they do not save over the delivered mesh. Art-output hashes are for the delivered pixels, not a promise of bit-for-bit Cycles determinism on another operating system. The linked [gallery](index.html) is static and opens locally without a webserver.

## Goal refinement (current branch runtime)

Reopen the verified `36a7802` editable .blend, **not the original R4 or an older tagged screenshot**. Its SHA-256 is `47a1eb22a8a18f08254ed309c28870103ee607fd529a98fdfa6561cd3833d91e`. With absolute WORK and the same Blender invocation documented above, repeat:
1. `hair_polish.py -- WORK GoalHair 1` on that exact archive.
2. `face_polish.py -- WORK GoalFace 1` on the Hair file.
3. `hair_detail.py -- WORK GoalHairDetail 1` on the Face file.
4. `chroma_polish.py -- WORK GoalLook` on the HairDetail file. This writes the material factors for the portable PBR export.
5. `study_goal.py -- WORK GoalRefine` on the Look file. This saves the technically checked editable model with the new portrait camera. For the optional new editable standing pose, run `pose_goal_asset.py -- WORK` against the saved mesh. It emits a separate project; it does not add a game clip.
6. Original input for `bake_deltas.py -- WORK baseline` and `runtime.py` is still the same archived R4 .blend and its matching original `Kane-R4.glb`. Pass `rework` to bake from GoalRefine, generate the protected pigment sheets with `pigment_crop.py` / `temple_maps.py`, and rerun the native import/smokes. `goal_audit_glb.py WORK ORIGINAL_GLB NEW_GLB` checks exact clip, skin and morph buffer equality.

`capture_goal.py -- WORK canon clean "Face Front,Face Side,Body Front,Body Side,Body Back,Portrait" 512` produces the clean set. Substitute `wire` for a translucent Goal over the real mesh and `clay` for neutral geometry-only proof. Prefer separate launches per mode on low-memory computers. The comparison pose is separate from the runtime actions and the perspective portrait is an approximate reference solve.

## Additional GoalCanon solve
After creating GoalRefine, run `jaw_canon.py -- WORK GoalJawCorner 1 corner` from the exact GoalRefine file and `cloth_canon.py -- WORK GoalCanon` from that jaw file. The corner candidate wins the same dense profile raster checked against the actual 512 image; other passes in the JSON remain alternatives, not part of the shipped mesh. Copy `WORK/work/goal-pbr-jawcloth.json` to `WORK/work/goal-pbr.json` before baking (leave old source palette alone for reproducing the prior stage). Repeat `bake_deltas.py -- WORK rework` and game export from the current `Kane-R4-GoalCanon.blend`. Add the separate pose action with File → Append → the supplied stance file → Action → Kane RW | Goal Stance Refined, not by overwriting the animation library.


## Latest branch runtime: ArmorPlay

Keep the exact GoalCanon mesh. Rebuild the protection masks per [prior armor evidence](kane-armor-stage.md). Run `armor_sculpt.py -- WORK GoalArmorSealFair 1 sealfair` on that exact GoalCanon editable. Run `armor_matte.py -- WORK GoalArmorPlay split` on SealFair; keep `goal-pbr-armor-matte-split.json` as `WORK/work/goal-pbr.json` for the runtime export. This is the independently color-tested grade. Do not promote the rejected armed-shoulder trials. On the final asset, run `capture_goal.py -- WORK armor-play all "Body Back,Body Front,Body Side" 512`; `armor_board.py` arranges the true photographs without repainting. See the [latest verified source and tests](kane-armor-play.md).


## Latest default Lab asset: FringeHybrid

Use the exact ArmorPlay source (SHA-256 `92b83e451e4b8cc912018c4d3acc35ae39683dd84990d8087b1e8a58e2ef0aed`). Run `fringe_ribbon.py -- WORK GoalFringeHybrid .83 hybrid`, then bake original R4 → rework as above with the same ArmorPlay material palette. For a matched camera proof run `capture_goal.py -- WORK FringeHybrid all "Face Front,Face Side,Portrait" 512`. To compare helmet-on before/after, this stage accepts `-- WORK snapshot clean "Face Front,Face Side" 416 helmet-on`. Both exact helmet-on pictures match ArmorPlay byte-for-byte as RGB pixel arrays (different PNG metadata may be present). Verified portable runtime remains Godot 4.8.


## Rebuild current SideWave stage

Use exact FringeHybrid edit SHA-256 `d749676f57ab928f7b8c8834d5f790cfd8fe4327e6a15680db9d404677e50179`. Copy [`side-input-profile.json`](side-input-profile.json) as `WORK/work/side-ribbon-probe-FringeHybrid.json`, or obtain it using `probe_mesh.py -- WORK FringeHybrid` and `side_ribbon_probe.py WORK FringeHybrid` (`cc -O2 -shared -fPIC raster.c -o WORK/work/raster.so`; official Goal profiles from the packed images). Run `side_ribbon_sculpt.py -- WORK GoalSideWave 1.06` in real Blender 5.0.1. Keep the baseline ArmorPlay PBR JSON; run the normal exporter from exact R4 mesh/key baseline and this new native edit. `capture_goal.py -- WORK SideWave all "Face Front,Face Side,Portrait,Rear detail" 512` rebuilds the three modes. Use `probe_mesh.py -- WORK SideWave` on the new file and `hair_clearance_pair.py -- WORK both` on SideWave to resample the Godot-equivalent pre-subdivision mesh at actual original NLA frames; it asserts HEAD weights and the original transform and verifies all affected deformations in Blender before comparing. No changes are saved from QA. Native and portable checks are in [SideWave proof](sidewave-proof.json).


## Rebuild current EyeHood stage

On exact SideWave native SHA-256 `80f9fdff6423f18fde0cdbeff8e96c9398f831ef6020173c53661c69569790d9`, run `brow_ribbon.py -- WORK GoalBrowClean 1.15`. Then run `orbit_eye.py -- WORK GoalEyeHood 3.0 2.2` on the resulting GoalBrowClean .blend. Both are scoped bpy procedures on the existing rig mesh and use the actual packed front and side Goal. Rebuild with exactly the same SideWave material palette and original R4 glTF source. `capture_goal.py -- WORK EyeHood all "Face Front,Face Side,Portrait" 512` yields the clean/overlay/clay proofs. The fixed optional MCP steps `sidewave`, `brow_clean`, `eye_hood`, `eye_goal_captures` are also available. `face_motion_probe.py` evaluates the original shape keys without resaving changes. [Current proof and hashes](eyehood-proof.json).


## Rebuild NapeLustreSoft albedo-only stage

On exact native EyeHood SHA-256 `f2798c571376f15aac970baeaa329ee3870f784135ec9b97171a1ae40acc83b0`, run `nape_lustre.py -- WORK GoalNapeLustreSoft .53` or fixed optional local MCP step `nape_lustre_soft`. It marks only the existing posterior cap and adds the same authored linear albedo used by the optional `RW.NapeLustre` stage of `render_atlas.c` + `runtime.py`. Running the new exporter without that attribute reproduces EyeHood's exact old GLB. Preserve the original palettes from EyeHood and keep all camera registration. `capture_goal.py -- WORK LustreProof all "Rear detail" 512` gives actual registered three modes. [Verified runtime and camera evidence](lustre-proof.json).


## Rebuild EarWindowSoft

From exact NapeLustreSoft SHA-256 `2573b04757e311d1b254fa2867484759d27ab45f6e8e5be10b280d781ff17ea7`, copy [the measured prior side ear trace](earwindow-baseline-trace.json) to `WORK/work/temple-window-EyeHood.json`, then run `temple_window.py -- WORK GoalEarWindowSoft .72` via Blender 5.0.1 or fixed MCP step `ear_window_soft`. Use the same optional cap albedo attribute and original R4 export baseline. `temple_window_probe.py` audits the current registered editable geometry. For a motion check, use `hair_clearance_pair.py -- WORK both EyeHood EarWindowSoft`; EyeHood and NapeLustreSoft had identical rest geometry and rig. Prepare `probe-EyeHood.*` and `probe-EarWindowSoft.*` first using `probe_mesh.py`. Camera proof uses original named front, side and portrait with the fitted camera, not a different light rig.
