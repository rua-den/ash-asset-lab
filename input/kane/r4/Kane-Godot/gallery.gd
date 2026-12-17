extends Node3D
## Studio and test court. Everything here is optional when reusing KaneR4/.
const FEATURED := ["Idle", "Walk", "Sprint", "Sword_Idle", "Sword_Attack", "Roll", "Jump_Start", "Jump", "Jump_Land", "Punch_Cross", "Dance"]
const GOLD := Color("e3b57b")
const IVORY := Color("faf0dd")
const MUTED := Color("b4bdc8")
@onready var body = $Player
@onready var actor = $Player/Kane
@onready var anim: AnimationPlayer = actor.player
var camera := Camera3D.new()
var ui := CanvasLayer.new()
var hud := Control.new()
var mode_button: Button
var helm_button: Button
var face_button: Button
var pause_button: Button
var clip_label: Label
var status_label: Label
var tips: Label
var transport := HBoxContainer.new()
var clips: Array[String] = []
var clip_index := 0
var yaw := 0.235
var elevation := 0.075
var distance := 3.1
var portrait := false
var playing := false
var paused := false
var turning := false
var smile := false
var dais := Node3D.new()
var range_floor := Node3D.new()

func _ready() -> void:
    stage()
    for name_hint in FEATURED:
        var key: String = actor.resolve_clip(name_hint)
        if not key.is_empty():
            clips.append(key)
    for key in anim.get_animation_list():
        if key != &"RESET" and not clips.has(key):
            clips.append(key)
    build_ui()
    home()
    update_camera()

func metal(color: String, metallic: float, roughness: float) -> StandardMaterial3D:
    var mat := StandardMaterial3D.new()
    mat.albedo_color = Color(color)
    mat.metallic = metallic
    mat.roughness = roughness
    return mat

func put(parent: Node, mesh: Mesh, mat: Material, pos: Vector3) -> void:
    var piece := MeshInstance3D.new()
    piece.mesh = mesh
    piece.material_override = mat
    piece.position = pos
    parent.add_child(piece)

func ring(parent: Node, radius: float, width: float, y: float, mat: Material) -> void:
    var band := TorusMesh.new()
    band.inner_radius = radius - width
    band.outer_radius = radius + width
    band.rings = 144
    band.ring_segments = 6
    put(parent, band, mat, Vector3(0, y, 0))

func stage() -> void:
    var world := WorldEnvironment.new()
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color("151c29")
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("d5e2ff")
    env.ambient_light_energy = 0.56
    env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    world.environment = env
    add_child(world)
    for source in [[Vector3(-3, 4, 4), "ffe2ca", 1.52], [Vector3(3, 1.5, 2), "bed5ff", 0.72], [Vector3(2.6, 1.8, -3), "ff9953", 2.25], [Vector3(-1, 3, -4), "9ecaff", 1.24]]:
        var light := DirectionalLight3D.new()
        light.light_color = Color(source[1])
        light.light_energy = source[2]
        light.shadow_enabled = source[0].x == -3.0
        light.directional_shadow_max_distance = 22.0
        add_child(light)
        light.position = source[0]
        light.look_at(Vector3.ZERO)
    var floor_body := StaticBody3D.new()
    var collider := CollisionShape3D.new()
    collider.shape = WorldBoundaryShape3D.new()
    floor_body.add_child(collider)
    add_child(floor_body)
    add_child(dais)
    add_child(range_floor)
    var base := CylinderMesh.new()
    base.top_radius = 1.57
    base.bottom_radius = 1.61
    base.height = 0.084
    base.radial_segments = 144
    put(dais, base, metal("2c3543", 0.26, 0.62), Vector3(0, -0.042, 0))
    var brass := metal("bd8851", 0.69, 0.40)
    for r in [1.26, 1.31, 1.55]:
        ring(dais, r, 0.004, -0.001, brass)
    var plain := PlaneMesh.new()
    plain.size = Vector2(120, 120)
    put(range_floor, plain, metal("232d38", 0.09, 0.82), Vector3.ZERO)
    var line := BoxMesh.new()
    line.size = Vector3(0.017, 0.002, 120)
    var paving := metal("3b4959", 0.16, 0.61)
    var cross_line := BoxMesh.new()
    cross_line.size = Vector3(120, 0.002, 0.017)
    for i in range(-30, 31):
        put(range_floor, line, paving, Vector3(2 * i, 0, 0))
        put(range_floor, cross_line, paving, Vector3(0, 0, 2 * i))
    for r in [2, 2.07, 6, 10]:
        ring(range_floor, r, 0.013, 0.001, brass)
    add_child(camera)
    camera.make_current()
    camera.near = 0.025
    camera.far = 150

