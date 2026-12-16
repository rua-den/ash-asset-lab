extends SceneTree
## The historical viewer slots are identity-locked. R1 must NOT impersonate V2.
func _initialize():
	call_deferred("check")

func check():
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		quit(2)
		return
	var viewer = load("res://viewer.gd").new()
	root.add_child(viewer)
	viewer._load_asset(args[0],2)
	if not viewer.slots.has(2) or viewer.slots[2].note != "Verified V2 rebuild":
		printerr("V2 baseline did not load")
		quit(1)
		return
	var baseline = viewer.slots[2].model
	viewer._load_asset(args[1],2)
	if viewer.slots[2].model != baseline or "Rejected V2: 39053 tris" not in viewer.status.text:
		printerr("Unexpected frozen-slot behavior")
		quit(1)
		return
	print("R1_VIEWER_CHECK_OK: real viewer.gd accepted the verified V2 control, rejected R1 as V2 and preserved the control.")
	print(viewer.status.text)
	viewer.free()
	quit(0)
