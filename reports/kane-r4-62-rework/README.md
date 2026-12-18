# Kane R4 rework — Camera-registered sculpt

**Current:** [EarWindowSoft: uncover the true ear, exact Lab F5](earwindow-review.md) · [NapeLustreSoft lower albedo and six-view gallery](lustre-review.md) · [EyeHood brow and orbital sculpt](eyehood-review.md) · [SideWave: side crown and nape](sidewave-review.md) · [prior FringeHybrid forelock](fringe-review.md) · [Guarded armor and eight-view body archive](armor-play-gallery.md). [GoalCanon](goalcanon-gallery.md) preserves the prior face/collar milestone. None of these checkpoints locks the owner’s final design.

Source: the original **R4** identified by `f91a632e8779bdfe6067797a36416acbb8359e1e` and `input/kane/r4/QA.json`. Editable source SHA-256: `e202b3b161f0875e79e0f232455c8e96c3f03ebad4322e86d0ed4ecffe80f4e4`. Not R4 A2 or R5. Asset Lab only.

[Goal / original / face sculpt](face-compare.jpg) · [checked values and file hash](face.json)

**Changed:** lengthened the nasal envelope and philtrum, advanced and lowered the lip seam, softened the submalar plane, reset ear bowl and helix, widened the jaw angle without enlarging the whole chin, moved attached lid/brow surfaces, and softened residual cheek highlights. Packed front/profile references add a skin-only colour glaze on skinned surface UVs. No image card replaces geometry. New Blender geometry is real: 12,138 face vertices moved by >0.1 mm.

**Matched views:** on a 512 px neutral-rest registration the side nose tip moved from (76.2, 273.5) to (73.5, 293.2) next to the manually traced Goal (74,289); the front lip proxy moved from y340.9 to 356.1 vs Goal y357. The nose slightly overshoots. The lower chin, upper lip shape, heavy fringe and partly hidden ear still differ. Image registration and illustration ambiguity mean these are local diagnostics, not a likeness score.

**Verification:** cleanly reopened the saved sculpt in official Blender 5.0.1 (cloud, headless via stdio MCP). 31 skinned meshes retain their topology counts and complete per-vertex weights; 65 rest bones/parents, 45 actions/names/ranges, 45 NLA track names, 5 facial morphs. Largest transported expression displacement discrepancy 1.2e−7 m. Owner approval pending.

**Rebuild:** use the exact editable input above, not the Godot GLB. Create `<work>/work` and `<work>/delivery`. Run `blender -b --disable-autoexec Kane-R4.blend --python-exit-code 1 -P scripts/kane_r4_rework/sculpt_face.py -- <absolute-work>`. The script produces `delivery/Kane-R4-Face.blend`; the packed Goal is alongside the model in workspace **04 Compare**. Full Blender output belongs in the external delivery, not generated Git output. At this historical face-only checkpoint F5 used R4; see the current runtime below.


## Current delivery

**[Open the latest head and runtime comparison](earwindow-review.md)** · [Armor comparison](kane-armor-play.md) · [Earlier full GoalCanon head gallery](index.html) · [exact artifact IDs and native verification](final.json) · [F5 instructions](GODOT.md). Start with the final front and profile with the original artwork on the geometry, then turn to the opposite temple. Older milestones below are preserved for comparison.

## 02 Hair

[Goal / face checkpoint / hair sculpt](hair-compare.jpg) · [checkpoint and QA](hair.json). On the same face, the new crown is slightly higher and broader, the ear opening is clearer, and the nape now tapers into strands below the base of the ear instead of a short bundle. 153 original hair components dressed; 28 original flyaway tubes repositioned along the looser nape. Profile/front colour brushed onto the real hair surface; no new triangles, cards or head weights. The posterior mass is still more regular than the illustration and the original ear's pink helix remains sculptural. Owner approval pending.

