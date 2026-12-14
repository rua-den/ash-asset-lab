extends Node3D
## Exercise the exported GLB directly and capture rendered frames from Godot.
const EXPECTED_CLIPS := 45
const EXPECTED_JOINTS := 65
const EXPECTED_MATERIALS := {
	"K_Brass": [], "K_Charcoal": ["normal", "roughness"], "K_Hair": ["albedo"],
	"K_Bodice": ["normal", "roughness"], "K_BootLeather": ["albedo", "normal", "roughness"],
	"K_BootSole": ["normal"], "K_Ivory": ["albedo", "normal", "roughness"],
	"K_Leather": ["normal", "roughness"], "K_Thread": ["normal"],
	"K_Wine": ["albedo", "normal", "roughness"], "K_WineDark": ["normal"], "MI_Eyes": ["albedo"],
	"MI_Hair_2": [], "MI_Superhero_Female": ["albedo", "normal"],
}
const V2_SCAN_MATERIALS := [
	"K_Bodice", "K_BodiceSide", "K_BodiceCenter", "K_BootLeather", "K_BootPanel",
	"K_BootSole", "K_Charcoal", "K_Ivory", "K_Leather", "K_LinenEdge", "K_Thread",
	"K_Wine", "K_WineDark",
]
const WARMUP_FRAMES := 24
const MEASURE_FRAMES := 72
const BENCHMARK_CLIPS := ["Idle_Loop", "Jog_Fwd_Loop", "Crouch_Fwd_Loop"]
const SHOTS := {
	"idle": ["Idle_Loop", 0.0],
	"jog": ["Jog_Fwd_Loop", 0.35],
	"sprint": ["Sprint_Loop", 0.55],
	"crouch": ["Crouch_Fwd_Loop", 0.55],
	"sit": ["Sitting_Exit", 0.60],
	"roll": ["Roll", 0.45],
	"sword": ["Sword_Attack", 0.38],
	"swim": ["Swim_Fwd_Loop", 0.875],
	"gameplay": ["Idle_Loop", 0.25],
}
const VIDEO_FPS := 24
const VIDEO_CLIPS := ["Idle_Loop", "Jog_Fwd_Loop", "Crouch_Fwd_Loop", "Roll", "Sword_Attack"]

var anim: AnimationPlayer
var camera: Camera3D
var clips := {}
var out := ""
var glb := ""
var make_video := false
var video_frames := 0
var scan_profile := false
var face_profile := false
var shots := SHOTS.duplicate()


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--glb="):
			glb = arg.substr(6)
		elif arg.begins_with("--out="):
			out = arg.substr(6)
		elif arg == "--video-frames":
			make_video = true
		elif arg in ["--profile=v2", "--profile=v3"]:
			scan_profile = true
			face_profile = arg == "--profile=v3"
	if face_profile:
		shots.merge({"skill": ["Spell_Simple_Shoot", .44],
			"hit": ["Hit_Head", .52], "death": ["Death01", .72]})
	if out.is_empty() or DirAccess.make_dir_recursive_absolute(out) != OK:
		_fail("provide a writable --out directory")
		return

	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_file(glb, state)
	if err != OK:
		_fail("GLB load error %s" % err)
		return
	var root := doc.generate_scene(state)
	if root == null:
		_fail("GLB scene generation failed")
		return
	add_child(root)
	anim = _find(root, "AnimationPlayer") as AnimationPlayer
	var skeleton := _find(root, "Skeleton3D") as Skeleton3D
	if anim == null or skeleton == null or skeleton.get_bone_count() != EXPECTED_JOINTS:
		_fail("animation player or 65-joint skeleton missing")
		return
	for name in anim.get_animation_list():
		var key: String = name
		# Blender 4.3 appended the armature name to actions in historical exports.
		key = key.get_slice("_Armature", 0)
		var animation := anim.get_animation(name)
		if clips.has(key) or animation.get_track_count() == 0 or animation.length <= 0:
			_fail("duplicate or empty clip %s" % name)
			return
		clips[key] = name
	if clips.size() != EXPECTED_CLIPS:
		_fail("expected %s clips, got %s" % [EXPECTED_CLIPS, clips.size()])
		return
	for shot in shots.values():
		if not clips.has(shot[0]):
			_fail("required clip missing: %s" % shot[0])
			return

	var materials := {}
	_collect_materials(root, materials)
	var expected := EXPECTED_MATERIALS.duplicate()
	if scan_profile:
		for name in V2_SCAN_MATERIALS:
			expected[name] = ["albedo", "normal", "roughness"]
		expected["K_Brass"] = ["albedo", "normal", "roughness", "metallic"]
	if face_profile:
		expected.erase("K_Hair")
		expected.erase("MI_Eyes")
		expected.erase("MI_Hair_2")
		expected["K_HairV3"] = ["albedo"]
		expected["K_FaceV3"] = ["albedo", "normal", "roughness"]
		expected["K_EyesV3"] = ["albedo"]
		expected["K_BrowsV3"] = []
	if materials.size() != expected.size():
		_fail("unexpected material count: %s" % materials.size())
		return
	for material in expected:
		if not materials.has(material):
			_fail("material missing: %s" % material)
			return
		for slot in expected[material]:
			if materials[material][slot].is_empty():
				_fail("texture missing: %s/%s" % [material, slot])
				return
		for size in materials[material].values():
			if not size.is_empty() and (size.min() < 1 or size.max() > 2048):
				_fail("texture outside size budget: %s" % material)
				return
	print("GODOT_INFO ", JSON.stringify({
		"clips": clips.keys(), "joints": skeleton.get_bone_count(), "materials": materials,
		"glb_sha256": FileAccess.get_sha256(glb),
	}))
	_setup_scene()
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if DisplayServer.get_name() == "headless" or DisplayServer.window_get_vsync_mode() != DisplayServer.VSYNC_DISABLED:
		_fail("a real rendering viewport with disabled VSync is required")
		return
	await _measure_and_capture()


