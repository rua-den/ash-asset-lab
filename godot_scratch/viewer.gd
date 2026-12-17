extends Node3D
## Local-only interactive asset viewer. Does not edit source meshes or the game.
const Bundle = preload("res://kagari_bundle.gd")
const D_MODE := 3
const D_COMPARE := 4
const D_KEYS := [
	"KGR_Slash_Diag_LR_V1", "KGR_Slash_Diag_RL_V1", "KGR_Slash_Rising_V1",
	"KGR_Punch_Lead_V1", "KGR_Punch_Rear_V1", "KGR_Kick_Front_V1",
	"KGR_Kick_Side_V1", "KGR_Bow_Fire_V1",
]
@export var bundled_d_on_start: bool = false
var key_light: DirectionalLight3D
var shadow_button: Button
var fps_tick := 0.0
const ORIGINAL_SHA := "fb0d4d901ceb27d4a52f211f1f4746235b4baedb841f21efc7e7e7766a9b2bc4"
const REBUILD_SHA := "c18967b22448582d8ae4e778b65d90d69e00cbf5c58c3e7b30d390ea782dceb2"
const V1_REF := "378a09947a344c5405485cb4878f6a25956b2af0"
const V1_MATERIALS := ["MI_Hair_2", "MI_Eyes", "K_Leather", "K_Brass", "K_Wine",
	"K_WineDark", "K_Hair", "K_Charcoal", "K_Thread", "K_Ivory", "MI_Superhero_Female"]
const V2_MATERIALS := ["K_Bodice", "K_BodiceCenter", "K_BodiceSide", "K_BootLeather",
	"K_BootPanel", "K_BootSole", "K_Brass", "K_Charcoal", "K_Hair", "K_Ivory",
	"K_Leather", "K_LinenEdge", "K_Thread", "K_Wine", "K_WineDark",
	"MI_Eyes", "MI_Hair_2", "MI_Superhero_Female"]
const QUICK := {
	"Idle": "Idle_Loop", "Walk": "Walk_Loop", "Run": "Jog_Fwd_Loop",
	"Sprint": "Sprint_Loop", "Jump": "Jump_Start", "Roll": "Roll",
	"Attack": "Sword_Attack", "Cast": "Spell_Simple_Shoot", "Hit": "Hit_Chest",
}
var actor: Node3D
var model: Node3D
var player: AnimationPlayer
var camera: Camera3D
var picker: FileDialog
var choices: OptionButton
var status: Label
var stats: Label
var motion: Label
var speed_slider: HSlider
var pause_button: Button
var clip_buttons: Array[Button] = []
var clips: Dictionary = {}
var clip_names: Array[String] = []
var materials: Dictionary = {}
var triangles: int = 0
var bone_count: int = 0
var yaw: float = 25.0
var profile_view := false
var pitch: float = 16.0
var distance: float = 3.8
var focus_height: float = 0.92
var preview: bool = false
var paused: bool = false
var dragging: bool = false
var vertical_speed: float = 0.0
var airborne: bool = false
var landing_time: float = 0.0
var action_time: float = 0.0
var active_clip: String = ""
var source_note: String = ""
var slots: Dictionary = {}
var load_slot: int = 2
# 0 = V1/V2, 1 = historical V1, 2 = frozen V2, 3 = Kagari R34, 4 = V2/R34.
var view_mode: int = 0

func _ready() -> void:
	_build_stage()
	_build_ui()
	if bundled_d_on_start:
		view_mode = D_MODE
		var folder := Bundle.bundled_dir()
		var glb := Bundle.resolve_bundled_glb(folder) if Bundle.matches_manifest(folder.path_join("motion.json")) else ""
		if glb.is_empty():
			_refresh_status("Kagari R34 package missing or checksum mismatch. Update the checkout.")
		else:
			_load_asset(glb, D_MODE)
		if "--verify-sandbox" in OS.get_cmdline_user_args():
			_verify_sandbox.call_deferred()
		return
	var root := ProjectSettings.globalize_path("res://").path_join("..").simplify_path()
	for version in [1, 2]:
		var relative := "output/kagari_v1_378a099/kagari_v1.glb" if version == 1 else "output/kagari_v2/kagari_v2.glb"
		var path := root.path_join(relative).simplify_path()
		if FileAccess.file_exists(path):
			_load_asset(path, version)
	_refresh_status()
	if slots.is_empty():
		motion.text = "Build V1 and V2 from the repo root, then F5."

