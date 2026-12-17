extends SceneTree
## Check the actual F5 scene, including clip playback away from the first frame.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var bundle = load("res://kagari_bundle.gd")
	if bundle.GLB_HASH != "3a5d159075b4e5c132186c2f63cd385ca90188100f0863a70b08590fa3542b9f":
		push_error("R34 verification requires the full-resolution R34 bundle")
		quit(1)
		return
	var viewer = load("res://kagari_preview.tscn").instantiate()
	root.add_child(viewer)
	await process_frame
	if viewer.slots.size() != 1 or viewer.player == null or viewer.clips.size() != 53 or viewer.triangles != 81594:
		push_error("Expected the R34 slot with 81,594 triangles and 53 playable clips")
		quit(1)
		return
	var rigs: Array[Node] = viewer.model.find_children("*", "Skeleton3D", true, false)
	if rigs.size() != 1 or rigs[0].get_bone_count() != 65:
		push_error("Expected one 65-joint rig")
		quit(1)
		return
	var rig := rigs[0] as Skeleton3D
	var cape: MeshInstance3D
	for item in viewer.model.find_children("*", "MeshInstance3D", true, false):
		if item.get_blend_shape_count() == 10 and item.mesh.get_blend_shape_name(9) == "R34_StrideRoom":
			cape = item as MeshInstance3D
	if cape == null:
		push_error("Expected the cape with the R34 stride corrective")
		quit(1)
		return
	for angle in [-90.0, 90.0]:
		viewer._show_profile(angle)
		var forward: Vector3 = viewer.actor.global_basis.z
		var axis: Vector3 = viewer.camera.global_basis.z
		if viewer.camera.projection != Camera3D.PROJECTION_ORTHOGONAL or not is_zero_approx(axis.dot(forward)) or not is_zero_approx(axis.y) or not is_equal_approx(axis.dot(viewer.actor.global_basis.x), signf(angle)):
			push_error("Expected a level orthographic side view")
			quit(1)
			return
	viewer._set_view(3.8, 0.92, 16.0)
	if viewer.camera.projection != Camera3D.PROJECTION_PERSPECTIVE:
		push_error("Full view should restore perspective")
		quit(1)
		return
	var samples := 0
	for key in viewer.clips:
		viewer._quick_clip(key)
		if viewer.active_clip != key or viewer.player.current_animation != viewer.clips[key]:
			push_error("Failed to select " + key)
			quit(1)
			return
		# Let the 120 ms preview crossfade finish before testing a single clip.
		viewer.player.advance(0.20)
		var clip: Animation = viewer.player.get_animation(viewer.clips[key])
		for t in [0.0, 0.5, 0.95]:
			viewer.player.seek(clip.length * t, true)
			var room := cape.get_blend_shape_value(9)
			var expected := 0.0 if key in ["A_TPose", "Sprint_Loop"] else 1.0 - cape.get_blend_shape_value(0)
			if absf(room - expected) > 0.001:
				push_error("Wrong cape correction in " + key + " at " + str(t))
				quit(1)
				return
			for i in rig.get_bone_count():
				if not rig.get_bone_global_pose(i).is_finite():
					push_error("Non-finite pose in " + key)
					quit(1)
					return
			samples += 1
	print("KAGARI_R34_PLAYBACK_OK clips=", viewer.clips.size(), " joints=", rig.get_bone_count(), " samples=", samples)
	quit()
