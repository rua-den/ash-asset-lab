extends SceneTree
func _initialize() -> void:
	call_deferred("audit")

func audit() -> void:
	const DIR := "res://game/characters/models/kane_r4/"
	var body_pack := load(DIR + "ash_side_graphite.gltf") as PackedScene
	var helmet_pack := load(DIR + "jaw_pinned_helmet.glb") as PackedScene
	var mask := load(DIR + "jaw_lip_weight.png") as Texture2D
	var shader := load(DIR + "jaw_lip_matte.gdshader") as Shader
	if not body_pack or not helmet_pack or not mask or not shader:
		quit(1); return
	var body := body_pack.instantiate()
	var hat := helmet_pack.instantiate()
	var face := body.find_child("Kane_Face", true, false) as MeshInstance3D
	var helmet := hat.find_child("Kane_Helmet", true, false) as MeshInstance3D
	var rig := body.find_child("Skeleton3D", true, false) as Skeleton3D
	var anim := body.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var ok := is_instance_valid(face) and is_instance_valid(helmet) and is_instance_valid(rig) and is_instance_valid(anim)
	if ok:
		var binds := face.skin != null and helmet.skin != null and face.skin.get_bind_count() == helmet.skin.get_bind_count()
		if binds:
			for i in face.skin.get_bind_count():
				binds = binds and face.skin.get_bind_name(i) == helmet.skin.get_bind_name(i) and face.skin.get_bind_pose(i).is_equal_approx(helmet.skin.get_bind_pose(i))
		var morphs: int = face.mesh.get_blend_shape_count()
		var clips := anim.get_animation_list().size()
		print("bones=%d clips_imported=%d face_morphs=%d helmet_bind_match=%s lip_mask=%s" % [rig.get_bone_count(), clips, morphs, binds, mask.get_size()])
		ok = rig.get_bone_count() == 65 and clips in [45,46] and morphs == 5 and binds
	body.free()
	hat.free()
	quit(0 if ok else 1)