func caption(parent: Control, words: String, size: int, tint: Color) -> Label:
    var label := Label.new()
    label.text = words
    label.add_theme_font_size_override("font_size", size)
    label.add_theme_color_override("font_color", tint)
    label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
    label.add_theme_constant_override("shadow_offset_y", 2)
    parent.add_child(label)
    return label

func btn(parent: Control, words: String, callback: Callable) -> Button:
    var b := Button.new()
    b.text = words
    b.focus_mode = Control.FOCUS_NONE
    b.custom_minimum_size = Vector2(48, 44)
    b.add_theme_font_size_override("font_size", 17)
    b.add_theme_color_override("font_color", IVORY)
    b.add_theme_color_override("font_hover_color", GOLD)
    for state in ["normal", "hover", "pressed"]:
        var box := StyleBoxFlat.new()
        box.bg_color = Color("111823eb") if state == "normal" else Color("332b25ef")
        box.border_color = Color("465164") if state == "normal" else GOLD
        box.set_border_width_all(1)
        box.set_corner_radius_all(5)
        box.content_margin_left = 16
        box.content_margin_right = 16
        b.add_theme_stylebox_override(state, box)
    b.pressed.connect(callback)
    parent.add_child(b)
    return b

func build_ui() -> void:
    add_child(ui)
    ui.add_child(hud)
    hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
    var left := VBoxContainer.new()
    hud.add_child(left)
    left.position = Vector2(46, 37)
    caption(left, "A S H   /   R E Q U I E M", 15, GOLD)
    caption(left, "KANE", 54, IVORY)
    caption(left, "Blackened Plate    /    R4", 19, MUTED)
    var right := VBoxContainer.new()
    hud.add_child(right)
    right.anchor_left = 1
    right.anchor_right = 1
    right.offset_left = -246
    right.offset_right = -46
    right.offset_top = 40
    right.add_theme_constant_override("separation", 10)
    mode_button = btn(right, "", switch_mode)
    helm_button = btn(right, "", toggle_helm)
    face_button = btn(right, "", toggle_face)
    hud.add_child(transport)
    transport.add_theme_constant_override("separation", 10)
    transport.anchor_top = 1
    transport.anchor_bottom = 1
    transport.offset_left = 46
    transport.offset_top = -150
    transport.offset_bottom = -102
    btn(transport, "‹", change.bind(-1))
    pause_button = btn(transport, "Dừng", pause_resume)
    btn(transport, "›", change.bind(1))
    clip_label = caption(transport, "", 21, IVORY)
    tips = caption(hud, "", 18, MUTED)
    tips.anchor_top = 1
    tips.anchor_bottom = 1
    tips.offset_left = 46
    tips.offset_top = -68
    tips.offset_bottom = -28
    status_label = caption(hud, "", 20, GOLD)
    status_label.anchor_top = 1
    status_label.anchor_bottom = 1
    status_label.offset_left = 46
    status_label.offset_top = -120
    status_label.offset_bottom = -78

func refresh_ui() -> void:
    mode_button.text = "Tab    Xem mẫu" if playing else "Tab    Chơi thử"
    helm_button.text = "H    Tháo mũ" if actor.helmet_on else "H    Đội mũ"
    face_button.text = "F    Toàn thân" if portrait else "F    Cận mặt"
    face_button.visible = not playing
    transport.visible = not playing
    status_label.visible = playing
    clip_label.text = "   %02d / %02d     %s" % [clip_index + 1, clips.size(), clips[clip_index].replace("_", " ")]
    pause_button.text = "Phát" if paused else "Dừng"
    if playing:
        tips.text = "W A S D   Di chuyển     Shift   Chạy     Space   Nhảy     J   Chém     K   Lăn     Kéo chuột   Xoay     Home   Về giữa"
    else:
        tips.text = "←  →   Đổi động tác     Space   Dừng / phát     Kéo   Xoay     Cuộn   Zoom     R   Tự xoay     B   Chớp mắt     M   Cười     Home   Đặt lại"

