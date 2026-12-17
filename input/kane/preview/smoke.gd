extends SceneTree
## Run after the first editor import. Nonzero on any failed baseline assertion.
var failures: Array[String] = []

func _initialize() -> void:
	call_deferred("_run")

func _check(ok: bool, reason: String) -> void:
	if not ok:
		failures.append(reason)
		push_error(reason)

func _key(viewer: Node3D, key: Key) -> void:
	var event := InputEventKey.new()
	event.pressed = true
	event.keycode = key
	viewer.get_viewport().push_input(event)
	event.pressed = false
	viewer.get_viewport().push_input(event)

func _run() -> void:
	var scene := load("res://kane.tscn") as PackedScene
	var viewer := scene.instantiate() as Node3D
	root.add_child(viewer)
	for i in 5:
		await process_frame
	var model: Node3D = viewer.get("model")
	var skeleton: Skeleton3D = model.get("skeleton")
	var anim: AnimationPlayer = model.get("animation_player")
	var armor: Node3D = model.get("armor")
	var blade: Node3D = model.get("blade")
	if skeleton == null or anim == null or armor == null or blade == null:
		push_error("Kane preview is incomplete")
		quit(1)
		return
	_check(model.get("skin").id == &"ashcroft_plate", "Kane default skin")
	_check(skeleton.get_bone_count() == 65, "65-bone rig")
	_check(armor.get_meta("variant") == &"heavy_plate" and armor.has_node("Cloth"), "Armor and drape")
	_check(armor.find_children("*", "MeshInstance3D", true, false).size() == 17, "Armor groups")
	_check(anim.get_animation_list().size() == 45 and anim.current_animation == "Idle", "UAL clips")
	_check(anim.get_animation("Idle").loop_mode == Animation.LOOP_LINEAR, "Idle loop")
	var surfaces := 0
	for mesh in skeleton.find_children("*", "MeshInstance3D", true, false):
		if armor.is_ancestor_of(mesh):
			continue
		for surface in mesh.mesh.get_surface_count():
			var mat := mesh.get_active_material(surface) as ShaderMaterial
			if mat != null and mat.get_shader_parameter("albedo_texture") is Texture2D:
				surfaces += 1
	_check(surfaces == 3, "Expected eyebrows, eye and body albedo")
	var body := skeleton.get_node_or_null("SuperHero_Male") as MeshInstance3D
	var masked := false
	if body != null and body.mesh.get_surface_count() == 1:
		var material := body.get_active_material(0) as ShaderMaterial
		var arrays := body.mesh.surface_get_arrays(0)
		var cover: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
		var min_value := 1.0
		var max_value := 0.0
		for color in cover:
			min_value = minf(min_value, color.r)
			max_value = maxf(max_value, color.r)
		masked = (material != null and material.shader == AshArmorKit.BODY_SHADER
			and arrays[Mesh.ARRAY_CUSTOM0] != null and min_value < 0.1 and max_value > 0.9)
		print("KANE_MASK: vertices=", cover.size(), " range=", min_value, "..", max_value)
	_check(masked, "Stock body mask, uncovered skin and bind-pose data")
	var tip := blade.get_node_or_null("Model/Tip") as Node3D
	_check(tip != null and is_equal_approx(blade.global_position.distance_to(tip.global_position), 0.95), "Blade length")
	_key(viewer, KEY_SPACE)
	_check(not anim.is_playing(), "Pause")
	var hand := skeleton.find_bone("hand_r")
	var palm: Vector3 = model.get("palm")
	var first := Vector3.ZERO
	for t in [0.1, 0.6, 1.2]:
		anim.seek(t, true)
		await process_frame
		await process_frame
		var grip := skeleton.global_transform * (skeleton.get_bone_global_pose(hand) * palm)
		_check(grip.distance_to(blade.global_position) < 0.0001, "Palm drift at %.2f" % t)
		if t == 0.1:
			first = grip
	_check(first.distance_to(blade.global_position) > 0.0001, "Idle moves the rig")
	_key(viewer, KEY_SPACE)
	_check(anim.is_playing(), "Resume")
	for key in [KEY_1, KEY_2, KEY_3]:
		_key(viewer, key)
		_check(viewer.get("yaw") == {KEY_1: 0.0, KEY_2: 20.0, KEY_3: 180.0}[key], "Camera preset")
	var camera := viewer.get_node("Camera") as Camera3D
	var before := camera.transform
	var drag := InputEventMouseMotion.new()
	drag.button_mask = MOUSE_BUTTON_MASK_LEFT
	drag.relative = Vector2(30, 15)
	root.push_input(drag)
	_check(not camera.transform.is_equal_approx(before), "Camera orbit")
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	var size_before := camera.size
	root.push_input(wheel)
	_check(camera.size < size_before, "Camera zoom")
	_key(viewer, KEY_B)
	_check(not blade.visible, "Blade toggle")
	_key(viewer, KEY_H)
	_check(not viewer.get_node("Help").visible and not viewer.get_node("Keys").visible, "HUD toggle")
	print("KANE_SMOKE: ", "PASS" if failures.is_empty() else "FAIL", " issues=", failures.size())
	quit(0 if failures.is_empty() else 1)
