extends CharacterBody3D
## Optional keyboard demo. For an existing game instantiate Kane.tscn under its controller.
@export var accepting_input := true
@export var walk_speed := 1.55
@export var run_speed := 5.3
@export var jump_speed := 5.1
@export var gravity := 14.6
@onready var actor = $Kane
var action := ""
var remaining := 0.0
var roll_vector := Vector3.ZERO
var airborne := false

func set_active(enabled: bool) -> void:
    accepting_input = enabled
    velocity = Vector3.ZERO
    action = ""
    remaining = 0.0
    airborne = false
    actor.play_clip("Idle", 0.0, true)

func _unhandled_key_input(event: InputEvent) -> void:
    if not accepting_input or not event.is_pressed() or event.is_echo():
        return
    match event.keycode:
        KEY_H: actor.set_helmet(not actor.helmet_on)
        KEY_J: request_motion("Sword_Attack")
        KEY_K: request_motion("Roll")
        KEY_SPACE: request_motion("Jump")

func request_motion(clip: String) -> bool:
    if not accepting_input or remaining > 0.0 or not is_on_floor() or airborne:
        return false
    if clip == "Jump":
        velocity.y = jump_speed
        airborne = true
        actor.play_clip("Jump_Start", 0.065, true, 2.5)
        return true
    if clip not in ["Roll", "Sword_Attack"]:
        return false
    action = clip
    var speed := 1.45 if clip == "Roll" else 1.24
    actor.play_clip(clip, 0.08, true, speed)
    remaining = actor.player.current_animation_length / speed
    roll_vector = actor.global_basis.z.normalized()
    return true

func input_direction() -> Vector3:
    var x := float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
    var z := float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W))
    var camera := get_viewport().get_camera_3d()
    var back := camera.global_basis.z if camera else Vector3.BACK
    back.y = 0.0
    back = back.normalized()
    return (Vector3.UP.cross(back) * x + back * z).normalized()

func _physics_process(dt: float) -> void:
    if not accepting_input:
        return
    step_motion(dt, input_direction(), Input.is_key_pressed(KEY_SHIFT))

func step_motion(dt: float, direction: Vector3, sprinting: bool) -> void:
    remaining = maxf(0.0, remaining - dt)
    if remaining <= 0.0:
        action = ""
    var speed := run_speed if sprinting else walk_speed
    var wish := direction.limit_length() * speed
    if action == "Roll":
        wish = roll_vector * 3.15
    elif not action.is_empty():
        wish = Vector3.ZERO
    elif direction.length_squared() > 0.001:
        var yaw := atan2(direction.x, direction.z) - global_rotation.y
        actor.rotation.y = lerp_angle(actor.rotation.y, yaw, 1.0 - exp(-18.0 * dt))
    velocity.x = move_toward(velocity.x, wish.x, 34 * dt)
    velocity.z = move_toward(velocity.z, wish.z, 34 * dt)
    velocity.y -= gravity * dt
    move_and_slide()
    if not is_on_floor():
        airborne = true
        if velocity.y < 1.9 and action == "":
            actor.play_clip("Jump", 0.09)
    elif airborne:
        airborne = false
        actor.play_clip("Jump_Land", 0.065, true, 2.5)
        action = "Land"
        remaining = 0.135
    elif action == "":
        if direction.length_squared() < 0.001:
            actor.play_clip("Idle")
        else:
            actor.play_clip("Sprint" if sprinting else "Walk")
