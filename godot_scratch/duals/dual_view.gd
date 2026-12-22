extends Node3D
## Native Asset Lab review entry, using the published JawPinned and V5/E files.
## Runs the same frame function for paused, 1x, 0.25x, capture, and headless QA.
const Pose := preload("res://duals/dual_motion.gd")
const Keys := preload("res://duals/dual_beat_keys.gd")
const KANE_ROOT := "../input/kane/jawpinned/snapshot/game/characters/models/kane_r4/"
const V5_PATH := "../input/weapons/goal-95-review/Ember-Rime/ASH-Ember-Rime-V5.glb"
const KANE_SHA := "9f45c75b0681043219e2ef016e096c83b6fa7916c661da3d6426050bf3d1b398"
const V5_SHA := "7c25b2dcba0d4a05b9c272632dd8435b5f258e96625e8397f5666bce0ac71bc8"
const HELMET_SHA := "68b0eae3c1d8a7e18d261408272d09fcd31b2a97da2ee2fce6c626ae7b5fc8ec"
const TIP := Vector3(-1.36256,-.0494988,0)
var kane: Node3D
var skeleton: Skeleton3D
var source_player: AnimationPlayer
var motion: RefCounted
var mounts: Dictionary = {}
var camera: Camera3D
var title: Label
var frame := 0.0
var speed := 1.0
var running := true
var accepted := false

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var data_root := _arg(args,"--fixture","")
	var base := ProjectSettings.globalize_path("res://")
	var body_path := base.path_join(KANE_ROOT).path_join("ash_side_graphite.gltf") if data_root.is_empty() else data_root.path_join("kane/ash_side_graphite.gltf")
	var helm_path := body_path.get_base_dir().path_join("jaw_pinned_helmet.glb")
	var prop_path := base.path_join(V5_PATH) if data_root.is_empty() else data_root.path_join("ASH-Ember-Rime-V5.glb")
	kane = _load_exact(body_path,KANE_SHA)
	var pair := _load_exact(prop_path,V5_SHA)
	if kane == null or pair == null:
		get_tree().quit(1)
		return
	add_child(kane)
	skeleton = kane.find_child("Skeleton3D",true,false) as Skeleton3D
	source_player = kane.find_child("AnimationPlayer",true,false) as AnimationPlayer
	if skeleton == null or source_player == null or skeleton.get_bone_count() != 65 or not source_player.has_animation(&"Idle_Loop"):
		pair.free()
		get_tree().quit(1)
		return
	var helm := _load_exact(helm_path,HELMET_SHA)
	if helm == null or not _wear_helmet(helm):
		pair.free()
		get_tree().quit(1)
		return
	source_player.play(&"Idle_Loop")
	source_player.seek(0.0,true,true)
	source_player.advance(0.0)
	source_player.stop(true)
	skeleton.force_update_all_bone_transforms()
	motion = Pose.new()
	motion.setup(skeleton)
	for side: String in ["r","l"]:
		var blade_name := "Ember" if side=="r" else "Rime"
		var prop := pair.find_child(blade_name+"_GripRoot",true,false) as Node3D
		if prop == null:
			prop = pair.get_node_or_null(blade_name+"_GripRoot")
		if prop == null:
			pair.free()
			get_tree().quit(1)
			return
		_mount(side,blade_name,prop)
	pair.free()
	_stage()
	set_review_frame(0)
	accepted = true
	var bake_path := _arg(args,"--bake","")
	if not bake_path.is_empty():
		running = false
		get_tree().quit(0 if _bake(bake_path) else 1)
		return
	var path := _arg(args,"--capture","")
	if not path.is_empty():
		running = false
		_capture.call_deferred(path,int(_arg(args,"--every","1")),int(_arg(args,"--shot-start","0")),int(_arg(args,"--shot-end",str(Keys.END))))
	elif args.has("--test"):
		running = false
		_test()

func _load_exact(path: String, expected: String) -> Node3D:
	if not FileAccess.file_exists(path) or FileAccess.get_sha256(path) != expected:
		push_error("Missing or changed exact source: "+path)
		return null
	var doc := GLTFDocument.new()
	var gltf := GLTFState.new()
	if doc.append_from_file(path,gltf,0,path.get_base_dir()) != OK:
		push_error("Cannot import "+path)
		return null
	return doc.generate_scene(gltf)

