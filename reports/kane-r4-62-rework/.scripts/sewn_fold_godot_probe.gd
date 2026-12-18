extends SceneTree

func _initialize() -> void:
    call_deferred("_probe")

func _bad(message: String) -> void:
    push_error(message)
    quit(1)

func _key(x: Vector3) -> Vector3i:
    return Vector3i(roundi(x.x * 1000000.), roundi(x.y * 1000000.), roundi(x.z * 1000000.))

func _probe() -> void:
    var scene = load("res://Gallery.tscn").instantiate()
    root.add_child(scene)
    await process_frame
    await process_frame
    var actor = scene.actor
    var rig: Skeleton3D = actor.rig
    var mesh := rig.find_child("Kane_OathRaised", true, false) as MeshInstance3D
    var stock := rig.find_child("Kane_Blackened_Plate", true, false) as MeshInstance3D
    if not mesh or not stock or mesh.get_parent() != rig or rig.get_bone_count() != 65 or mesh.skin.get_bind_count() != 65:
        _bad("Expected optional original-skeleton Oath fold.")
        return
    if mesh.mesh.get_surface_count() != 1 or mesh.get_active_material(0).resource_name != "Kane_Oxblood":
        _bad("Extra draw may only reference the original Oxblood material.")
        return
    for i in range(65):
        if mesh.skin.get_bind_name(i) != stock.skin.get_bind_name(i) or not mesh.skin.get_bind_pose(i).is_equal_approx(stock.skin.get_bind_pose(i)):
            _bad("Supplement must use every exact original bind name and pose.")
            return
    var arr := mesh.mesh.surface_get_arrays(0)
    var old: Array
    for k in range(stock.mesh.get_surface_count()):
        if stock.get_active_material(k).resource_name == "Kane_Oxblood":
            old = stock.mesh.surface_get_arrays(k)
            break
    if old.is_empty() or old[Mesh.ARRAY_INDEX].size() / 3 != 2944:
        _bad("All 2,944 original Oxblood cloth/standard triangles must remain available.")
        return
    var a: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
    var b: PackedInt32Array = arr[Mesh.ARRAY_BONES]
    var w: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
    var pr = JSON.parse_string(FileAccess.get_file_as_string("res://QA/raised-fold-witness.json"))
    if arr[Mesh.ARRAY_INDEX].size() / 3 != pr.triangles or b.size() != a.size() * 4:
        _bad("Supplement triangle count, joints or indices changed on import.")
        return
    var grid: Dictionary = {}
    for i in range(pr.mesh_positions.size()):
        var p: Array = pr.mesh_positions[i]
        grid[_key(Vector3(p[0], p[1], p[2]))] = true
    for i in range(a.size()):
        if not grid.has(_key(a[i])):
            _bad("Expected registered Blender rest mesh at each Godot vertex.")
            return
        var s := 0.0
        for j in range(4):
            var k := i*4+j
            s += w[k]
            if w[k] > 0.00001 and mesh.skin.get_bind_name(b[k]) not in [StringName("Head"), StringName("spine_03")]:
                _bad("Supplement skinning may only use original Head/spine_03.")
                return
        if absf(s - 1.0) > 0.0001:
            _bad("Expected normalized imported fold skin weights.")
            return
    var checks := 0
    var player: AnimationPlayer = actor.player
    var dense := []
    for label in ["Idle_Loop","Walk_Loop","Sprint_Loop","Sword_Attack","Punch_Cross","Jump_Start","Jump_Land","Roll","Pistol_Aim_Down","Death01","Sitting_Exit"]:
        var key: String = actor.resolve_clip(label)
        if key == "":
            _bad("Expected dense motion QA clip " + label)
            return
        dense.append(key)
    for tag in player.get_animation_list():
        player.play(tag)
        var duration := player.get_animation(tag).length
        var ts := [0.14, 0.5, 0.86]
        if tag in dense:
            ts.append_array([.025, .14375, .2625, .38125, .5, .61875, .7375, .85625, .975])
        for t in ts:
            player.seek(duration*float(t),true)
            for wearing in [false,true]:
                actor.set_helmet(wearing)
                if mesh.visible == wearing or not stock.visible or actor.helmet.visible != wearing:
                    _bad("Visibility drift: stock scarf must stay visible and only the added roll hides under helmet.")
                    return
                checks += 1
    if checks != 468:
        _bad("Expected all 468 independently chosen helmet/pose checks.")
        return
    print(JSON.stringify({"scope":"Actual Godot ArrayMesh, original material and skin, no framebuffer or FPS interpretation.",
        "verified_original_Oxblood_triangles":old[Mesh.ARRAY_INDEX].size()/3,"supplement_triangles":arr[Mesh.ARRAY_INDEX].size()/3,
        "runtime_mesh_vertices":a.size(),"original_joint_count":rig.get_bone_count(),"helmet_pose_checks":checks}))
    print("SEWN exposed-only cuff import/toggle scope PASS")
    quit(0)
