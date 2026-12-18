extends SceneTree

func _initialize() -> void:
    call_deferred("_probe")

func _probe() -> void:
    var root_scene = load("res://Gallery.tscn").instantiate()
    root.add_child(root_scene)
    await process_frame
    await process_frame
    var face: MeshInstance3D = root_scene.actor.face
    var glint_surface := -1
    for i in range(face.mesh.get_surface_count()):
        var mat := face.get_active_material(i)
        if mat != null and mat.resource_name == "Kane_Glint":
            glint_surface = i
            break
    if glint_surface < 0:
        push_error("Missing original Kane_Glint surface")
        quit(1)
        return
    var arrays := face.mesh.surface_get_arrays(glint_surface)
    var got: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
    var baseline = JSON.parse_string(FileAccess.get_file_as_string("res://QA/orbit-positions.json"))
    if got.size() != 80 or baseline["native_ready_gltf_positions"].size() != 80:
        push_error("Expected all 80 real glint vertices")
        quit(1)
        return
    var max_dist := 0.0
    for P in baseline["native_ready_gltf_positions"]:
        var target := Vector3(P[0], P[1], P[2])
        var closest := 1.0
        for x in got:
            closest = minf(closest, x.distance_to(target))
        max_dist = maxf(max_dist, closest)
    if max_dist > 0.00010 or face.get_blend_shape_count() != 5:
        push_error("Unexpected eye rest geometry or original face morph count")
        quit(1)
        return
    print(JSON.stringify({"vertex_count":got.size(), "max_native_to_imported_position_error_m":max_dist, "scoped_surface":glint_surface, "face_morph_count":face.get_blend_shape_count(), "scope":"Actual imported Godot ArrayMesh, not an image or FPS test."}))
    print("ORBIT eye mesh native import PASS")
    quit(0)
