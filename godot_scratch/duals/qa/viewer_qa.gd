extends SceneTree
## Source-only probe. Measures candidate scene's evaluated nodes and armature;
## no calls to a parallel animation solver. See QA.md and analyze_motion.py.
var cfg: Dictionary
var stage: Node
var bones: Skeleton3D
var rigs: Dictionary = {}
var index: Dictionary = {}

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		_fail("expected argument: config.json")
		return
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	if not raw is Dictionary:
		_fail("parse config")
		return
	cfg = raw
	var scene := load(String(cfg.get("scene", ""))) as PackedScene
	if scene == null:
		_fail("missing packed viewer scene")
		return
	stage = scene.instantiate()
	root.add_child(stage)
	current_scene = stage
	await process_frame
	await process_frame
	var setter := String(cfg.get("viewer_setter", "seek"))
	if not stage.has_method(setter):
		_fail("viewer doesn't expose playback method: " + setter)
		return
	var pauser := String(cfg.get("viewer_pauser", ""))
	if not pauser.is_empty() and stage.has_method(pauser):
		stage.callv(pauser, cfg.get("viewer_pause_args", [true]))
	if bool(cfg.get("suspend_processing", true)):
		stage.process_mode = Node.PROCESS_MODE_DISABLED
	bones = _find(String(cfg.get("skeleton_name", "Skeleton3D"))) as Skeleton3D
	if bones == null:
		_fail("missing source Skeleton3D")
		return
	var bone_names: Dictionary = cfg.get("bones", {
		"wrist_r":"hand_r","wrist_l":"hand_l","shoulder_r":"upperarm_r","shoulder_l":"upperarm_l",
		"foot_r":"foot_r","foot_l":"foot_l","hips":"hips"
	})
	for key in bone_names:
		index[key] = bones.find_bone(bone_names[key])
		if index[key] < 0:
			_fail("missing bone: " + bone_names[key])
			return
	var hands := cfg["hands"] as Dictionary
	for side in [&"r",&"l"]:
		var nodes := {}
		for tag in [&"grip",&"tip",&"mesh"]:
			var node := _find(String(hands[side][tag])) as Node3D
			if node == null:
				_fail("missing marker/node: " + String(hands[side][tag]))
				return
			nodes[tag] = node
		rigs[side] = nodes
	var independent_palm: Dictionary = {}
	for side in [&"r", &"l"]:
		if hands[side].has("palm_local"):
			independent_palm[side] = _vec(hands[side]["palm_local"])
			continue
		# Separate reconstruction from imported anatomical rest bones. The
		# socket convention was documented as 90% of the metacarpal center.
		var mean := Vector3.ZERO
		for digit in ["index", "middle", "ring", "pinky"]:
			var joint := bones.find_bone("%s_01_%s" % [digit, side])
			if joint < 0:
				_fail("incomplete imported hand anatomy")
				return
			mean += bones.get_bone_global_rest(joint).origin
		independent_palm[side] = (bones.get_bone_global_rest(index["wrist_" + side]).affine_inverse() * (mean * 0.25)) * 0.9
	var tip_errors := {}
	for side in [&"r",&"l"]:
		var group := rigs[side]["mesh"] as Node3D
		var tip := rigs[side]["tip"] as Node3D
		var best := INF
		var count := 0
		for n in group.find_children("*","MeshInstance3D",true,false):
			var m := n as MeshInstance3D
			if m.mesh == null:
				continue
			for i in m.mesh.get_surface_count():
				var vertices := m.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array
				for v in vertices:
					best = minf(best,(m.global_transform * v).distance_to(tip.global_position))
					count += 1
		if count == 0:
			_fail("prop missing real V5 mesh surfaces: " + side)
			return
		tip_errors[side] = best * 1000.0
		print("VIEWER_QA geometry %s vertices=%d nearest_tip_dist=%f mm" % [side, count, best * 1000.0])
	var samples: Array[Dictionary] = []
	var take_frames: Array = cfg.get("capture_frames", [])
	var capture_dir := String(cfg.get("capture_dir", ""))
	var capture_every := int(cfg.get("capture_every", 0))
	var alternate_angle := bool(cfg.get("alternate_angle", false))
	if not capture_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(capture_dir)
	if alternate_angle:
		var cam := root.get_camera_3d()
		if cam == null:
			_fail("no visible Camera3D for capture")
			return
		var center := _vec(cfg["camera_center"])
		cam.global_position = center + (cam.global_position - center).rotated(Vector3.UP, deg_to_rad(float(cfg.get("orbit_degrees", 35.0))))
		cam.look_at(center, Vector3.UP)
	var fps: int = cfg.get("fps",120)
	var source_fps: int = cfg.get("source_fps",30)
	var seconds: float = cfg["duration_seconds"]
	var ends := roundi(seconds * fps)
	for i in ends + 1:
		var t := float(i) / fps
		var setter_arg := t * source_fps if cfg.get("viewer_uses_source_frames",false) else t
		stage.call(setter, setter_arg)
		bones.force_update_all_bone_transforms()
		if cfg.get("await_physics_after_pose",false):
			await physics_frame
			await process_frame
		var frame := {"time": t}
		for tag in [&"shoulder_r",&"shoulder_l",&"foot_r",&"foot_l",&"hips"]:
			frame[tag] = _xyz(_bone(tag).origin)
		for side in [&"r",&"l"]:
			var data := rigs[side] as Dictionary
			var settings := hands[side] as Dictionary
			var g: Vector3 = data["grip"].global_position
			var z: Vector3 = data["tip"].global_position
			var prop: Basis = data["mesh"].global_basis.orthonormalized()
			if prop.determinant() <= 0.0:
				_fail("negative or degenerate prop basis: " + side)
				return
			var wrist := _bone("wrist_" + side)
			var palm: Vector3 = wrist * independent_palm[side]
			var center := g.lerp(z, float(settings["cutting_base_fraction"]))
			var edge := (prop * _vec(settings["mesh_edge_local"])).normalized()
			frame[side] = {"palm":_xyz(palm),"wrist_quat":_quat(wrist.basis),"prop_quat":_quat(prop),
				"grip":_xyz(g),"grip_quat":_quat(data["grip"].global_basis),"base":_xyz(center),"tip":_xyz(z),"edge":_xyz(edge)}
		samples.append(frame)
		if not capture_dir.is_empty() and (take_frames.any(func(frame_id): return int(frame_id) == i) or (capture_every > 0 and i % capture_every == 0)):
			await RenderingServer.frame_post_draw
			var actual_frame := root.get_texture().get_image()
			if actual_frame == null or actual_frame.is_empty() or actual_frame.save_png(capture_dir.path_join("frame-%05d.png" % i)) != OK:
				_fail("failed to capture actual framebuffer at sample %d" % i)
				return
	var output := FileAccess.open(String(cfg["output_file"]), FileAccess.WRITE)
	if output == null:
		_fail("cannot open output file")
		return
	output.store_string(JSON.stringify({"fps":fps,"source_fps":source_fps,"marker_frames":cfg["marker_frames"],"tip_marker_error_mm":tip_errors,"samples":samples}))
	output.close()
	print("VIEWER_QA dumped %d samples from %s" % [samples.size(), cfg["scene"]])
	quit(0)

func _bone(key: StringName) -> Transform3D:
	return bones.global_transform * bones.get_bone_global_pose(index[key])

func _find(name: String) -> Node:
	var by_path := stage.get_node_or_null(name)
	return by_path if by_path != null else stage.find_child(name,true,false)

static func _xyz(v: Vector3) -> Array[float]:
	return [v.x,v.y,v.z]

static func _vec(v: Array) -> Vector3:
	return Vector3(float(v[0]),float(v[1]),float(v[2]))

static func _quat(b: Basis) -> Array[float]:
	var q := b.orthonormalized().get_rotation_quaternion()
	return [q.x,q.y,q.z,q.w]

func _fail(message: String) -> void:
	push_error("VIEWER_QA: " + message)
	quit(2)
