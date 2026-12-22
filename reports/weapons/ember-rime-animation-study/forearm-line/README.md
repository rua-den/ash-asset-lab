# J3/J4 forearm line correction

Presentation-only follow-up to `4698105`, in the existing Godot Lab viewer. Reposes the animated upper/forearm and wrist over limited windows around frames 50 and 66. Original mesh, calibrated rigid hand mounts, timing and camera are unchanged. No external reference image is included.

![Actual Godot framebuffer before and after](front-review.jpg)

From the unchanged front camera, directed elbow→wrist and grip→tip angle mismatch at the two specified pose markers falls from 82.7° to about 0.0° (J3) and from 58.3° to 0.1° (J4). J3 points 55° down-right and J4 points 52° down-left. At these keys, the other hand remains raised. In the oblique view, the separate lines retain the visual offset of the unchanged physical grip in depth; no geometric grip offset was removed.

- [Frame projection before](before-framebuffer-projection.json) and [after](after-framebuffer-projection.json) use actual rig joint and tip markers projected into the same 1088×648 camera.
- [Native pose QA](line-report.json); [15/15 viewer controls](entry.log); [no paired-prop triangle intersections in 445 sampled poses](clearance.json). Not a claim of continuous or armor/cloth clearance.
- This is a Lab-only pose check: no live gameplay or device playtest.

Open `godot_scratch/duals/dual_view.tscn` with F6. In the viewer, use 3 or 4 to jump to the contact poses, and Q/E to switch cameras. To reproduce the pose-direction test:

    godot --headless --audio-driver Dummy --path godot_scratch --script res://duals/qa/check_forearm_line.gd -- /tmp/forearm-line.json