Run `sculpt_hair.py` on the **Face** checkpoint to produce `delivery/Kane-R4-Hair.blend` with the side Goal set in **04 Compare**. This stage does not update the default Godot model.


## 03 Silhouette and poses

[Goal / input / reshaped body](body-compare.jpg) · [neutral standing targets](neutral-body.jpg) · [pose stress sheet](poses.jpg) · [verify rig and key curves](body.json). Lower, curved scarf drape; slimmer waist/belt, less flared pauldrons, darker cool steel / softer brass contrast, tapered and longer asymmetrical red panels, and lengthened sabaton toes. Idle pose remained the original: the two silhouettes are not expected to coincide with the illustration's neutral posture. For a closer comparison, an additional **unbaked** FK standing pose is shown beside original front/side/back refs. Garnet cloth and the shape of the pauldrons remain visually different. Three original moving snapshots: walk frame 9, jump 21 and attack 21. These are checks of silhouette, not new gameplay clips.

After Hair run `sculpt_body.py` to produce the Body checkpoint. The 45 original actions' curve paths, component indices, key positions, tangent handles and interpolation hashes match the source. This checkpoint alone did not replace F5. The branch now uses the tested rework linked below.


## 04 Register actual owner art in the 3D scene, then refine against it

[Owner / in-camera wire + reference / clean sculpt](overlay.jpg) · [mesh only with all colour projections off](clay.jpg) · [registration and re-opened QA](overlay.json). Five orthographic cameras use the original packed **front and profile head**, and **front, side and back standing body**, at 38% with actual Blender Camera Background Images. Each also has an optional matching in-place Image Empty, hidden to avoid overlaying the reference twice. **04 Compare** retains the source in its own Image Editor. No camera references are in the game mesh.

With the profile reference visibly superimposed, the ear was too far forward/low, the most prominent nose area about four pixels low, and the chin about four pixels high. Corrected both auricle meshes and their attachment, cleared the locks around the visible ear, tightened the eye glints and refined the nose and chin. In the exact 512 px front registration the chin y420.4 → 424.0 for Goal y424. In side view the *same sculpted nose vertex* y293.2 → 289.0 for Goal y289; after the edit its immediate neighbour is 0.01 px farther forward and sits at y286.3, so the silhouette error is not literally zero. Reference opacity and wire are off in the third column. Cycles does not render camera-background UI, so the proof frames use that same registered camera and a separate 38% transparent, camera-aligned proof plane inside Blender. This is a real render, not a desktop screenshot. Original owner art is never replaced.

Rebuild after step 03 with `register.py`, then `polish.py`. The optional standalone `Kane-Goal-Stance.blend` in the private artist bundle is a single independently appendable Goal stance ([reproducer](../../scripts/kane_r4_rework/pose_asset.py)); it does **not** add an action to the source/runtime's 45 clips. In Blender, import with File → Append → that .blend → Action → Kane RW | Goal Stance.

## 05 Play the rework

**F5 now uses the checked rework.** [Open in Godot / tests / limitations](GODOT.md) · [mesh registration against the three full-body owner drawings](body-overlay.jpg). Windows player and performance certification are not claimed.


## 06 Rear-hair flow, registered to an actual owner detail

[Owner crop / previous / rebuilt rear and oblique](nape-review.jpg) · [mesh, reference, integrity and scalp checks](nape.json). The **original** Body-Back showed feathered V-shaped layering above the red scarf. Registered a crop of that drawing as a sixth camera view; it is an owner detail, not a separately authored orthographic head sheet. Recurved 29 existing mesh locks into layered bands and redirected 48 existing fibre groups plus 17 loose wisps. The inner hair cap follows the real head surface, so the scalp cannot bulge through at the sampled back-head points. A fixed 9×6 test hit bare skin 12/54 times on a rejected draft; corrected release 0/54. This is not a guarantee about every pixel or pose. No new triangles. The high crown is still softer in the drawing, and the material reads warmer under the original rig lights.

