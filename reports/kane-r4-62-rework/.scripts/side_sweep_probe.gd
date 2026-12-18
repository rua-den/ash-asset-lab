extends SceneTree

func _initialize() -> void:
    call_deferred("_verify")

func _verify() -> void:
    var x = load("res://Gallery.tscn").instantiate()
    root.add_child(x)
    await process_frame
    await process_frame
    var actor = x.actor
    var hairs := actor.rig.get_node_or_null("Kane_Hair") as MeshInstance3D
    if hairs == null or hairs.mesh.get_surface_count() != 1 or hairs.get_active_material(0) == null:
        push_error("Missing existing Kane_Hair surface")
        quit(1)
        return
    var ref = JSON.parse_string(FileAccess.get_file_as_string("res://QA/side-sweep-positions.json"))
    var arr := hairs.mesh.surface_get_arrays(0)
    var coords: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
    var indices: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
    if indices.size() / 3 != ref["unchanged_original_triangle_count"]:
        push_error("Existing hair triangle topology unexpectedly changed")
        quit(1)
        return
    var max_mm := 0.0
    for raw in ref.positions:
        var target := Vector3(raw[0],raw[1],raw[2])
        var closest := 9.0
        for P in coords:
            closest = minf(closest,P.distance_to(target))
        max_mm = maxf(max_mm,closest*1000.)
    actor.set_helmet(true)
    var off := not hairs.visible
    actor.set_helmet(false)
    if max_mm > .01 or not off or not hairs.visible:
        push_error("New hairs fail native exact match or original helmet toggle")
        quit(1)
        return
    print(JSON.stringify({"scope":"Actual Godot imported hair mesh, not a rendered screenshot or FPS test.",
        "native_positions_verified": ref.positions.size(), "max_position_error_mm": max_mm, "triangles_original": indices.size()/3,
        "original_helmet_hides_hairs":off}))
    print("SIDE_SWEEP hairs import PASS")
    quit(0)
