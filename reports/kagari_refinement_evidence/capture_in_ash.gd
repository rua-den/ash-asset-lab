extends SceneTree
## One-off, in-memory asset swap. No files or resources in the game checkout are edited.

class PreviewModel extends SuperheroCharacterModel:
	func _bind_rig(instance: Node3D) -> void:
		var skeletons := instance.find_children("*", "Skeleton3D", true, false)
		var players := instance.find_children("*", "AnimationPlayer", true, false)
		if skeletons.is_empty() or players.is_empty():
			return
		skeleton = skeletons[0] as Skeleton3D
		animation_player = players[0] as AnimationPlayer
		var library := animation_player.get_animation_library(&"")
		for clip in library.get_animation_list():
			var alias := StringName(String(clip).trim_suffix("_Loop"))
			if alias != clip and not library.has_animation(alias):
				library.add_animation(alias, library.get_animation(clip))

	func _apply_armor() -> void:
		pass  # The candidate already carries the authored garments.

	func _apply_materials(_node: Node) -> void:
		pass  # Review the actual embedded GLB PBR maps.

func _initialize() -> void:
	call_deferred("_run")

func _frames(count: int) -> void:
	for i in count:
		await process_frame

func _save(path: String) -> void:
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	if image.save_png(path) != OK:
		push_error("Capture could not be saved: " + path)

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var output := args[1]
	var idle_only := "--idle-only" in args
	DirAccess.make_dir_recursive_absolute(output)
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(args[0], state) != OK:
		push_error("Could not load candidate GLB")
		quit(2)
		return
	var instance := doc.generate_scene(state)
	var packed := PackedScene.new()
	if packed.pack(instance) != OK:
		quit(3)
		return
	instance.free()

	CharacterRegistry.config_path = "user://kagari_refinement_capture.cfg"
	PlaytestSession.mode = PlaytestSession.Mode.TRAINING
	PlaytestSession.intro_seen = true
	var arena := (load("res://game/playtest/playtest_arena.tscn") as PackedScene).instantiate()
	root.add_child(arena)
	await _frames(12)
	var player: Node3D = arena.player
	CharacterRegistry.apply_to(player, &"kagari")
	player.reset_player()
	var body := player.get_node("Motor/Body") as Node3D
	var old := body.get_node("CharModel") as SkeletalCharacterModel

	var candidate := PreviewModel.new()
	candidate.name = old.name
	candidate.model = packed
	candidate.model_scale = old.model_scale
	candidate.hand_bone = old.hand_bone
	candidate.offhand_bone = old.offhand_bone
	candidate.grip_position = old.grip_position
	candidate.grip_rotation_degrees = old.grip_rotation_degrees
	body.remove_child(old)
	old.free()
	body.add_child(candidate)
	await _frames(24)
	if candidate.skeleton == null or candidate.skeleton.get_bone_count() != 65 or candidate.hand_attachment == null:
		push_error("Candidate could not bind the game skeleton and weapon attachment")
		quit(4)
		return

	var camera := arena.camera_rig.get_node("Camera3D") as Camera3D
	print("ASH_CAPTURE ", JSON.stringify({
		"ortho_size": camera.size, "pitch": camera.global_rotation_degrees.x,
		"yaw": camera.global_rotation_degrees.y, "viewport": [root.size.x, root.size.y],
		"rig_bones": candidate.skeleton.get_bone_count(),
		"weapon_bone": candidate.hand_attachment.bone_name,
		"camera_is_current": camera.is_current(),
	}))
	var motor := player.get_node("Motor") as Node3D
	var starting_position := motor.global_position
	var separation := camera.global_transform.basis.x * 2.5
	separation.y = 0
	motor.global_position += separation
	await _frames(12 if idle_only else 30)
	await _save(output.path_join("ash_gameplay_idle.png"))
	if idle_only:
		arena.queue_free()
		await _frames(2)
		quit(0)
		return
	motor.global_position = starting_position
	await _frames(30)
	var e := InputEventKey.new()
	e.physical_keycode = KEY_J
	e.keycode = KEY_J
	e.pressed = true
	player.collector.accept_input_event(e)
	await _frames(2)
	e = e.duplicate()
	e.pressed = false
	player.collector.accept_input_event(e)
	await create_timer(0.086).timeout
	print("ASH_ACTION ", player.get_state_label())
	await _save(output.path_join("ash_gameplay_attack.png"))
	arena.queue_free()
	await _frames(5)
	quit(0)