func _build_stage() -> void:
	actor = Node3D.new()
	add_child(actor)
	camera = Camera3D.new()
	add_child(camera)
	camera.current = true
	camera.fov = 45.0
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#20242e")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#c4c9d7")
	env.ambient_light_energy = 0.65
	world.environment = env
	add_child(world)
	var sun := DirectionalLight3D.new()
	key_light = sun
	sun.rotation_degrees = Vector3(-48, -35, 0)
	sun.light_energy = 1.35
	sun.shadow_enabled = not bundled_d_on_start
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-20, 140, 0)
	fill.light_energy = 0.55
	add_child(fill)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(40, 40)
	var ground_mat := StandardMaterial3D.new()
	ground_mat.albedo_color = Color("#343844")
	ground_mat.roughness = 0.95
	plane.material = ground_mat
	ground.mesh = plane
	ground.position.y = -0.015
	add_child(ground)
	_update_camera()

func _build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var panel := PanelContainer.new()
	panel.position = Vector2(12, 12)
	panel.custom_minimum_size = Vector2(300, 0)
	layer.add_child(panel)
	var margin := MarginContainer.new()
	for side in ["left", "top", "right", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 10)
	panel.add_child(margin)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 7)
	margin.add_child(box)
	var title := Label.new()
	title.text = "ASH LAB  |  KAGARI R34" if bundled_d_on_start else "ASH LAB  |  KAGARI A/B"
	title.add_theme_font_size_override("font_size", 20)
	box.add_child(title)
	status = Label.new()
	status.custom_minimum_size.x = 280
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(status)
	var load_row := HBoxContainer.new()
	box.add_child(load_row)
	_button(load_row, "Open V1", _open_slot.bind(1))
	_button(load_row, "Open V2", _open_slot.bind(2))
	_button(load_row, "Reset", _reset_actor)
	var compare_row := HBoxContainer.new()
	box.add_child(compare_row)
	_button(compare_row, "Compare", _set_mode.bind(0))
	_button(compare_row, "V1 only", _set_mode.bind(1))
	_button(compare_row, "V2 only", _set_mode.bind(2))
	if bundled_d_on_start:
		var d_row := HBoxContainer.new()
		box.add_child(d_row)
		_button(d_row, "R34 only", _set_mode.bind(D_MODE))
		_button(d_row, "V2 / R34", _set_mode.bind(D_COMPARE))
		_button(d_row, "Motion studio", _open_studio)
		_button(box, "R34 Motion v1.0  /  9 attacks", _open_motion_review)
	stats = Label.new()
	box.add_child(stats)
	choices = OptionButton.new()
	choices.custom_minimum_size.x = 280
	choices.item_selected.connect(_select_clip)
	box.add_child(choices)
	var quick_grid := GridContainer.new()
	quick_grid.columns = 3
	box.add_child(quick_grid)
	for label in QUICK:
		var clip: String = QUICK[label]
		var b := _button(quick_grid, str(label), _quick_clip.bind(clip))
		clip_buttons.append(b)
	var play_row := HBoxContainer.new()
	box.add_child(play_row)
	pause_button = _button(play_row, "Pause", _toggle_pause)
	_button(play_row, "Free move", _free_move)
	var speed_label := Label.new()
	speed_label.text = "Animation speed"
	box.add_child(speed_label)
	speed_slider = HSlider.new()
	speed_slider.min_value = 0.25
	speed_slider.max_value = 2.0
	speed_slider.step = 0.05
	speed_slider.value = 1.0
	speed_slider.value_changed.connect(func(value: float):
		_set_speed(0.0 if paused else value))
	box.add_child(speed_slider)
	var views := HBoxContainer.new()
	box.add_child(views)
	_button(views, "Full", _set_view.bind(3.8, 0.92, 16.0))
	_button(views, "Face", _set_view.bind(1.05, 1.56, 8.0))
	_button(views, "Iso", _set_view.bind(5.8, 0.75, 52.0))
	if bundled_d_on_start:
		_button(views, "-90°", _show_profile.bind(-90.0))
		_button(views, "+90°", _show_profile.bind(90.0))
		shadow_button = _button(box, "Shadows: Off", _toggle_shadows)
	motion = Label.new()
	motion.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	motion.custom_minimum_size.x = 280
	box.add_child(motion)
	var help := Label.new()
	help.text = "WASD / arrows: move   Shift: sprint\nSpace: jump   R: roll   F: attack\nLeft drag: orbit   Wheel: zoom"
	if bundled_d_on_start:
		help.text += "\n1–8: motion previews (8: bow)"
	box.add_child(help)
	picker = FileDialog.new()
	picker.access = FileDialog.ACCESS_FILESYSTEM
	picker.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	picker.add_filter("*.glb", "glTF binary")
	picker.file_selected.connect(func(path: String): _load_asset(path, load_slot))
	layer.add_child(picker)
	_set_controls(false)

