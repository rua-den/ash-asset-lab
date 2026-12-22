extends SceneTree
## Draws no debug geometry and does not change the animation. Measures the actual
## scene's physical tip marker, calibrated grip and evaluated forearm bones.
func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		push_error("usage: check_forearm_line.gd -- /absolute/path/report.json")
		quit(2)
		return
	var scene := (load("res://duals/dual_view.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	if not scene.accepted:
		quit(2)
		return
	scene.running = false
	var out := {}
	var fail := false
	var checks := [
		{"frame":50.0,"side":"r","name":"Ember","target_deg":55.0},
		{"frame":66.0,"side":"l","name":"Rime","target_deg":128.0},
	]
	for camera in [0,1]:
		scene._angle(camera)
		var view: Camera3D = scene.camera
		for key in checks:
			scene.set_review_frame(key.frame)
			var side: String = key.side
			var rig: Skeleton3D = scene.skeleton
			var elbow: Vector3 = rig.global_transform * rig.get_bone_global_pose(rig.find_bone("lowerarm_"+side)).origin
			var wrist: Vector3 = rig.global_transform * rig.get_bone_global_pose(rig.find_bone("hand_"+side)).origin
			var prop: Node3D = scene.mounts[side]
			var point: Vector3 = prop.get_node(key.name+"Tip").global_position
			var arm := view.unproject_position(wrist) - view.unproject_position(elbow)
			var blade := view.unproject_position(point) - view.unproject_position(prop.global_position)
			var projected_turn := absf(rad_to_deg(arm.angle_to(blade)))
			var grip_px := absf(arm.normalized().cross(view.unproject_position(prop.global_position)-view.unproject_position(wrist)))
			var blade_angle := rad_to_deg(blade.angle())
			var spatial_turn := rad_to_deg((wrist-elbow).angle_to(point-prop.global_position))
			out["%d-%d" % [camera,key.frame]] = {
				"arm_deg":rad_to_deg(arm.angle()),
				"blade_deg":blade_angle,
				"projected_turn_deg":projected_turn,
				"spatial_turn_deg":spatial_turn,
				"grip_offset_px":grip_px,
				"grip_offset_ratio_to_screen_forearm":grip_px/arm.length(),
			}
			if spatial_turn > .5 or (camera == 0 and (grip_px/arm.length() > .005 or absf(blade_angle-key.target_deg) > 1.0)):
				fail = true
	out["pass"] = not fail
	var file := FileAccess.open(args[0],FileAccess.WRITE)
	if file == null:
		quit(2)
		return
	file.store_string(JSON.stringify(out,"  ")+"\n")
	print(JSON.stringify(out,"  "))
	quit(1 if fail else 0)
