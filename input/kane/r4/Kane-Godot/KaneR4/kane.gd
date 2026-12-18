extends Node3D
## Drop-in visual. The model faces +Z and the origin is at the feet.
## A single imported skeleton drives the body, helmet and optional sword.

const HELM := preload("Kane-Vesper.glb")
const BLADE := preload("Emberblade.glb")
const HEAD_PARTS := ["Kane_Face", "Kane_Brows", "Kane_Hair", "Kane_Strands", "Kane_Wisps"]
@export var start_helmet := false
@export var auto_blink := true
@export var play_on_start := true
@export var use_detail_ranges := true

@onready var rig: Skeleton3D = $Model/Armature/Skeleton3D
@onready var player: AnimationPlayer = $Model/AnimationPlayer
@onready var face: MeshInstance3D = rig.get_node("Kane_Face")
@onready var brows: MeshInstance3D = rig.get_node("Kane_Brows")
var helmet: MeshInstance3D
var weapon_socket: BoneAttachment3D
var blade: Node3D
var helmet_on := false
var blink_timer := 3.25
var blink_time := -1.0
var look_point: Vector3
var head_bone: int

func _ready() -> void:
    head_bone = rig.find_bone("Head")
    look_point = rig.get_bone_global_rest(head_bone).affine_inverse() * Vector3(0, 1.648, 0.027)
    var parts := HELM.instantiate()
    helmet = parts.find_child("Kane_Helmet", true, false) as MeshInstance3D
    # Check the order too. Bone indices in the helmet mesh refer to this table.
    assert(helmet.skin.get_bind_count() == face.skin.get_bind_count())
    for i in helmet.skin.get_bind_count():
        assert(helmet.skin.get_bind_name(i) == face.skin.get_bind_name(i))
        assert(helmet.skin.get_bind_pose(i).is_equal_approx(face.skin.get_bind_pose(i)))
    helmet.get_parent().remove_child(helmet)
    parts.free()
    rig.add_child(helmet)
    helmet.skin = face.skin
    helmet.skeleton = NodePath("..")
    set_helmet(start_helmet)
    weapon_socket = BoneAttachment3D.new()
    weapon_socket.name = "WeaponSocketR"
    rig.add_child(weapon_socket)
    weapon_socket.bone_name = "hand_r"
    blade = BLADE.instantiate()
    weapon_socket.add_child(blade)
    # The grip sits between the middle and index fingers.
    blade.transform = Transform3D(Basis(Vector3(0, 0.98, -0.20), Vector3(0, 0.20, 0.98), Vector3.RIGHT).orthonormalized(), Vector3(-0.033, 0.092, 0.005))
    blade.visible = false
    if use_detail_ranges:
        for piece in ["Kane_Strands", "Kane_Wisps"]:
            var detail := rig.get_node(piece) as MeshInstance3D
            detail.visibility_range_end = 5.5 if piece == "Kane_Strands" else 3.2
            detail.visibility_range_end_margin = 0.35
    if play_on_start:
        play_clip("Idle_Loop", 0.0)

func set_helmet(worn: bool) -> void:
    helmet_on = worn
    helmet.visible = worn
    # The taller outer Oath fold clears exposed hair; use the exact original cuff with Vesper.
    var outer_fold := rig.get_node_or_null("Kane_OathRaised") as MeshInstance3D
    if outer_fold != null:
        outer_fold.visible = not worn
    for piece in HEAD_PARTS:
        rig.get_node(piece).visible = not worn

func set_expression(key: StringName, value: float) -> bool:
    var i := face.find_blend_shape_by_name(key)
    if i < 0:
        return false
    face.set_blend_shape_value(i, clampf(value, 0, 1))
    var brow_shape := brows.find_blend_shape_by_name(key)
    if brow_shape >= 0:
        brows.set_blend_shape_value(brow_shape, clampf(value, 0, 1))
    return true

func resolve_clip(clip: String) -> String:
    if player.has_animation(clip):
        return clip
    var other := clip.trim_suffix("_Loop") if clip.ends_with("_Loop") else clip + "_Loop"
    return other if player.has_animation(other) else ""

func play_clip(clip: String, blend := 0.12, restart := false, speed := 1.0) -> bool:
    var found := resolve_clip(clip)
    if found.is_empty():
        return false
    if not restart and player.current_animation == found and player.is_playing():
        return true
    blade.visible = found.begins_with("Sword_")
    if restart and player.assigned_animation == found:
        player.stop(true)
    player.play(found, blend, speed)
    if restart:
        player.seek(0.0, true)
    return true

func face_target() -> Vector3:
    return rig.global_transform * (rig.get_bone_global_pose(head_bone) * look_point)

func blink() -> void:
    blink_time = 0.0

func _process(delta: float) -> void:
    if auto_blink and not helmet_on:
        blink_timer -= delta
        if blink_timer < 0.0:
            blink_timer = randf_range(2.7, 5.6)
            blink()
    if blink_time >= 0.0:
        blink_time += delta
        var strength := smoothstep(0.0, 0.066, blink_time) * (1.0 - smoothstep(0.087, 0.19, blink_time))
        set_expression("Blink_R", strength)
        set_expression("Blink_L", strength)
        if blink_time >= 0.19:
            blink_time = -1.0