func _fail(message: String) -> void:
	printerr("GODOT_FAILURE ", message)
	get_tree().quit(1)


func _find(node: Node, class_name_to_find: String) -> Node:
	if node.is_class(class_name_to_find):
		return node
	for child in node.get_children():
		var result := _find(child, class_name_to_find)
		if result != null:
			return result
	return null


func _collect_materials(node: Node, materials: Dictionary) -> void:
	if node is MeshInstance3D and node.mesh:
		for index in node.mesh.get_surface_count():
			var material: Material = node.mesh.surface_get_material(index)
			if material is BaseMaterial3D:
				materials[material.resource_name] = {
					"albedo": _texture_size(material.albedo_texture),
					"normal": _texture_size(material.normal_texture),
					"roughness": _texture_size(material.roughness_texture),
					"metallic": _texture_size(material.metallic_texture),
				}
	for child in node.get_children():
		_collect_materials(child, materials)


func _texture_size(texture: Texture2D) -> Array:
	return [texture.get_width(), texture.get_height()] if texture else []


func _setup_scene() -> void:
	camera = Camera3D.new()
	add_child(camera)
	camera.position = Vector3(1.35, 1.27, 2.45)
	camera.look_at(Vector3(0, 0.9, 0))
	camera.fov = 52.0
	camera.current = true
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, -30, 0)
	sun.light_energy = 1.35
	add_child(sun)
	var world := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.14, 0.15, 0.18)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.57, 0.60, 0.65)
	world.environment = environment
	add_child(world)


func _save_frame(filename: String) -> bool:
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	return image != null and not image.is_empty() and image.save_png(out.path_join(filename)) == OK


func _measure_and_capture() -> void:
	var times: Array[float] = []
	for key in BENCHMARK_CLIPS:
		anim.play(clips[key])
		anim.seek(0.0, true)
		for frame in WARMUP_FRAMES:
			await RenderingServer.frame_post_draw
		var start := Time.get_ticks_usec()
		for frame in MEASURE_FRAMES:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			times.append((now - start) / 1000.0)
			start = now
	for shot in shots:
		var spec: Array = shots[shot]
		if shot == "gameplay":
			_gameplay_camera()
		_pose(spec[0], spec[1])
		if not await _save_frame("godot_%s.png" % shot):
			_fail("screenshot failed: %s" % shot)
			return
	if make_video and not await _capture_video_frames():
		_fail("video frame capture failed")
		return
	times.sort()
	var mean: float = times.reduce(func(sum, ms): return sum + ms, 0.0) / times.size()
	print("GODOT_RESULT ", JSON.stringify({
		"frames_sampled": times.size(), "p50_ms": times[ceili(times.size() * 0.50) - 1],
		"p95_ms": times[ceili(times.size() * 0.95) - 1], "avg_ms": mean, "avg_fps": 1000.0 / mean,
		"benchmark_clips": BENCHMARK_CLIPS, "vsync": DisplayServer.window_get_vsync_mode(),
		"adapter": RenderingServer.get_video_adapter_name(), "godot": Engine.get_version_info()["string"],
		"renderer": RenderingServer.get_current_rendering_method(), "video_frames": video_frames,
		"viewport": [get_viewport().size.x, get_viewport().size.y],
	}))
	get_tree().quit()


func _pose(key: String, percent: float) -> void:
	var name: String = clips[key]
	anim.play(name)
	anim.pause()
	anim.seek(anim.get_animation(name).length * percent, true)


func _gameplay_camera() -> void:
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 5.0
	camera.position = Vector3(5, 6, 7)
	camera.look_at(Vector3(0, 0.85, 0))


func _capture_video_frames() -> bool:
	if DirAccess.dir_exists_absolute(out.path_join("video")) or DirAccess.make_dir_absolute(out.path_join("video")) != OK:
		return false
	for key in VIDEO_CLIPS:
		var duration := anim.get_animation(clips[key]).length
		var count := maxi(2, ceili(duration * VIDEO_FPS))
		for frame in count:
			_pose(key, frame / float(count))
			if not await _save_frame("video/%05d.png" % video_frames):
				return false
			video_frames += 1
	return true