func _open_motion_review() -> void:
	get_tree().change_scene_to_file("res://r34_motion.tscn")

func _open_studio() -> void:
	get_tree().change_scene_to_file("res://kagari_motion_studio.tscn")

func _toggle_shadows() -> void:
	key_light.shadow_enabled = not key_light.shadow_enabled
	shadow_button.text = "Shadows: On" if key_light.shadow_enabled else "Shadows: Off"

func _button(parent: Control, label: String, callback: Callable) -> Button:
	var button := Button.new()
	button.text = label
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(callback)
	parent.add_child(button)
	return button

func _set_controls(enabled: bool) -> void:
	choices.disabled = not enabled
	pause_button.disabled = not enabled
	for button in clip_buttons:
		button.disabled = not enabled

func _open_slot(version: int) -> void:
	load_slot = version
	picker.title = "Select Kagari V%d GLB" % version
	picker.popup_centered_ratio(0.8)

func _load_asset(path: String, version: int = 2) -> void:
	# Validate independently; failed imports cannot replace a working slot.
	if version == D_MODE and not Bundle.matches_glb(path):
		_refresh_status("Rejected Kagari R34: unexpected model checksum.")
		return
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		_refresh_status("Unable to load V%d: %s" % [version, path.get_file()])
		return
	var candidate := doc.generate_scene(state)
	if candidate == null:
		_refresh_status("V%d scene generation failed." % version)
		return
	var candidate_player := _find(candidate, "AnimationPlayer") as AnimationPlayer
	var skeleton := _find(candidate, "Skeleton3D") as Skeleton3D
	if candidate_player == null or skeleton == null:
		candidate.free()
		_refresh_status("V%d lacks AnimationPlayer or skeleton." % version)
		return
	var next_clips: Dictionary = {}
	for clip in candidate_player.get_animation_list():
		var key := String(clip).get_slice("_Armature", 0)
		if not next_clips.has(key):
			next_clips[key] = String(clip)
	var next_materials: Dictionary = {}
	var next_triangles := _mesh_stats(candidate, next_materials)
	var expected_triangles := 29475 if version == 1 else 39643
	var expected_materials: Array = V1_MATERIALS if version == 1 else V2_MATERIALS
	var missing: Array[String] = []
	for material_name in expected_materials:
		if not next_materials.has(material_name):
			missing.append(material_name)
	if version == D_MODE:
		var valid := skeleton.get_bone_count() == 65 and next_clips.size() == 53 and next_clips.has("Idle_Loop")
		for key in D_KEYS:
			valid = valid and next_clips.has(key)
		if not valid:
			candidate.free()
			_refresh_status("Rejected Kagari R34: expected 65 bones and all 53 clips.")
			return
	elif skeleton.get_bone_count() != 65 or next_clips.size() != 45 or not next_clips.has("Idle_Loop") or next_triangles != expected_triangles or next_materials.size() != expected_materials.size() or not missing.is_empty():
		candidate.free()
		_refresh_status("Rejected V%d: %d tris / %d mats; expected %d / %d and 65 bones / 45 clips." % [version, next_triangles, next_materials.size(), expected_triangles, expected_materials.size()])
		return
	var checksum := FileAccess.get_sha256(path)
	var note := "Contract matched; SHA unverified"
	if version == D_MODE:
		note = "Verified R34 · " + Bundle.GLB_HASH.left(8)
	elif version == 2:
		if checksum == ORIGINAL_SHA:
			note = "Original verified V2"
		elif checksum == REBUILD_SHA:
			note = "Verified V2 rebuild"
	else:
		var receipt_path := path.get_basename() + ".provenance.json"
		if FileAccess.file_exists(receipt_path):
			var receipt = JSON.parse_string(FileAccess.get_file_as_string(receipt_path))
			if receipt is Dictionary and receipt.get("source_commit") == V1_REF and str(receipt.get("sha256", "")).to_lower() == checksum.to_lower():
				note = "Pinned-source rebuild (local receipt)"
	if slots.has(version):
		var old_model: Node3D = slots[version]["model"]
		actor.remove_child(old_model)
		old_model.queue_free()
	actor.add_child(candidate)
	slots[version] = {
		"model": candidate, "player": candidate_player, "clips": next_clips,
		"materials": next_materials, "triangles": next_triangles,
		"bones": skeleton.get_bone_count(), "note": note, "path": path,
	}
	if _visible_slots().is_empty() and version != D_MODE:
		view_mode = version
	_refresh_primary()
	_refresh_status()
	_reset_actor()