The artist handoff packs **four separately labelled INFERRED** angles (-90, 180, -135, +135). They are 28% reference overlays, not new owner drawings, not ground truth, and were not sampled into the game. The 5 original camera registrations + 1 cropped original are at 38%. On reopening Blender, **01 Portrait** actually opens with the live front camera. Choose 04 Compare for the split viewport and original reference, or 03 Profile for the side. The Native .blend remains in the private delivery; the repository keeps sources and small evidence.

## 07 The other profile, and the delivered mesh

The eight-view review exposed a flaw the preferred three-quarter portrait concealed: at −90° the old R4 paint projected a second pinna onto the cheek/under-jaw and produced rectangular streaks above it. [Earlier vs final on both temples](temples.jpg). The real 532 pinna vertices were resculpted to follow the sides of the cranium. Ear markings now land only on the actual two ears; a protected hair-only donor removes skin pixels from the real lock surfaces. Both pigment gates are baked into the two 2K runtime UV atlases, not applied as camera cheats. The optional opposite-profile drawing is explicitly inferred; only +90° has an owner-authored isolated profile.

[Final owner Goal / in-place 38% wire / clean model](ship-overlay.jpg) · [eight actual clean Blender views](final-turn.jpg) · [comparison against the four inferred angles, NOT owner goals](inferred.jpg) · [rear detail against the owner's original body drawing](back.jpg) · [delivery checks](final.json). All images of the model are Cycles renders of the actual mesh. Nothing was pushed to the game or main. The hair still reads in more structured locks than the loosely illustrated crown, and the PBR metal/scarf lighting is not an illustration match. Subjective sign-off remains with the owner.

Final dressed mesh rerendered in the [three matched standing views](final-body.jpg) and in [six real poses / frames](final-poses.jpg), not a repaint of an older body contact sheet. The [Blender helmet visibility probe](helmet.json) swept Off→On→Off→On in viewport AND renderer with auto-execution disabled, exactly matching the archived source drivers.

[Full owner three-quarter portrait, crop and real final render](portrait.jpg). This sixth owner drawing is a perspective painting; the 32° viewport is approximately related, not the calibrated front/profile pair. The source was cropped uniformly at (141,0) to (1043,902) only for this detail sheet.

[Dimensions and SHA-256 of 17 genuine raw proof frames](gallery.json); [commands to recreate them](REBUILD.md).


## SideWave • Side crown and nape checkpoint

[Same-camera owner comparison, actual wire-overlay, hair/neck-gear checks and exact portable hashes](sidewave-review.md) · [14 verified raw frames with proof mode labels](sidewave-raw). Local rear/side native hair shaping only; intentionally not a model-wide approval. See earlier snapshots in their exact galleries.


## EyeHood • Facial checkpoint

[Owner/candidate artwork, original eye closures, exact runtime and native archive hashes](eyehood-review.md) · [true front, side and portrait wire/clay/clean](eyehood-overlay.jpg). Local eye and brow surface changes only. The [SideWave eight-angle archive](sidewave-orbit.jpg) shows the exact prior head, before eye edits; do not label those frames EyeHood. The separately configured Lab remains the only project modified.


## NapeLustreSoft • Colour checkpoint and complete gallery

[Actual rear/oblique Blender frames, owner RGB cross-check and exact one-atlas Godot change](lustre-review.md). No new mesh or pose changes: entire EyeHood geometry and original animation bytes remain identical. The sculpture-only nape candidates were not merged into the default because they did not visibly solve the dark patch even when scalp coverage was restored.


## EarWindowSoft • Current separate Lab checkpoint

[Same-camera original Goal, exact face geometry and independent movement evidence](earwindow-review.md). The official profile ear proved correctly placed under three hair ribbons; the selected softer real curl reveals 3,083 of 3,765 native ear-window pixels instead of 2,361. The full 26-photo NapeLustreSoft gallery shows the immediately previous mesh, not the new ear result, and the cloth, armour and body poses remain unchanged.
