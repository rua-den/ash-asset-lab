extends SceneTree
## Independently inspect the invoked F5 meshes, not just scene paths. Linux + Godot 4.8 headless.
var bad := []
func _initialize() -> void:
    check.call_deferred()
func check() -> void:
    var gallery: Node = load("res://Gallery.tscn").instantiate()
    root.add_child(gallery)
    await process_frame
    var new_actor: Node = gallery.actor
    var path: String = new_actor.get_node("Model").scene_file_path
    if not path.contains("Rework"):
        bad.append("F5 points elsewhere " + path)
    print("F5 asset: ", path)
    var old: Node = load("res://KaneR4/Kane-R4.glb").instantiate() if ResourceLoader.exists("res://KaneR4/Kane-R4.glb") else null
    var diffs := 0
    var geom := {}
    for name_ in ["Kane_Blackened_Plate", "Kane_Face", "Kane_Hair", "Kane_Wisps"]:
        var new_mesh: Mesh = new_actor.rig.get_node(name_).mesh
        var a := new_mesh.get_aabb()
        var n := new_mesh.get_faces().size() / 3
        if not a.size.is_finite() or a.size.length() < 0.05 or n < 1000:
            bad.append("invalid mesh " + name_)
        if old != null:
            var old_mesh: Mesh = old.find_child(name_, true, false).mesh
            var b := old_mesh.get_aabb()
            var err := a.position.distance_to(b.position) + a.end.distance_to(b.end)
            if err > 0.0008:
                diffs += 1
            geom[name_] = {"tri":n,"old_tri":old_mesh.get_faces().size()/3,"bounds_change_m":err}
        else:
            geom[name_] = {"tri":n,"height":a.size.y}
    if old != null and diffs < 3:
        bad.append("rework not visible in native imported bounds")
    print("Native Bounds: ", JSON.stringify(geom))
    print("REWORK geometry ","PASS" if bad.is_empty() else "FAIL"," ",bad)
    if old:old.free()
    quit(0 if bad.is_empty() else 1)