func _wear_helmet(donor: Node3D) -> bool:
	var source := donor.find_child("Kane_Helmet",true,false) as MeshInstance3D
	var face := skeleton.get_node_or_null("Kane_Face") as MeshInstance3D
	if source == null or face == null or source.skin == null or face.skin == null or source.skin.get_bind_count() != face.skin.get_bind_count():
		donor.free()
		return false
	for i: int in face.skin.get_bind_count():
		if source.skin.get_bind_name(i) != face.skin.get_bind_name(i) or not source.skin.get_bind_pose(i).is_equal_approx(face.skin.get_bind_pose(i)):
			donor.free()
			return false
	source.get_parent().remove_child(source)
	donor.free()
	source.skin = face.skin
	source.skeleton = NodePath("..")
	skeleton.add_child(source)
	for part: String in ["Kane_Face","Kane_Hair","Kane_Brows","Kane_Strands","Kane_Wisps"]:
		var item := skeleton.get_node_or_null(part) as Node3D
		if item != null: item.hide()
	return true

func _mount(side: String, blade_name: String, source: Node3D) -> void:
	var grip := Marker3D.new()
	grip.name = blade_name+"Grip"
	add_child(grip)
	mounts[side] = grip
	var geom := Node3D.new()
	geom.name = blade_name+"Mesh"
	grip.add_child(geom)
	var l := .55 if side=="r" else .50
	var axis := TIP.normalized()
	var edge := Vector3(-axis.y,axis.x,0.0)
	geom.basis = Basis(edge,axis,edge.cross(axis)).transposed() * (l/TIP.length())
	for child: Node in source.get_children():
		child.owner = null
		child.reparent(geom,false)
	var tip := Marker3D.new()
	tip.name = blade_name+"Tip"
	tip.position = Vector3.UP*l
	grip.add_child(tip)
	var edge_mark := Marker3D.new()
	edge_mark.name = blade_name+"Edge"
	edge_mark.position = Vector3.RIGHT*.10
	grip.add_child(edge_mark)

func set_review_frame(value: float) -> void:
	frame = clampf(value,0.0,Keys.END)
	motion.pose(frame)
	for side: String in ["r","l"]:
		var mount: Node3D = mounts[side]
		mount.global_transform = skeleton.global_transform * motion.grip(side)

func _process(delta: float) -> void:
	if not running or not accepted: return
	set_review_frame(fposmod(frame + delta * Keys.FPS * speed,Keys.END))
	if title != null:
		title.text = "KANE / EMBER + RIME     %.2fx   ·   %05.1f / %03d\nSPACE  Pause   S  Speed   R  Restart   1–5  Beat   Q/E  View" % [speed,frame,Keys.END]

func _unhandled_key_input(event: InputEvent) -> void:
	if not accepted or not event is InputEventKey or not event.pressed or event.echo: return
	match event.keycode:
		KEY_SPACE: running = not running
		KEY_S: speed = 0.25 if speed > .75 else (0.5 if speed < .4 else 1.0)
		KEY_R: set_review_frame(0)
		KEY_Q: _angle(0)
		KEY_E: _angle(1)
		KEY_1,KEY_2,KEY_3,KEY_4,KEY_5:
			running = false
			set_review_frame(Keys.CONTACTS[event.keycode-KEY_1])
		KEY_LEFT,KEY_RIGHT:
			running = false
			set_review_frame(frame + (1 if event.keycode==KEY_RIGHT else -1))

func _angle(index: int) -> void:
	camera.look_at_from_position(Vector3(1.15,1.64,6.0) if index==0 else Vector3(-4.2,2.05,5.2),Vector3(0,1.02,0.1))
	camera.reset_physics_interpolation()

func _stage() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("292b35")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("d6ddf4")
	env.ambient_light_energy = 0.65
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	_light(Vector3(3,5,7),1.7,Color("fff2df"))
	_light(Vector3(-4,3,5),.87,Color("c6dbff"))
	_light(Vector3(-1,3,-5),1.85,Color("efcfaf"))
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(180,180)
	ground.mesh=plane
	ground.position.y=-.019
	var matte := StandardMaterial3D.new()
	matte.albedo_color=Color("323239")
	matte.roughness=.93
	ground.material_override=matte
	add_child(ground)
	camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=2.65
	add_child(camera)
	_angle(int(_arg(OS.get_cmdline_user_args(),"--angle","0")))
	camera.make_current()
	var layer := CanvasLayer.new()
	add_child(layer)
	title=Label.new()
	title.position=Vector2(22,18)
	layer.add_child(title)

func _light(location: Vector3, energy: float, tint: Color) -> void:
	var lamp := DirectionalLight3D.new()
	add_child(lamp)
	lamp.light_energy=energy
	lamp.light_color=tint
	lamp.look_at_from_position(location,Vector3(0,1,0))

func _arg(args: PackedStringArray, key: String, fallback: String) -> String:
	var where:=args.find(key)
	return args[where+1] if where>=0 and where+1<args.size() else fallback