func _visible_slots() -> Array[int]:
	var wanted := [1, 2] if view_mode == 0 else [2, 3] if view_mode == D_COMPARE else [view_mode]
	var visible: Array[int] = []
	for version in wanted:
		if slots.has(version):
			visible.append(version)
	return visible

func _refresh_primary() -> void:
	var visible := _visible_slots()
	if visible.is_empty():
		return
	for version in slots:
		var mixer: AnimationPlayer = slots[version]["player"]
		mixer.active = version in visible
	var data: Dictionary = slots[visible.back()]
	model = data["model"]
	player = data["player"]
	clips = data["clips"]
	bone_count = data["bones"]
	triangles = data["triangles"]
	materials = data["materials"]
	clip_names.clear()
	for key in clips:
		if visible.size() == 2 and not slots[visible.front()]["clips"].has(key):
			continue
		clip_names.append(str(key))
	clip_names.sort()
	choices.clear()
	for key in clip_names:
		choices.add_item(key)
	_set_controls(true)

func _refresh_status(error: String = "") -> void:
	var lines: PackedStringArray = []
	for version in ([1, 2, 3] if bundled_d_on_start else [1, 2]):
		var side: String = ["V1 / 378a099", "V2 / b3cd801", "Kagari R34"][version - 1]
		if slots.has(version):
			lines.append(side + ": " + str(slots[version]["note"]))
		else:
			lines.append(side + ": not loaded")
	if not error.is_empty():
		lines.append(error)
	status.text = "\n".join(lines)

func _set_mode(mode: int) -> void:
	if mode == D_COMPARE and (not slots.has(2) or not slots.has(3)):
		_refresh_status("Use Open V2 to add the old model to the comparison.")
		return
	var before := view_mode
	view_mode = mode
	if _visible_slots().is_empty():
		view_mode = before
		_refresh_status("This view needs a model. Open V1 or V2 first.")
		return
	_refresh_primary()
	_refresh_status()
	_reset_actor()
	_update_camera()

func _set_speed(value: float) -> void:
	for data in slots.values():
		var animation_player: AnimationPlayer = data["player"]
		animation_player.speed_scale = value

func _find(node: Node, kind: String) -> Node:
	if node.is_class(kind):
		return node
	for child in node.get_children():
		var found := _find(child, kind)
		if found != null:
			return found
	return null

func _mesh_stats(node: Node, found_materials: Dictionary) -> int:
	var count: int = 0
	if node is MeshInstance3D and node.mesh != null:
		count += int(node.mesh.get_faces().size() / 3.0)
		for index in node.mesh.get_surface_count():
			var mat: Material = node.mesh.surface_get_material(index)
			if mat != null:
				found_materials[mat.resource_name if not mat.resource_name.is_empty() else str(mat.get_instance_id())] = true
	for child in node.get_children():
		count += _mesh_stats(child, found_materials)
	return count

func _reset_actor() -> void:
	actor.position = Vector3.ZERO
	actor.rotation = Vector3.ZERO
	vertical_speed = 0.0
	airborne = false
	landing_time = 0.0
	action_time = 0.0
	_free_move()

func _free_move() -> void:
	preview = false
	paused = false
	pause_button.text = "Pause"
	if player != null:
		_set_speed(speed_slider.value)
		_play("Idle_Loop", true, true)

func _play(key: String, loop: bool, restart: bool = false) -> bool:
	if player == null or not clips.has(key):
		return false
	if active_clip == key and not restart and player.is_playing():
		return true
	for version in _visible_slots():
		var data: Dictionary = slots[version]
		if not data["clips"].has(key):
			continue
		var animation_player: AnimationPlayer = data["player"]
		var name_in_player: String = data["clips"][key]
		var animation := animation_player.get_animation(name_in_player)
		# In-memory playback only. Never export or modify authored keys.
		animation.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
		if restart and active_clip == key:
			animation_player.stop()
		animation_player.play(name_in_player, 0.12)
		# Both players start on the same frame when a comparison clip is selected.
		animation_player.advance(0.0)
	active_clip = key
	var index := clip_names.find(key)
	if index >= 0:
		choices.select(index)
	return true

