extends Node3D
## Local-only interactive asset viewer. Does not edit source meshes or the game.
const ORIGINAL_SHA := "fb0d4d901ceb27d4a52f211f1f4746235b4baedb841f21efc7e7e7766a9b2bc4"
const REBUILD_SHA := "c18967b22448582d8ae4e778b65d90d69e00cbf5c58c3e7b30d390ea782dceb2"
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

func _ready() -> void:
	_build_stage()
	_build_ui()
	var root := ProjectSettings.globalize_path("res://").path_join("..").simplify_path()
	var path := root.path_join("output/kagari_v2/kagari_v2.glb").simplify_path()
	if FileAccess.file_exists(path):
		_load_asset(path)
		if model != null:
			return
	else:
		status.text = "Frozen V2 GLB not found. Old Goal V1 is not loaded."
	motion.text = "Open original V2 GLB, or run .\\scripts\\kagari\\build_kagari_v2.ps1"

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
	sun.rotation_degrees = Vector3(-48, -35, 0)
	sun.light_energy = 1.35
	sun.shadow_enabled = true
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
	title.text = "ASH LAB  |  KAGARI V2"
	title.add_theme_font_size_override("font_size", 20)
	box.add_child(title)
	status = Label.new()
	status.custom_minimum_size.x = 280
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(status)
	var load_row := HBoxContainer.new()
	box.add_child(load_row)
	_button(load_row, "Open GLB", func(): picker.popup_centered_ratio(0.8))
	_button(load_row, "Reset", _reset_actor)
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
		if player != null:
			player.speed_scale = 0.0 if paused else value)
	box.add_child(speed_slider)
	var views := HBoxContainer.new()
	box.add_child(views)
	_button(views, "Full", _set_view.bind(3.8, 0.92, 16.0))
	_button(views, "Face", _set_view.bind(1.05, 1.56, 8.0))
	_button(views, "Iso", _set_view.bind(5.8, 0.75, 52.0))
	motion = Label.new()
	motion.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	motion.custom_minimum_size.x = 280
	box.add_child(motion)
	var help := Label.new()
	help.text = "WASD / arrows: move   Shift: sprint\nSpace: jump   R: roll   F: attack\nLeft drag: orbit   Wheel: zoom"
	box.add_child(help)
	picker = FileDialog.new()
	picker.access = FileDialog.ACCESS_FILESYSTEM
	picker.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	picker.add_filter("*.glb", "glTF binary")
	picker.file_selected.connect(_load_asset)
	layer.add_child(picker)
	_set_controls(false)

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

func _load_asset(path: String) -> void:
	# Load into a temporary scene first; a failed import must not discard a working model.
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		status.text = "Unable to load GLB: " + path.get_file()
		return
	var candidate := doc.generate_scene(state)
	if candidate == null:
		status.text = "GLB scene generation failed."
		return
	var candidate_player := _find(candidate, "AnimationPlayer") as AnimationPlayer
	var skeleton := _find(candidate, "Skeleton3D") as Skeleton3D
	if candidate_player == null or skeleton == null:
		candidate.free()
		status.text = "GLB has no AnimationPlayer or skeleton."
		return
	var next_clips: Dictionary = {}
	for clip in candidate_player.get_animation_list():
		var key := String(clip).get_slice("_Armature", 0)
		if not next_clips.has(key):
			next_clips[key] = String(clip)
	var next_materials: Dictionary = {}
	var next_triangles := _mesh_stats(candidate, next_materials)
	var checksum := FileAccess.get_sha256(path)
	var missing: Array[String] = []
	for material_name in V2_MATERIALS:
		if not next_materials.has(material_name):
			missing.append(material_name)
	if skeleton.get_bone_count() != 65 or next_clips.size() != 45 or not next_clips.has("Idle_Loop") or next_triangles != 39643 or next_materials.size() != 18 or not missing.is_empty():
		status.text = "Rejected: not frozen V2. Found %d tris / %d mats / %d bones / %d clips. Expected 39643 / 18 / 65 / 45." % [next_triangles, next_materials.size(), skeleton.get_bone_count(), next_clips.size()]
		candidate.free()
		return
	if model != null:
		actor.remove_child(model)
		model.queue_free()
	model = candidate
	actor.add_child(model)
	player = candidate_player
	bone_count = skeleton.get_bone_count()
	clips = next_clips
	clip_names.clear()
	for key in clips:
		clip_names.append(str(key))
	clip_names.sort()
	choices.clear()
	for key in clip_names:
		choices.add_item(key)
	materials = next_materials
	triangles = next_triangles
	if checksum == ORIGINAL_SHA:
		source_note = "Original verified V2"
	elif checksum == REBUILD_SHA:
		source_note = "Verified V2 rebuild"
	else:
		source_note = "V2 contract matched; checksum unverified"
	status.text = source_note + "\n" + path.get_file()
	_set_controls(true)
	_reset_actor()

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
		player.speed_scale = speed_slider.value
		_play("Idle_Loop", true, true)

func _play(key: String, loop: bool, restart: bool = false) -> bool:
	if player == null or not clips.has(key):
		return false
	if active_clip == key and not restart and player.is_playing():
		return true
	var name_in_player: String = clips[key]
	var animation := player.get_animation(name_in_player)
	# Preview-only override; never writes the GLB or changes authored keys.
	animation.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
	if restart and active_clip == key:
		player.stop()
	player.play(name_in_player, 0.12)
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
	player.speed_scale = speed_slider.value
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
	player.speed_scale = 0.0 if paused else speed_slider.value
	pause_button.text = "Resume" if paused else "Pause"

func _set_view(new_distance: float, height: float, angle: float) -> void:
	distance = new_distance
	focus_height = height
	pitch = angle
	_update_camera()

func _update_camera() -> void:
	var target := actor.position + Vector3.UP * focus_height
	var p := deg_to_rad(pitch)
	var y := deg_to_rad(yaw)
	var offset := Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * distance
	camera.position = target + offset
	camera.look_at(target)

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

func _process(_delta: float) -> void:
	_update_camera()
	if player != null:
		stats.text = "%d FPS | %d tris | %d mats\n%d bones | %d clips" % [Engine.get_frames_per_second(), triangles, materials.size(), bone_count, clips.size()]
		motion.text = "%s  |  %s%s" % [active_clip, "Clip preview" if preview else "Free move", " (paused)" if paused else ""]
