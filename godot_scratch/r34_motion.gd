extends Node3D
const MOVES = ["Slash_Diag_LR","Slash_Diag_RL","Punch_Lead","Punch_Rear","Kick_Front","Kick_Side","Slash_Rising","Kick_Rising","Slash_TwoHand_Chain"]
const LABELS = ["Chém trái → phải","Chém phải → trái","Đấm tay trước","Đấm tay sau","Đá thẳng","Đá ngang","Quét kiếm lên","Đá hất lên","Chém hai tay liên hoàn"]
var player: AnimationPlayer
var rig: Skeleton3D
var sword := BoneAttachment3D.new()
var cam := Camera3D.new()
var info := Label.new()
var angle := 0.52
var zoom := 3.1
var selected := 8
var stopped := false
var rate := 1.0

func part(size: Vector3, x: float, color: Color):
	var obj := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	obj.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.metallic = 0.35
	mat.roughness = 0.32
	obj.material_override = mat
	sword.add_child(obj)
	obj.position = Vector3(x,0.09,0.01)

const Bundle = preload("res://kagari_bundle.gd")
const HASH := "0c07428c82648e6fa5b2177da16c06bed9ad05f1e9f8db625602e55422ba4aa9"
const PATCH_HASH := "cd40490586e015461a0cb6cba75c30a62c0b2f18c45f1720d23a341b21cebc69"

# Reuse the exact R34 BIN payload. Only the new header and two animations are stored.
func motion_path() -> String:
	var folder := Bundle.bundled_dir()
	var original := Bundle.resolve_bundled_glb(folder)
	if original.is_empty(): return ""
	var dest := original.get_base_dir().path_join("Kagari-R34-Motion.glb")
	if FileAccess.file_exists(dest) and FileAccess.get_sha256(dest) == HASH: return dest
	var patch := folder.path_join("r34_motion_v1.bin")
	if not FileAccess.file_exists(patch) or FileAccess.get_sha256(patch) != PATCH_HASH: return ""
	var data := FileAccess.get_file_as_bytes(patch).decompress(2961184, FileAccess.COMPRESSION_DEFLATE)
	if data.size() != 2961184: return ""
	var split := 4 + data.decode_u32(0)
	var tmp := dest + ".%d.tmp" % OS.get_process_id()
	var output := FileAccess.open(tmp, FileAccess.WRITE)
	if output == null: return ""
	output.store_buffer(data.slice(4,split))
	var source := FileAccess.open(original, FileAccess.READ)
	if source == null:
		output.close()
		DirAccess.remove_absolute(tmp)
		return ""
	source.seek(2619660)
	var copied := Bundle._stream(source,output,58144580)
	output.store_buffer(data.slice(split))
	output.close()
	if not copied or FileAccess.get_sha256(tmp) != HASH or DirAccess.rename_absolute(tmp,dest) != OK:
		DirAccess.remove_absolute(tmp)
		return ""
	return dest

func _ready():
	var path := motion_path()
	if path.is_empty():
		info.text = "R34 Motion v1.0: missing or corrupt bundle. Restore input/kagari_d_preview. Esc: back"
		add_child(info)
		if "--test" in OS.get_cmdline_user_args(): get_tree().quit(1)
		return
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		get_tree().quit(1)
		return
	var model := doc.generate_scene(state)
	add_child(model)
	player = model.find_children("*","AnimationPlayer",true,false)[0]
	rig = model.find_children("*","Skeleton3D",true,false)[0]
	rig.add_child(sword)
	sword.bone_name = "hand_r"
	part(Vector3(.285,.029,.029),-.095,Color("613520"))
	part(Vector3(.022,.155,.032),.05,Color("dfac59"))
	part(Vector3(.74,.038,.009),.43,Color("d7e8ff"))
	add_child(cam)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera_pose()
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("394658")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.WHITE
	env.ambient_light_energy = 0.8
	world.environment = env
	add_child(world)
	for a in [-35,145]:
		var light := DirectionalLight3D.new()
		add_child(light)
		light.rotation_degrees = Vector3(-38,a,0)
		light.light_energy = 1.25
	var floor_mesh := MeshInstance3D.new()
	floor_mesh.mesh = PlaneMesh.new()
	floor_mesh.scale = Vector3(3,1,3)
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color("424d60")
	floor_mesh.material_override = floor_mat
	add_child(floor_mesh)
	var ui := VBoxContainer.new()
	add_child(ui)
	ui.position = Vector2(24,24)
	ui.add_child(info)
	for i in MOVES.size():
		var button := Button.new()
		button.text = str(i+1)+"   "+LABELS[i]
		button.focus_mode = Control.FOCUS_NONE
		button.pressed.connect(select.bind(i))
		ui.add_child(button)
	var help := Label.new()
	help.text = "Space   Dừng / Tiếp tục\nS   1× / 0.5× / 0.25×\nR   Xem lại\nKéo chuột để xoay • Lăn để zoom\nEsc   Quay lại"
	ui.add_child(help)
	select(8)
	if "--test" in OS.get_cmdline_user_args():
		print("Clips ",player.get_animation_list().size()," bones ",rig.get_bone_count())
		if rig.find_bone("hand_r") < 0 or player.get_animation_list().size() != 55:
			get_tree().quit(2)
			return
		for i in MOVES.size():
			select(i)
			if not player.has_animation("KGR_"+MOVES[i]+"_V1"):
				get_tree().quit(3)
				return
			var err := 0.0
			for tick in range(roundi(player.current_animation_length*60)):
				player.seek(tick/60.0,true)
				var right := rig.get_bone_global_pose(rig.find_bone("hand_r"))
				var left := rig.get_bone_global_pose(rig.find_bone("hand_l"))
				if i == 8:
					err = maxf(err,(right*Vector3(-.058,.09,.01)).distance_to(left*Vector3(-.058,.09,.01)))
			print(MOVES[i]," ",player.current_animation_length," grip ",err)
			if err > 0.007:
				get_tree().quit(4)
				return
		get_tree().quit()

func select(i:int):
	selected = i
	var key = "KGR_"+MOVES[i]+"_V1"
	player.get_animation(key).loop_mode = Animation.LOOP_LINEAR
	player.stop()
	player.play(key)
	sword.visible = i in [0,1,6,8]
	stopped = false
	update_rate()

func update_rate():
	player.speed_scale = 0.0 if stopped else rate
	info.text = "R34 Motion v1.0     %.2f×" % player.speed_scale

func camera_pose():
	cam.size = zoom
	cam.position = Vector3(sin(angle)*5,1.94,cos(angle)*5)
	cam.look_at(Vector3(0,1.13,0))

func _input(e):
	if e.is_action_pressed("ui_cancel"):
		get_tree().change_scene_to_file("res://kagari_preview.tscn")
		return
	if player == null: return
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode in range(KEY_1,KEY_9+1): select(e.keycode-KEY_1)
		if e.keycode == KEY_R: select(selected)
		if e.keycode == KEY_SPACE: stopped = not stopped
		if e.keycode == KEY_S: rate = rate/2 if rate>.25 else 1.
		update_rate()
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
		angle -= e.relative.x*.01
		camera_pose()
	if e is InputEventMouseButton and e.pressed and e.button_index in [4,5]:
		zoom = clampf(zoom+(.2 if e.button_index==5 else -.2),1.,5.)
		camera_pose()