func _test() -> void:
	var landed: Dictionary = {}
	var worst_gap := 0.0
	var closest_palms := INF
	var ready: Dictionary = {}
	var bad := false
	for t: int in range(Keys.END*2+1):
		set_review_frame(t*.5)
		var left: Node3D = mounts["l"]
		var right: Node3D = mounts["r"]
		closest_palms = minf(closest_palms,left.global_position.distance_to(right.global_position))
		for side: String in ["r","l"]:
			var grip: Node3D = mounts[side]
			var prefix := "Ember" if side == "r" else "Rime"
			var tip := grip.get_node(prefix+"Tip") as Marker3D
			var mark := grip.get_node(prefix+"Edge") as Marker3D
			var mesh := grip.get_node(prefix+"Mesh") as Node3D
			var anatomical: int = skeleton.find_bone("hand_"+side)
			var bone: Transform3D = skeleton.global_transform * skeleton.get_bone_global_pose(anatomical)
			var from_bone: Vector3 = bone * (motion.anchors[side] as Vector3)
			worst_gap = maxf(worst_gap,grip.global_position.distance_to(from_bone))
			bad = bad or not grip.global_transform.is_finite() or mesh.get_child_count() < 50
			bad = bad or tip.global_position.distance_to(mesh.to_global(TIP)) > 0.0001
			if t == 0:
				ready[side] = grip.global_transform
				bad = bad or (mark.global_position-grip.global_position).normalized().x * (1.0 if side == "l" else -1.0) < 0.45
			if t == Keys.END*2:
				bad = bad or not grip.global_transform.is_equal_approx(ready[side])
			for i: int in Keys.CONTACTS.size():
				if t == Keys.CONTACTS[i]*2-4:
					landed["%s:%d" % [side,i]] = tip.global_position
				elif t == Keys.CONTACTS[i]*2+4 and (i==4 or side==("r" if (i&1)==0 else "l")):
					bad = bad or tip.global_position.distance_to(landed["%s:%d" % [side,i]]) < 0.24
	print("DUAL_FIXTURE bones=%d half_frames=%d carrier_gap_m=%.6f closest_palms_m=%.3f five_beats=%s" %
		[skeleton.get_bone_count(),Keys.END*2+1,worst_gap,closest_palms,not bad])
	get_tree().quit(1 if bad or worst_gap > 0.002 or closest_palms < 0.06 else 0)

func _capture(output: String, every: int, first: int, last: int) -> void:
	if DisplayServer.get_name()=="headless" or DirAccess.make_dir_recursive_absolute(output)!=OK:
		get_tree().quit(1)
		return
	title.hide()
	for t: int in range(first,last+1,maxi(every,1)):
		set_review_frame(t)
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image:=get_viewport().get_texture().get_image()
		if image.save_png(output.path_join("%04d.png" % t)) != OK:
			get_tree().quit(1)
			return
	print("DUAL_CAPTURE %d..%d by %d" % [first,last,every])
	get_tree().quit()

func _bake(output: String) -> bool:
	var clip := Animation.new()
	clip.resource_name = "Kane_Ember_Rime_Original_Pilot"
	clip.length = Keys.END/Keys.FPS
	clip.step = 1.0/60.0
	clip.add_marker(&"Ready",0.0)
	for i: int in Keys.CONTACTS.size():
		clip.add_marker(StringName(Keys.LABELS[i]),Keys.CONTACTS[i]/Keys.FPS)
	clip.add_marker(&"Ready_Return",clip.length)
	var root := source_player.get_node(source_player.root_node)
	var bone_path := root.get_path_to(skeleton)
	for bone: int in skeleton.get_bone_count():
		for kind: Animation.TrackType in [Animation.TYPE_POSITION_3D,Animation.TYPE_ROTATION_3D,Animation.TYPE_SCALE_3D]:
			var track:=clip.add_track(kind)
			clip.track_set_path(track,NodePath(String(bone_path)+":"+skeleton.get_bone_name(bone)))
	for f: int in range(Keys.END*2+1):
		set_review_frame(f*.5)
		for bone: int in skeleton.get_bone_count():
			var key:=float(f)/60.0
			clip.position_track_insert_key(bone*3,key,skeleton.get_bone_pose_position(bone))
			clip.rotation_track_insert_key(bone*3+1,key,skeleton.get_bone_pose_rotation(bone))
			clip.scale_track_insert_key(bone*3+2,key,skeleton.get_bone_pose_scale(bone))
	if ResourceSaver.save(clip,output)!=OK:
		push_error("Could not bake "+output)
		return false
	print("DUAL_BAKE ",output," ",clip.get_track_count()," tracks / ",Keys.END*2+1," samples")
	return true
