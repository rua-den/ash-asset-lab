extends Node3D
# Loads the exported GLB at runtime, plays clips, measures frame time, saves screenshots, prints a JSON line.
var glb := ""
var out := ""
var frames := 0
var times: Array = []
var anim: AnimationPlayer
var clips: Array = []
var shot_names := ["idle", "sword", "roll"]
var shot_clips := ["Idle_Loop", "Sword_Attack", "Roll"]
var stage := 0

func _ready():
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--glb="): glb = a.substr(6)
		if a.begins_with("--out="): out = a.substr(6)
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	var err := doc.append_from_file(glb, st)
	if err != OK:
		print("GODOT_RESULT ", JSON.stringify({"load_error": err})); get_tree().quit(1); return
	var root = doc.generate_scene(st)
	add_child(root)
	anim = _find(root, "AnimationPlayer")
	if anim: clips = Array(anim.get_animation_list())
	var cam := Camera3D.new(); add_child(cam)
	cam.position = Vector3(0, 1.0, 3.6); cam.look_at(Vector3(0, 0.9, 0)); cam.current = true
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-40, -30, 0); sun.light_energy = 1.4; add_child(sun)
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.1, 0.1, 0.12)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(0.4, 0.4, 0.45)
	env.environment = e; add_child(env)
	var mats := {}
	_collect(root, mats)
	print("GODOT_INFO ", JSON.stringify({"clips": clips.size(), "materials": mats.size(), "mat_names": mats.keys(),
		"textured": mats.values().filter(func(m): return m).size()}))
	_play(0)

func _find(n: Node, cls: String):
	if n.get_class() == cls: return n
	for c in n.get_children():
		var r = _find(c, cls)
		if r: return r
	return null

func _collect(n: Node, mats: Dictionary):
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m = n.mesh.surface_get_material(i)
			if m is BaseMaterial3D:
				mats[m.resource_name] = m.albedo_texture != null
	for c in n.get_children(): _collect(c, mats)

func _play(i: int):
	var nm: String = shot_clips[i]
	var found := ""
	for c in clips:
		if str(c).ends_with(nm): found = c
	if anim and found != "":
		anim.play(found); anim.seek(0.38 * anim.get_animation(found).length, true)
	frames = 0

func _process(dt):
	frames += 1
	if frames > 20: times.append(dt)
	if frames == 90:
		get_viewport().get_texture().get_image().save_png(out + "godot_" + shot_names[stage] + ".png")
	if frames >= 240:
		stage += 1
		if stage >= shot_clips.size():
			times.sort()
			var avg := 0.0
			for t in times: avg += t
			avg /= max(1, times.size())
			print("GODOT_RESULT ", JSON.stringify({"frames_sampled": times.size(), "avg_ms": avg * 1000.0,
				"p95_ms": times[int(times.size() * 0.95)] * 1000.0, "avg_fps": 1.0 / avg,
				"adapter": RenderingServer.get_video_adapter_name(), "godot": Engine.get_version_info()["string"]}))
			get_tree().quit()
		else:
			_play(stage)
