extends "res://kane.gd"
## R3 is a new visual checkpoint. All animation continues on the original Kane skeleton.
const R3_FILES := ["res://../r3/Kane-R3-Armor-native.glb", "res://../r3/Kane-R3-Face-native.glb"]
const CANDIDATE_LABEL := "KANE R3 / ASSET LAB"
const CLIPS := ["Idle", "Jog_Fwd", "Sword_Attack"]
var outfit_counts: Array[int] = []
var available := false
var active_clip := 0

func _ready() -> void:
	super._ready()
	if model == null or model.skeleton == null:
		return
	var layers: Array[Node3D] = []
	var sk: Skeleton3D = model.skeleton
	var stock_meshes: Array[MeshInstance3D] = []
	for child in sk.get_children():
		if child is MeshInstance3D:
			stock_meshes.push_back(child)
	for i in R3_FILES.size():
		var layer := _mount_r3_layer(R3_FILES[i], sk, i)
		if layer == null:
			for prior in layers:
				prior.free()
			$Help.text = "Kane R3 unavailable. Displaying the unchanged stock baseline."
			return
		layers.append(layer)
	# Hide, rather than delete, the original body and kit. Keep its bones, Sword,
	# stock UAL animation paths and palm anchor active.
	for child in stock_meshes:
		child.hide()
	model.armor.hide()
	available = true
	$Help.text = CANDIDATE_LABEL
	$Keys.text = "Drag/orbit   ·   Wheel/zoom   ·   1-3/views   ·   4 idle / 5 jog / 6 raw UAL slash   ·   Space/pause   ·   B/blade"
	print("KANE_R3_READY  original_bones=", sk.get_bone_count(), " layers=", outfit_counts)

func _unhandled_input(event: InputEvent) -> void:
	if available and event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_4, KEY_5, KEY_6]:
		active_clip = event.keycode - KEY_4
		var clip: String = CLIPS[active_clip]
		if model.animation_player.has_animation(clip):
			model.animation_player.play(clip)
			model.animation_player.seek(0.0, true)
		return
	super._unhandled_input(event)

func _mount_r3_layer(path: String, stock: Skeleton3D, index: int) -> Node3D:
	var gd := GLTFDocument.new()
	var st := GLTFState.new()
	var absolute := ProjectSettings.globalize_path(path).simplify_path()
	if FileAccess.file_exists(absolute) == false or gd.append_from_file(absolute, st) != OK:
		push_warning("Missing or invalid authored Kane R3 layer " + path.get_file())
		return null
	var donor := gd.generate_scene(st) as Node3D
	if donor == null:
		return null
	donor.visible = false
	add_child(donor)
	var incoming := donor.find_child("Skeleton3D",true,false) as Skeleton3D
	if incoming == null or _verify_r3_bind(stock,incoming) == false:
		donor.free()
		push_error("Kane R3 layer does not match stock rest-bone fingerprint")
		return null
	var layer := Node3D.new()
	layer.name = ["R3Armor", "R3Face"][index]
	stock.add_child(layer)
	var mounted := 0
	for child in incoming.find_children("*","MeshInstance3D",true,false):
		var source := child as MeshInstance3D
		if source.skin == null or source.mesh == null or source.name == &"Icosphere":
			continue
		var node := MeshInstance3D.new()
		node.name = source.name
		node.mesh = source.mesh
		node.transform = incoming.global_transform.affine_inverse() * source.global_transform
		layer.add_child(node)
		var skin := Skin.new()
		skin.set_bind_count(source.skin.get_bind_count())
		for j in source.skin.get_bind_count():
			var n := source.skin.get_bind_name(j)
			if n == &"":
				n = incoming.get_bone_name(source.skin.get_bind_bone(j))
			var bone := stock.find_bone(n)
			if bone < 0:
				layer.free()
				donor.free()
				return null
			skin.set_bind_name(j,n)
			skin.set_bind_bone(j,bone)
			skin.set_bind_pose(j,stock.get_bone_global_rest(bone).affine_inverse())
		node.skeleton = node.get_path_to(stock)
		node.skin = skin
		mounted += 1
	donor.free()
	if mounted < [100, 4][index]:
		layer.free()
		return null
	outfit_counts.append(mounted)
	return layer

func _verify_r3_bind(stock: Skeleton3D, imported: Skeleton3D) -> bool:
	if stock.get_bone_count() != imported.get_bone_count() or stock.get_bone_count() != 65:
		return false
	for i in stock.get_bone_count():
		var donor_id := imported.find_bone(stock.get_bone_name(i))
		if donor_id < 0:
			return false
		var stock_parent := stock.get_bone_parent(i)
		var donor_parent := imported.get_bone_parent(donor_id)
		if (stock_parent < 0) != (donor_parent < 0):
			return false
		if stock_parent >= 0 and stock.get_bone_name(stock_parent) != imported.get_bone_name(donor_parent):
			return false
		var a := stock.get_bone_global_rest(i)
		var b := imported.get_bone_global_rest(donor_id)
		if a.origin.distance_to(b.origin) > 0.0001:
			return false
		if a.basis.get_rotation_quaternion().angle_to(b.basis.get_rotation_quaternion()) > 0.002:
			return false
		if a.basis.get_scale().distance_to(b.basis.get_scale()) > 0.0001:
			return false
	return true
