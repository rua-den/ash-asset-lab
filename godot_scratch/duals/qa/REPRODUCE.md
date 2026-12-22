# Independent review tools

Run the same Godot 4.8 binary as the Lab preview and Blender 4.3.2+ with its standard NumPy module. No other source repo is required. The sampler calls the actual review scene through its normal set_review_frame playback path. It does not install a parallel solver or change the evaluated armature.

Copy viewer_qa.gd, analyze_motion.py, independent_mesh_clearance.py, entry_smoke.gd and review-config.example.json together inside the Lab checkout. In the steps below, set QA_DIR to that directory's absolute path. Start in the Lab checkout root.

    QA_DIR="/absolute/path/to/the/checked-in/qa/directory"
    cd godot_scratch
    mkdir -p qa-output
    godot --headless --path . --script "$QA_DIR/viewer_qa.gd" -- "$QA_DIR/review-config.example.json"
    python3 "$QA_DIR/analyze_motion.py" qa-output/dual-viewer-trace.json --report qa-output/dual-kinematics.json
    blender --background --factory-startup --python-exit-code 3 --python "$QA_DIR/independent_mesh_clearance.py" -- qa-output/dual-viewer-trace.json ../input/weapons/goal-95-review/Ember-Rime/ASH-Ember-Rime-V5.glb qa-output/dual-prop-clearance.json
    godot --headless --path . --fixed-fps 60 --script "$QA_DIR/entry_smoke.gd"

The viewer test sends real Space/S/R/numeric contact jumps and arrow steps, and Q/E camera-switch events. A detached viewer fixture can pass its normal --fixture FILE_ROOT option to both Godot commands. If the viewer scene moves from res://duals/dual_view.tscn, update the JSON scene entry and the scene path in entry_smoke.gd.

For actual graphical frames, omit --headless and set capture_dir and capture_frames (indices in the 120 Hz review samples) in the JSON. For full review media use the native viewer's recording entry point, because the paused sampler's HUD may display its last autoplay frame.

The V5/E prop audit uses the original hashed Lab GLB, independently normalizes the two exact triangle sets, and evaluates them against real viewer transforms. Each prop fits a conservative capsule around its complete axis (negative part includes pommel). The audit checks exact triangles in every 120 Hz sample whose conservative capsules could intersect; the rest are disjoint by the bound. A detected intersection makes the Blender invocation fail after saving the report. This is sampled only, not continuous collision detection. It doesn't establish character/cloth/ground interpenetration, game hit timing, or device performance.

## Grip-only follow-up: actual hilt-to-glove proximity

For the same ready/beat frames tested in the review, extract evaluated Godot skin
vertices and compare the physical wrap against the visible glove. Start inside
`godot_scratch`, and create `qa-output` as above. Use the same V5/E prop in each run.

    godot --headless --audio-driver Dummy --path . --script res://duals/qa/glove_fit.gd -- qa-output/grip-skin.json
    blender --background --factory-startup --python-exit-code 3 --python duals/qa/check_grip_contact.py -- qa-output/grip-skin.json ../input/weapons/goal-95-review/Ember-Rime/ASH-Ember-Rime-V5.glb qa-output/grip-contact.json

For the before case use `39cf2b9` with unchanged tools transplanted into an
isolated checkout. The distance metric covers sampled vertices of the central
wrap, not metal trim, and uses the original skin weights in each actual scene.

## Animation study: local timing and boot geometry

Create `qa-output` under `godot_scratch`, run the native sampler (top of this file) against the study and the unmodified grip reference `7a5ef3e`. Use the study copy of `review-config.example.json` for both runs so the same authored per-hand grip references are measured.

    python3 duals/qa/compare_craft.py /absolute/path/to/grip-baseline-trace.json qa-output/dual-viewer-trace.json qa-output/craft-metrics.json
    godot --headless --audio-driver Dummy --path . --script res://duals/qa/sole_probe.gd -- qa-output/sole.json

The boot probe writes frame, right minimum world Y, left minimum world Y.
Compare with the stage plane at −0.019 m, not world Y = 0.
