extends SceneTree
## Run using godot --headless --path Kane-Godot --script res://QA/test.gd
var view
var actor
var body
var anim: AnimationPlayer
var rig: Skeleton3D
var issues: Array[String] = []
var runs: Array[Dictionary] = []
var ticks := 0
var switches := 0
var step := 0

func _initialize() -> void:
    run.call_deferred()

func verify(ok: bool, message: String) -> void:
    if not ok and message not in issues:
        print("FAIL ", message)
        issues.append(message)

func press(key: Key) -> void:
    for down in [true, false]:
        var event := InputEventKey.new()
        event.pressed = down
        event.keycode = key
        event.physical_keycode = key
        root.push_input(event, true)

func mouse(button: Button) -> void:
    for down in [true, false]:
        var event := InputEventMouseButton.new()
        event.pressed = down
        event.button_index = MOUSE_BUTTON_LEFT
        event.position = button.get_global_rect().get_center()
        root.push_input(event, true)

func wait_ticks(count: int) -> void:
    for n in count:
        await physics_frame

func visible_state(worn: bool) -> void:
    verify(actor.helmet_on == worn and actor.helmet.is_visible_in_tree() == worn, "helmet")
    for piece in actor.HEAD_PARTS:
        verify(rig.get_node(piece).is_visible_in_tree() != worn, "visibility " + str(piece))

