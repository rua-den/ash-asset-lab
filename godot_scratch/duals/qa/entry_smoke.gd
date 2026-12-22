extends SceneTree
const SCENE := preload("res://duals/dual_view.tscn")
var scene: Node3D
var checks := 0
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	scene = SCENE.instantiate()
	root.add_child(scene)
	current_scene = scene
	await process_frame
	await process_frame
	_expect(bool(scene.get("accepted")), "loaded authentic stage via review scene")
	_expect(bool(scene.get("running")), "live play on entry")
	await _key(KEY_SPACE)
	var old_frame: float = scene.get("frame")
	await process_frame
	_expect(not bool(scene.get("running")) and is_equal_approx(old_frame,scene.get("frame")), "Space pauses timeline")
	for i in 5:
		await _key(KEY_1+i)
		_expect(is_equal_approx(scene.get("frame"),[17.0,33.0,50.0,66.0,86.0][i]), "keyboard beat %d" % (i+1))
	await _key(KEY_S)
	_expect(is_equal_approx(scene.get("speed"),.25), "S switches playback to quarter-speed")
	await _key(KEY_RIGHT)
	_expect(is_equal_approx(scene.get("frame"),87.0), "right arrow steps once while paused")
	await _key(KEY_LEFT)
	_expect(is_equal_approx(scene.get("frame"),86.0), "left arrow steps once while paused")
	await _key(KEY_R)
	_expect(is_zero_approx(scene.get("frame")), "R restarts animation")
	var cam := root.get_camera_3d()
	var front := cam.global_position
	await _key(KEY_E)
	_expect(front.distance_to(cam.global_position)>1.0, "E shows a materially different angle")
	await _key(KEY_Q)
	_expect(front.distance_to(cam.global_position)<0.001, "Q restores first angle")
	await _key(KEY_SPACE)
	var f: float = scene.get("frame")
	for i in 8: await process_frame
	_expect(float(scene.get("frame"))>f, "Space resumes animated scene")
	print("VIEWER_ENTRY checks=%d failures=%d" % [checks,failures])
	quit(failures)

func _key(code: Key) -> void:
	for press in [true,false]:
		var e := InputEventKey.new()
		e.keycode = code
		e.physical_keycode = code
		e.pressed = press
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await process_frame

func _expect(condition: bool, label: String) -> void:
	checks+=1
	if not condition:
		failures+=1
		print("VIEWER_ENTRY FAIL ",label)
