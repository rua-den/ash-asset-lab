extends SceneTree

func _initialize() -> void:
    call_deferred("_verify")

func _verify() -> void:
    var x = load("res://Gallery.tscn").instantiate()
    root.add_child(x)
    await process_frame
    await process_frame
    var ob := x.actor.rig.get_node_or_null("Kane_Hair") as MeshInstance3D
    if ob == null or ob.mesh.get_surface_count() != 1:
        push_error("Missing original Kane_Hair single mesh surface")
        quit(1)
        return
    var mat := ob.get_active_material(0) as BaseMaterial3D
    if mat == null or not mat.vertex_color_use_as_albedo or mat.vertex_color_is_srgb:
        push_error("Godot did not activate linear base tint from importing COLOR_0")
        quit(1)
        return
    var ref = JSON.parse_string(FileAccess.get_file_as_string("res://QA/ash-runtime-witness.json"))
    var surface: Array = ob.mesh.surface_get_arrays(0)
    var vc: PackedColorArray = surface[Mesh.ARRAY_COLOR]
    var pos: PackedVector3Array = surface[Mesh.ARRAY_VERTEX]
    var idx: PackedInt32Array = surface[Mesh.ARRAY_INDEX]
    if vc.size() != pos.size() or idx.size() / 3 != 29720:
        push_error("Godot changed surface contract")
        quit(1)
        return
    var by: Dictionary = {}
    for j in range(pos.size()):
        if by.has(pos[j]):
            var a: Color = by[pos[j]]
            if absf(a.r-vc[j].r)+absf(a.g-vc[j].g)+absf(a.b-vc[j].b) > 0.00005:
                push_error("UV split disobeys color parity")
                quit(1)
                return
        by[pos[j]] = vc[j]
    var max_error := 0.0
    var points_changed := 0
    for c: Color in by.values():
        if c.r < .99997 or c.g < .99997 or c.b < .99997:
            points_changed += 1
    for j in range(ref.positions.size()):
        var a: Array = ref.positions[j]
        var want := Vector3(a[0],a[1],a[2])
        if not by.has(want):
            push_error("Native hair point missing")
            quit(1)
            return
        var c: Color = by[want]
        var p: Array = ref.linear[j]
        max_error = maxf(max_error,maxf(absf(c.r-p[0]),maxf(absf(c.g-p[1]),absf(c.b-p[2]))))
    if max_error > 0.00405 or points_changed != ref.positions.size():
        push_error("Incorrect per-vertex linear color, measured error: " + str(max_error))
        quit(1)
        return
    print(JSON.stringify({"scope":"Actual Godot imported vertex colors and material setting; not a pixel or performance measurement.", "native_points":ref.positions.size(),"unique_colored_positions_observed":points_changed,"max_linear_color_error_including_import_quantization":max_error,"single_surface":true,"same_geometry_triangles":idx.size()/3,"linear_color_amplifies_material_albedo":mat.vertex_color_use_as_albedo}))
    print("ASH HAIR linear vertex color PASS")
    quit(0)