func _select_clip(index: int) -> void:
	if index >= 0 and index < clip_names.size():
		_quick_clip(clip_names[index])

func _quick_clip(key: String) -> void:
	if player == null or not clips.has(key):
		motion.text = "Clip unavailable: " + key
		return
	preview = true
	paused = false
	pause_button.text = "Pause"
	_set_speed(speed_slider.value)
	actor.position.y = 0.0
	airborne = false
	vertical_speed = 0.0
	action_time = 0.0
	landing_time = 0.0
	_play(key, true, true)

func _toggle_pause() -> void:
	if player == null:
		return
	paused = not paused
	_set_speed(0.0 if paused else speed_slider.value)
	pause_button.text = "Resume" if paused else "Pause"

func _show_profile(side: float) -> void:
	profile_view = true
	yaw = rad_to_deg(actor.rotation.y) + side
	pitch = 0.0
	focus_height = 0.86
	distance = 2.12
	_update_camera()

func _set_view(new_distance: float, height: float, angle: float) -> void:
	profile_view = false
	distance = new_distance
	focus_height = height
	pitch = angle
	_update_camera()

func _update_camera() -> void:
	var target := actor.position + Vector3.UP * focus_height
	var p := deg_to_rad(pitch)
	var y := deg_to_rad(yaw)
	var offset := Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * distance
	var visible := _visible_slots()
	var compare := visible.size() == 2
	var right := Vector3(cos(y), 0.0, -sin(y))
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL if compare or profile_view else Camera3D.PROJECTION_PERSPECTIVE
	var aspect := get_viewport().get_visible_rect().size.aspect()
	var frame_width := 0.0
	if compare:
		camera.keep_aspect = Camera3D.KEEP_HEIGHT
		camera.size = distance * 0.83
		frame_width = camera.size * aspect
		# Shift the view right of the control panel; both actors share the same
		# orthographic viewing direction, scale, lighting and world orientation.
		target -= right * frame_width * 0.13
	elif profile_view:
		camera.keep_aspect = Camera3D.KEEP_HEIGHT
		camera.size = distance
		target -= right * camera.size * aspect * 0.13
	camera.position = target + offset
	camera.look_at(target)
	for version in slots:
		var node: Node3D = slots[version]["model"]
		node.visible = version in visible
		var horizontal := frame_width * (-0.17 if version == visible.front() else 0.17) if compare else 0.0
		node.position = actor.global_transform.basis.inverse() * (right * horizontal)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			dragging = event.pressed
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_UP:
			distance = clampf(distance * 0.9, 0.7, 10.0)
		elif event.pressed and event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distance = clampf(distance / 0.9, 0.7, 10.0)
	elif event is InputEventMouseMotion and dragging:
		yaw -= event.relative.x * 0.4
		pitch = clampf(pitch + event.relative.y * 0.3, -10.0, 75.0)
	elif event is InputEventKey and event.pressed and not event.echo and player != null:
		if event.physical_keycode == KEY_SPACE:
			_start_jump()
		elif event.physical_keycode == KEY_R:
			_start_action("Roll")
		elif event.physical_keycode == KEY_F:
			_start_action("Sword_Attack")
		elif bundled_d_on_start and view_mode == D_MODE and event.physical_keycode in range(KEY_1, KEY_8 + 1):
			_quick_clip(D_KEYS[event.physical_keycode - KEY_1])

func _start_jump() -> void:
	if airborne or action_time > 0.0 or paused:
		return
	preview = false
	airborne = true
	vertical_speed = 4.0
	landing_time = 0.0
	_play("Jump_Start", false, true)

func _start_action(key: String) -> void:
	if airborne or action_time > 0.0 or paused or not clips.has(key):
		return
	preview = false
	_play(key, false, true)
	action_time = player.get_animation(clips[key]).length / speed_slider.value

