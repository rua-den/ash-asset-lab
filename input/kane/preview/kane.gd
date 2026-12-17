extends Node3D

const SKIN := preload("res://game/characters/skins/data/ashcroft_plate.tres")
const MODEL := preload("res://game/characters/models/superhero_character_model.gd")
@onready var camera: Camera3D = $Camera
var model: MODEL
var yaw := 20.0
var pitch := -12.0

func _ready() -> void:
	model = SKIN.model_scene.instantiate() as MODEL
	model.skin = SKIN
	add_child(model)
	if model.armor == null or model.blade == null or not model.blade.has_node("Model/Tip"):
		$Help.text = "Missing Kane input. Open this project inside the full Asset Lab checkout."
		push_error($Help.text)
		return
	model.animation_player.play("Idle")
	model.animation_player.seek(0.35, true)
	_orbit()
	print("KANE: ", SKIN.id, " variant=", model.armor.get_meta("variant"),
		" bones=", model.skeleton.get_bone_count(), " clips=", model.animation_player.get_animation_list().size(),
		" armor_groups=", model.armor.find_children("*", "MeshInstance3D", true, false).size())

func _orbit() -> void:
	var basis := Basis.from_euler(Vector3(deg_to_rad(pitch), deg_to_rad(yaw + 180.0), 0.0))
	camera.transform = Transform3D(basis, Vector3(0, -0.035, 0) + basis.z * 20)

func _unhandled_input(event: InputEvent) -> void:
	if model.armor == null or model.blade == null:
		return
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		yaw -= event.relative.x * 0.3
		pitch = clampf(pitch - event.relative.y * 0.3, -80, 80)
		_orbit()
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			camera.size = maxf(0.7, camera.size - 0.2)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			camera.size = minf(5, camera.size + 0.2)
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1, KEY_2, KEY_3:
				yaw = {KEY_1: 0.0, KEY_2: 20.0, KEY_3: 180.0}[event.keycode]
				pitch = -12.0
				camera.size = 2.4
				_orbit()
			KEY_SPACE:
				var anim := model.animation_player
				if anim.is_playing():
					anim.pause()
				else:
					anim.play()
			KEY_B:
				model.blade.visible = not model.blade.visible
			KEY_H:
				$Help.visible = not $Help.visible
				$Keys.visible = $Help.visible