func set_preview(index: int) -> void:
    clip_index = posmod(index, clips.size())
    paused = false
    actor.auto_blink = true
    actor.play_clip(clips[clip_index], 0.0, true)
    anim.advance(0.0)
    refresh_ui()

func change(direction: int) -> void:
    if not playing:
        set_preview(clip_index + direction)

func pause_resume() -> void:
    if playing:
        return
    paused = not paused
    actor.auto_blink = not paused
    if paused:
        anim.pause()
    else:
        anim.play()
    refresh_ui()

func toggle_helm() -> void:
    actor.set_helmet(not actor.helmet_on)
    refresh_ui()

func toggle_face() -> void:
    if playing:
        return
    portrait = not portrait
    distance = 0.79 if portrait else 3.1
    elevation = 0.035 if portrait else 0.075
    refresh_ui()
    update_camera()

func home() -> void:
    body.position = Vector3.ZERO
    actor.rotation = Vector3.ZERO
    body.set_active(playing)
    actor.set_helmet(false)
    actor.set_expression("HalfSmile", 0.0)
    actor.set_expression("BrowLift_L", 0.0)
    actor.auto_blink = true
    paused = false
    smile = false
    portrait = false
    turning = false
    distance = 4.1 if playing else 3.1
    elevation = 0.29 if playing else 0.075
    yaw = PI if playing else 0.235
    dais.visible = not playing
    range_floor.visible = playing
    if not playing:
        set_preview(0)
    refresh_ui()

func switch_mode() -> void:
    var keep_helmet: bool = actor.helmet_on
    playing = not playing
    home()
    actor.set_helmet(keep_helmet)
    refresh_ui()
    update_camera()

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_TAB: switch_mode()
            KEY_HOME: home()
            KEY_H:
                if playing:
                    return # Player handles the physical key.
                toggle_helm()
            KEY_F: toggle_face()
            KEY_SPACE: pause_resume()
            KEY_LEFT: change(-1)
            KEY_RIGHT: change(1)
            KEY_R: turning = not turning and not playing
            KEY_B: actor.blink()
            KEY_M:
                smile = not smile
                actor.set_expression("HalfSmile", 0.92 if smile else 0.0)
                actor.set_expression("BrowLift_L", 0.36 if smile else 0.0)
    if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
        turning = false
        yaw -= event.relative.x * 0.006
        elevation = clampf(elevation + event.relative.y * 0.0035, -0.14, 1.16)
    if event is InputEventMouseButton and event.pressed:
        var low := 1.9 if playing else (0.48 if portrait else 1.2)
        if event.button_index == MOUSE_BUTTON_WHEEL_UP:
            distance = maxf(low, distance / 1.12)
        if event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
            distance = minf(8.0 if playing else 5.0, distance * 1.12)

func update_camera() -> void:
    var target: Vector3 = body.global_position + Vector3(0, 0.86, 0)
    if portrait:
        target = actor.face_target()
    elif not playing and clips[clip_index].ends_with("_RM"):
        var ref: Vector3 = actor.rig.global_transform * actor.rig.get_bone_global_pose(0).origin
        target.x = ref.x
        target.z = ref.z
    camera.fov = 49.0 if playing else (34.0 if portrait else 43.5)
    var shot_distance := distance
    if not playing and not portrait and clips[clip_index].begins_with("Sword_"):
        target.y += 0.30
        shot_distance *= 1.27
    camera.global_position = target + Vector3(sin(yaw) * cos(elevation), sin(elevation), cos(yaw) * cos(elevation)) * shot_distance
    camera.global_position.y = maxf(0.08, camera.global_position.y)
    camera.look_at(target)

func _process(delta: float) -> void:
    if not playing and not paused and not anim.is_playing():
        actor.play_clip(clips[clip_index], 0.0, true)
    if turning:
        yaw += delta * 0.46
    if playing:
        status_label.text = "SÂN TẬP     /     " + String(anim.current_animation).replace("_", " ")
        if maxf(absf(body.position.x), absf(body.position.z)) > 54.0:
            body.position = Vector3.ZERO
        if actor.helmet_on != helm_button.text.contains("Tháo"):
            refresh_ui()
    update_camera()