func _physics_process(delta: float) -> void:
	if player == null or picker.visible or paused:
		return
	var x := float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT))
	var z := float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP))
	var direction := Vector3(x, 0, z).normalized().rotated(Vector3.UP, deg_to_rad(yaw))
	var moving := direction.length_squared() > 0.0
	var sprint := Input.is_physical_key_pressed(KEY_SHIFT)
	if moving:
		preview = false
	if preview:
		return
	if action_time > 0.0:
		action_time = maxf(0.0, action_time - delta)
		return
	if moving:
		actor.position += direction * (4.0 if sprint else 2.0) * delta
		actor.rotation.y = lerp_angle(actor.rotation.y, atan2(direction.x, direction.z), minf(1.0, delta * 12.0))
		actor.position.x = clampf(actor.position.x, -17.0, 17.0)
		actor.position.z = clampf(actor.position.z, -17.0, 17.0)
	if airborne:
		vertical_speed -= 10.0 * delta
		actor.position.y += vertical_speed * delta
		if actor.position.y <= 0.0:
			actor.position.y = 0.0
			airborne = false
			vertical_speed = 0.0
			_play("Jump_Land", false, true)
			landing_time = 0.22
		elif vertical_speed <= 1.0:
			_play("Jump_Loop", true)
		return
	if landing_time > 0.0:
		landing_time = maxf(0.0, landing_time - delta)
		return
	_play("Sprint_Loop" if sprint and moving else "Jog_Fwd_Loop" if moving else "Idle_Loop", true)

func _process(delta: float) -> void:
	_update_camera()
	fps_tick += delta
	if player != null and fps_tick >= 0.25:
		fps_tick = 0.0
		var rows: PackedStringArray = ["%d FPS (whole viewer)" % Engine.get_frames_per_second()]
		for version in _visible_slots():
			var data: Dictionary = slots[version]
			var tag := "R34" if version == D_MODE else "V%d" % version
			rows.append("%s: %d tris | %d mats | %d bones / %d clips" % [tag, data["triangles"], data["materials"].size(), data["bones"], data["clips"].size()])
		stats.text = "\n".join(rows)
		motion.text = "%s  |  %s%s" % [active_clip, "Clip preview" if preview else "Free move", " (paused)" if paused else ""]

func _verify_sandbox() -> void:
	var passed := slots.size() == 1 and slots.has(D_MODE) and clips.size() == 53 and active_clip == "Idle_Loop"
	for key in D_KEYS:
		_quick_clip(key)
		passed = passed and active_clip == key and player.is_playing()
	_toggle_pause()
	passed = passed and paused and is_zero_approx(player.speed_scale)
	_toggle_pause()
	speed_slider.value = 0.65
	passed = passed and is_equal_approx(player.speed_scale, 0.65)
	_set_view(1.05, 1.56, 8.0)
	passed = passed and is_equal_approx(distance, 1.05)
	_reset_actor()
	_start_jump()
	passed = passed and airborne and active_clip == "Jump_Start"
	_reset_actor()
	_start_action("Roll")
	passed = passed and active_clip == "Roll"
	_reset_actor()
	_start_action("Sword_Attack")
	passed = passed and active_clip == "Sword_Attack"
	passed = passed and not key_light.shadow_enabled
	shadow_button.pressed.emit()
	passed = passed and key_light.shadow_enabled
	shadow_button.pressed.emit()
	passed = passed and not key_light.shadow_enabled
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--verify-v2="):
			_load_asset(arg.trim_prefix("--verify-v2="), 2)
			passed = passed and slots.has(2) and _visible_slots() == [D_MODE] and not slots.get(2, {}).get("player", player).active
			_set_mode(D_COMPARE)
			passed = passed and _visible_slots() == [2, D_MODE] and clip_names.size() == 45
			_set_mode(D_MODE)
			passed = passed and clips.size() == 53 and clip_names.size() == 53 and not slots.get(2, {}).get("player", player).active
			print("KAGARI_D_COMPARE_TEST ", "V2 + D; 45 shared clips" if passed else "FAIL")
	if not passed:
		push_error("Kagari R34 sandbox verification failed")
		get_tree().quit(1)
		return
	print("KAGARI_D_SANDBOX_OK 53 clips; quick-clip, pause, speed, camera, jump, roll, slash, shadows")
	if "--bench-sandbox" in OS.get_cmdline_user_args():
		await _bench_sandbox()
	get_tree().quit()

func _bench_sandbox() -> void:
	if DisplayServer.get_name().to_lower() == "headless":
		push_error("FPS test requires graphical backend")
		return
	_set_view(3.8, 0.92, 16.0)
	_quick_clip("Sprint_Loop")
	for shadow in [true, false, false, true]:
		key_light.shadow_enabled = shadow
		for i in range(12):
			await RenderingServer.frame_post_draw
		var durations: Array[float] = []
		var last := Time.get_ticks_usec()
		for i in range(36):
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			durations.append(float(now - last) / 1000.)
			last = now
		durations.sort()
		print("KAGARI_D_FRAME_MS ", JSON.stringify({"shadows":shadow, "p50":durations[18], "p95":durations[34], "viewport":str(get_viewport().size)}))
