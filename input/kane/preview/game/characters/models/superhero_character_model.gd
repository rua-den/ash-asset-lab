extends Node3D
## Visual-only adapter for the standalone checkout. No player, registry, physics or combat.
const SHADER := preload("res://game/characters/models/skeletal_character.gdshader")
const BLADE := preload("res://blade_spec.gd").SPEC
const BODY_PATH := "res://../male/Superhero_Male_FullBody.gltf"
const UAL_PATH := "res://../../poc01/ual/UAL1_Standard.glb"
# Sword mount basis sampled at the 9c6940a character_art_capture idle checkpoint,
# not the Warden tint or a gameplay attack track. Grip translation follows the palm.
const CARRY := Basis(Vector3(0.263176, -0.395497, 0.879954),
		Vector3(0.327852, 0.894491, 0.303977), Vector3(-0.907332, 0.208495, 0.365073))

@export var model_scale := 1.0
@export var tint: Color
@export var rim_color: Color
@export var eye_glow: Color
@export var hand_bone: String
@export var offhand_bone: String
@export var grip_rotation_degrees: Vector3
@export var grip_position: Vector3
var skin: SkinDef
var skeleton: Skeleton3D
var armor: Node3D
var blade: Node3D
var animation_player: AnimationPlayer
var palm: Vector3

func _ready() -> void:
	var visual := Node3D.new()
	visual.name = "Visual"
	visual.scale = Vector3.ONE * model_scale
	visual.rotation.y = PI
	visual.position.y = -0.9
	add_child(visual)
	var instance := _gltf(BODY_PATH)
	if instance == null:
		return
	visual.add_child(instance)
	skeleton = instance.find_child("Skeleton3D", true, false) as Skeleton3D
	if skeleton == null or skeleton.get_bone_count() != 65 or not _bind_idle(instance):
		return
	_strip_custom_channels(skeleton)
	_apply_materials(visual)
	armor = AshArmorKit.apply(skeleton, skin.armor_variant, skin.armor_palette)
	_mount_blade()

func _gltf(relative: String) -> Node3D:
	# Keep each input once, including the already tracked UAL and brown eyes.
	var path := ProjectSettings.globalize_path(relative).simplify_path()
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		push_error("Cannot load Kane input: " + relative)
		return null
	return doc.generate_scene(state) as Node3D

func _bind_idle(instance: Node3D) -> bool:
	var donor := _gltf(UAL_PATH)
	if donor == null:
		return false
	var source := donor.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if source == null:
		donor.free()
		return false
	var library := AnimationLibrary.new()
	for clip in source.get_animation_list():
		var key := String(clip).trim_suffix("_Loop")
		var animation := source.get_animation(clip).duplicate() as Animation
		if key == "Idle":
			animation.loop_mode = Animation.LOOP_LINEAR
		library.add_animation(key, animation)
	donor.free()
	if not library.has_animation("Idle"):
		return false
	animation_player = AnimationPlayer.new()
	animation_player.name = "AnimationPlayer"
	instance.add_child(animation_player)
	animation_player.root_node = animation_player.get_path_to(instance)
	animation_player.add_animation_library("", library)
	return true

func _apply_materials(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		var eyes := String(mi.name).contains("Eyes")
		for surface in mi.mesh.get_surface_count():
			var base := mi.get_active_material(surface) as StandardMaterial3D
			if base == null:
				continue
			# Match the authored mip-filtered shader on runtime-loaded PNGs.
			if base.albedo_texture != null:
				var tex := base.albedo_texture.get_image()
				if tex != null and not tex.has_mipmaps() and tex.generate_mipmaps() == OK:
					base.albedo_texture = ImageTexture.create_from_image(tex)
			var material := ShaderMaterial.new()
			material.shader = SHADER
			material.set_shader_parameter("albedo_texture", base.albedo_texture)
			material.set_shader_parameter("tint", Color.WHITE if eyes else tint)
			material.set_shader_parameter("rim_color", rim_color)
			material.set_shader_parameter("rim_strength", 0.55)
			if eyes:
				material.set_shader_parameter("glow", eye_glow * 1.6)
			mi.set_surface_override_material(surface, material)
	for child in node.get_children():
		_apply_materials(child)

func _mount_blade() -> void:
	# SkeletalBowPose.palm_local, right hand, exact stock proportions.
	var hand := skeleton.find_bone(hand_bone)
	if hand < 0:
		return
	var center := Vector3.ZERO
	for finger in ["index_01_r", "middle_01_r", "ring_01_r", "pinky_01_r"]:
		var index := skeleton.find_bone(finger)
		if index < 0:
			return
		center += skeleton.get_bone_global_rest(index).origin
	palm = skeleton.get_bone_global_rest(hand).affine_inverse() * (center / 4.0) * 0.9
	blade = Node3D.new()
	blade.name = "RequiemBlade"
	blade.basis = CARRY.orthonormalized()
	add_child(blade)
	var model := AshWeaponModel.build(BLADE)
	model.position = -BLADE.offset
	blade.add_child(model)
	skeleton.skeleton_updated.connect(_follow_palm)
	_follow_palm()

func _follow_palm() -> void:
	var hand := skeleton.get_bone_global_pose(skeleton.find_bone(hand_bone))
	blade.global_position = skeleton.global_transform * (hand * palm)

func _exit_tree() -> void:
	# The standalone viewer has one model. Do not hold the OBJ materials in a
	# process-wide cache into Godot renderer shutdown.
	AshWeaponModel._mesh_cache.clear()

## Same pre-mask sanitation as the source model.
static func _strip_custom_channels(sk: Skeleton3D) -> void:
	if sk == null:
		return
	for child in sk.get_children():
		var mi := child as MeshInstance3D
		var source := mi.mesh as ArrayMesh if mi != null else null
		if source == null:
			continue
		var needs_rebuild := false
		for surface in source.get_surface_count():
			var arrays := source.surface_get_arrays(surface)
			for channel in [Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3]:
				if arrays[channel] != null:
					needs_rebuild = true
		if not needs_rebuild:
			continue
		var rebuilt := ArrayMesh.new()
		for surface in source.get_surface_count():
			var arrays := source.surface_get_arrays(surface)
			for channel in [Mesh.ARRAY_CUSTOM0, Mesh.ARRAY_CUSTOM1, Mesh.ARRAY_CUSTOM2, Mesh.ARRAY_CUSTOM3]:
				arrays[channel] = null
			rebuilt.add_surface_from_arrays(source.surface_get_primitive_type(surface), arrays)
			rebuilt.surface_set_material(surface, source.surface_get_material(surface))
		rebuilt.custom_aabb = source.get_aabb()
		mi.mesh = rebuilt
