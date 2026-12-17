extends SceneTree
## Check the actual F5 scene, including clip playback away from the first frame.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var bundle = load("res://kagari_bundle.gd")
	if bundle.GLB_HASH != "7ca785b4a5bb7551c536357f4d122838d46ab7b16e2049342a75010b8c56737b":
		push_error("R33 verification requires the full-resolution R33 bundle")
		quit(1)
		return
	var viewer = load("res://kagari_preview.tscn").instantiate()
	root.add_child(viewer)
	await process_frame
	if viewer.slots.size() != 1 or viewer.player == null or viewer.clips.size() != 53 or viewer.triangles != 81594:
		push_error("Expected the R33 slot with 81,594 triangles and 53 playable clips")
		quit(1)
		return
	var rigs: Array[Node] = viewer.model.find_children("*", "Skeleton3D", true, false)
	if rigs.size() != 1 or rigs[0].get_bone_count() != 65:
		push_error("Expected one 65-joint rig")
		quit(1)
		return
	var rig := rigs[0] as Skeleton3D
	var samples := 0
	for key in viewer.clips:
		viewer._quick_clip(key)
		if viewer.active_clip != key or viewer.player.current_animation != viewer.clips[key]:
			push_error("Failed to select " + key)
			quit(1)
			return
		var clip: Animation = viewer.player.get_animation(viewer.clips[key])
		for t in [0.0, 0.5, 0.95]:
			viewer.player.seek(clip.length * t, true)
			for i in rig.get_bone_count():
				if not rig.get_bone_global_pose(i).is_finite():
					push_error("Non-finite pose in " + key)
					quit(1)
					return
			samples += 1
	print("KAGARI_R33_PLAYBACK_OK clips=", viewer.clips.size(), " joints=", rig.get_bone_count(), " samples=", samples)
	quit()
