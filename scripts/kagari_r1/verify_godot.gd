extends SceneTree
## Headless import and playback probe for the exported standalone GLB.
## Reuse the lab's GLTF material/mesh accounting, without changing its frozen
## viewer. A headless probe is not a rendered framebuffer or FPS test.

func fail(reason: String):
	printerr("R1_IMPORT_FAILURE ", reason)
	quit(1)

func _initialize():
	call_deferred("check")

func check():
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		return fail("Expected absolute GLB and output JSON paths")
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(args[0], state) != OK:
		return fail("GLTFDocument.append_from_file failed")
	var model := doc.generate_scene(state)
	if not model:
		return fail("GLTFDocument.generate_scene failed")
	root.add_child(model)
	var lab = load("res://main.gd").new()
	var viewer = load("res://viewer.gd").new()
	var skel := lab._find(model, "Skeleton3D") as Skeleton3D
	var anim := lab._find(model, "AnimationPlayer") as AnimationPlayer
	if not skel or not anim or skel.get_bone_count() != 65:
		return fail("Missing anim player or wrong bone count")
	var materials := {}
	var found := {}
	lab._collect_materials(model, materials)
	var tris: int = viewer._mesh_stats(model, found)
	if tris > 40000 or tris < 20000 or materials.size() != 18:
		return fail("Unexpected material count or triangle count: %s, %s" % [materials.size(), tris])
	var required: Dictionary = lab.EXPECTED_MATERIALS.duplicate(true)
	for key in lab.V2_SCAN_MATERIALS:
		required[key] = ["albedo", "normal", "roughness"]
	required["K_Brass"] = ["albedo", "normal", "roughness", "metallic"]
	for name in required:
		if not materials.has(name):
			return fail("Missing material: " + name)
		for slot in required[name]:
			if materials[name][slot].is_empty():
				return fail("Missing map: " + name + "/" + slot)
		for dims in materials[name].values():
			if not dims.is_empty() and (dims.min()<1 or dims.max()>2048):
				return fail("Oversize or empty map: "+name)
	var clips := {}
	var num_tracks := 0
	for name in anim.get_animation_list():
		var key := String(name).get_slice("_Armature", 0)
		var clip := anim.get_animation(name)
		if clips.has(key) or clip.length <= 0.0 or clip.get_track_count() == 0:
			return fail("Invalid or repeated clip: " + key)
		var before := []
		anim.play(name)
		anim.seek(0., true)
		anim.advance(0.)
		for index in range(65):
			before.append(skel.get_bone_global_pose(index))
		var changed := 0
		for phase in [0.22, 0.51, 0.89]:
			anim.seek(clip.length * phase, true)
			anim.advance(0.)
			for index in range(65):
				var pose := skel.get_bone_global_pose(index)
				if not pose.is_finite():
					return fail("Non-finite pose: "+key)
				if not pose.is_equal_approx(before[index]):
					changed+=1
		if changed == 0 and key not in ["A_TPose", "Pistol_Aim_Down","Pistol_Aim_Neutral","Pistol_Aim_Up"]:
			return fail("No evaluated joint motion: " + key)
		num_tracks+=clip.get_track_count()
		clips[key]={"duration":clip.length,"tracks":clip.get_track_count(),"motion_samples":changed}
	if clips.size() != 45:
		return fail("Expected 45 clips")
	for pair in lab.SHOTS.values():
		if not clips.has(pair[0]):
			return fail("Required clip missing: "+pair[0])
	var info := {"glb_sha256":FileAccess.get_sha256(args[0]),"engine":Engine.get_version_info().string,
		"display":DisplayServer.get_name(),"rendered":false, "triangles":tris, "joints":skel.get_bone_count(),
		"animation_count":clips.size(),"imported_tracks":num_tracks,"materials":materials,"clips":clips}
	var file := FileAccess.open(args[1],FileAccess.WRITE)
	if not file:
		return fail("Cannot write receipt")
	file.store_string(JSON.stringify(info,"  ")+"\n")
	file.close()
	print("R1_IMPORT_OK ",info.glb_sha256," ",tris," triangles; 65 joints; 18 materials; 45 clips evaluated (pose-only clips excepted)")
	lab.free()
	viewer.free()
	model.free()
	quit(0)