func run() -> void:
    view = load("res://Gallery.tscn").instantiate()
    root.add_child(view)
    await process_frame
    await process_frame
    actor = view.actor
    body = view.body
    anim = actor.player
    rig = actor.rig
    print("Engine ", Engine.get_version_info().string)
    print("Viewport ", root.get_visible_rect().size, " controls ", view.mode_button.get_global_rect(), " ", view.tips.get_global_rect())
    verify(root.get_visible_rect().encloses(view.mode_button.get_global_rect()), "button outside viewport")
    verify(root.get_visible_rect().encloses(view.tips.get_global_rect()), "hints outside viewport")
    verify(actor.find_children("*", "Skeleton3D", true, false).size() == 1 and rig.get_bone_count() == 65, "rig")
    verify(rig.get_bone_name(actor.weapon_socket.get_bone_idx()) == "hand_r", "sword anchor")
    verify(actor.helmet.skin == actor.face.skin and actor.helmet.get_node(actor.helmet.skeleton) == rig, "helmet skin")
    verify(view.clips.size() == 45 and anim.has_animation("Sword_Attack"), "clips")
    verify(actor.face.get_blend_shape_count() == 5, "morphs")
    for key in ["Blink_L", "Blink_R", "BrowLift_R", "BrowLift_L", "HalfSmile"]:
        verify(actor.set_expression(key, 0.65), "shape " + key)
        verify(is_equal_approx(actor.face.get_blend_shape_value(actor.face.find_blend_shape_by_name(key)), 0.65), "shape value " + key)
        if key.begins_with("Brow"):
            verify(is_equal_approx(actor.brows.get_blend_shape_value(actor.brows.find_blend_shape_by_name(key)), 0.65), "brow sync")
        actor.set_expression(key, 0)
    for item in rig.get_children():
        if item is MeshInstance3D:
            verify(item.skin != null and item.get_node(item.skeleton) == rig, "skin " + item.name)
            for i in item.mesh.get_surface_count():
                verify(item.get_active_material(i) != null, "surface material " + item.name)
    for mesh in [actor.face, rig.get_node("Kane_Hair")]:
        var mat: StandardMaterial3D = mesh.get_active_material(0)
        verify(mat.albedo_texture != null and mat.albedo_texture.get_size() == Vector2(2048, 2048), "2K texture " + mesh.name)
    verify(actor.resolve_clip("Idle_Loop") == actor.resolve_clip("Idle"), "alias")
    verify(not actor.play_clip("invalid_animation"), "invalid key")
    visible_state(false)
    mouse(view.helm_button)
    visible_state(true)
    mouse(view.helm_button)
    visible_state(false)
    press(KEY_F)
    verify(view.portrait, "portrait")
    press(KEY_RIGHT)
    verify(view.clip_index == 1, "next")
    press(KEY_LEFT)
    verify(view.clip_index == 0, "previous")
    press(KEY_SPACE)
    verify(not anim.is_playing(), "pause")
    press(KEY_H)
    visible_state(true)
    press(KEY_H)
    visible_state(false)
    verify(not anim.is_playing(), "pause survives equipment")
    press(KEY_SPACE)
    verify(anim.is_playing(), "resume")
    press(KEY_M)
    verify(view.smile, "smile")
    press(KEY_HOME)
    press(KEY_F)
    var moving := 0
    for idx in view.clips.size():
        view.set_preview(idx)
        var clip: String = view.clips[idx]
        var motion := anim.get_animation(clip)
        var length := motion.length
        var last := Vector3.ZERO
        var travel := 0.0
        verify(anim.current_animation == clip, "play " + clip)
        verify(actor.blade.visible == clip.begins_with("Sword_"), "sword " + clip)
        if clip in ["Walk", "Sprint", "Idle", "Jump"]:
            verify(motion.loop_mode != Animation.LOOP_NONE, "loop " + clip)
        for frame in range(roundi(30.0 * length) + 1):
            var pos := minf(length - 0.0005, float(frame) / 30.0)
            anim.seek(pos, true)
            anim.advance(0.0)
            var hand := rig.get_bone_global_pose(rig.find_bone("hand_r")).origin
            if frame == 0:
                last = hand
            travel = maxf(travel, last.distance_to(hand))
            for bone in rig.get_bone_count():
                var pose := rig.get_bone_global_pose(bone)
                verify(pose.is_finite() and pose.origin.length() < 16.0, "bone " + clip)
            if frame % 8 == 0:
                var hp := rig.get_bone_global_pose(actor.head_bone)
                var before := anim.current_animation_position
                for worn in [true, false]:
                    actor.set_helmet(worn)
                    visible_state(worn)
                    verify(anim.current_animation == clip and is_equal_approx(before, anim.current_animation_position), "time " + clip)
                    verify(rig.get_bone_global_pose(actor.head_bone).is_equal_approx(hp), "head " + clip)
                    switches += 1
                view.update_camera()
                var towards: Vector3 = (actor.face_target() - view.camera.global_position).normalized()
                verify(towards.dot(-view.camera.global_basis.z)>0.999, "camera " + clip)
            ticks += 1
        if travel > 0.001:
            moving += 1
        if clip in ["Walk", "Sprint", "Roll", "Sword_Attack", "Jump_Start"]:
            verify(travel > 0.045, "movement " + clip)
        runs.append({"clip":clip, "seconds":snappedf(length, 0.001), "loop":motion.loop_mode != Animation.LOOP_NONE, "hand_motion_m":snappedf(travel, 0.0001)})
    verify(moving >= 40, "motion")
    print("Rig ", rig.get_bone_count(), " clips ", view.clips.size(), " samples ", ticks, " helmet changes ", switches, " hand motion ", moving)
    view.set_preview(view.clips.find("Sword_Attack"))
    anim.seek(0.48, true)
    await process_frame
    await process_frame
    var hand_pose := rig.global_transform * rig.get_bone_global_pose(rig.find_bone("hand_r"))
    verify(actor.weapon_socket.global_position.distance_to(hand_pose.origin) < 0.02, "weapon follows hand")
    verify(absf(actor.blade.global_position.distance_to(hand_pose.origin) - 0.098) < 0.02, "grip")
    anim.seek(anim.current_animation_length - 0.035, true)
    anim.advance(0.05)
    await process_frame
    verify(anim.current_animation == "Sword_Attack" and anim.is_playing(), "repeat one shot in gallery")
    view.set_preview(view.clips.find("Hit_Head"))
    await wait_ticks(38)
    verify(anim.is_playing() and anim.current_animation == "Hit_Head" and anim.current_animation_position < 0.38, "studio replay")
    press(KEY_TAB)
    await wait_ticks(6)
    verify(view.playing and body.is_on_floor() and body.accepting_input, "controller enabled")
    press(KEY_H)
    visible_state(true)
    press(KEY_H)
    visible_state(false)
    press(KEY_J)
    verify(body.action == "Sword_Attack" and actor.blade.visible, "slash")
    press(KEY_K)
    verify(body.action == "Sword_Attack", "prevent simultaneous roll")
    await wait_ticks(84)
    verify(anim.current_animation == "Idle" and not actor.blade.visible, "recover")
    press(KEY_K)
    var origin: Vector3 = body.position
    await wait_ticks(74)
    var roll_distance: float = body.position.distance_to(origin)
    verify(roll_distance > 2.1 and body.action.is_empty(), "roll travel")
    press(KEY_SPACE)
    var peak := 0.0
    for n in 62:
        await physics_frame
        peak = maxf(peak, body.position.y)
    verify(peak > 0.60 and body.is_on_floor() and body.action.is_empty(), "jump and landing")
    var before_move: Vector3 = body.position
    for down in [true, false]:
        var event := InputEventKey.new()
        event.pressed = down
        event.keycode = KEY_W
        event.physical_keycode = KEY_W
        Input.parse_input_event(event)
        Input.flush_buffered_events()
        await wait_ticks(24 if down else 10)
    var walked: float = before_move.distance_to(body.position)
    verify(walked > 0.38, "walk from W")
    before_move = body.position
    for down in [true, false]:
        for k in [KEY_SHIFT, KEY_D]:
            var event := InputEventKey.new()
            event.pressed = down
            event.keycode = k
            event.physical_keycode = k
            Input.parse_input_event(event)
            Input.flush_buffered_events()
        await wait_ticks(24 if down else 16)
    var ran: float = before_move.distance_to(body.position)
    verify(ran > walked * 1.9, "sprint")
    print("Walk %.3f m | sprint %.3f m | roll %.3f m | jump %.3f m" % [walked, ran, roll_distance, peak])
    press(KEY_TAB)
    await process_frame
    verify(not view.playing and not body.accepting_input, "switch to studio")
    var other = load("res://KaneR4/Kane.tscn").instantiate()
    root.add_child(other)
    other.set_helmet(true)
    other.play_clip("Sprint_Loop")
    visible_state(false)
    verify(other.helmet_on and anim.current_animation == "Idle" and other.player.current_animation == "Sprint", "independent instances")
    other.free()
    var report := {"engine":Engine.get_version_info().string,"status":"PASS" if issues.is_empty() else "FAIL", "issues":issues, "clips":runs,"samples":ticks,"bone_count":rig.get_bone_count(),"helmet_switches":switches,"jump_height_m":peak,"walk_m":walked,"sprint_m":ran,"roll_m":roll_distance,"hand_motion_clips":moving}
    if "--record" in OS.get_cmdline_user_args():
        var file := FileAccess.open("res://QA/results.json",FileAccess.WRITE)
        file.store_string(JSON.stringify(report,"  "))
        file.close()
    print("KANE R4 ", report.status, " ", issues)
    quit(0 if issues.is_empty() else 1)
