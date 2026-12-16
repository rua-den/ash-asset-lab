"""Prove the exact front material routes are present after Godot 4 import."""
extends SceneTree

func _initialize() -> void:
	call_deferred("check")

func fail(s:String) -> void:
	printerr("FRONT_RUNTIME_FAIL ",s)
	quit(1)

func find_mesh(n:Node, k:String) -> MeshInstance3D:
	if n.name==k and n is MeshInstance3D:return n as MeshInstance3D
	for c in n.get_children():
		var found:=find_mesh(c,k)
		if found:return found
	return null

func check() -> void:
	var a:=OS.get_cmdline_user_args()
	if a.size()!=2 or FileAccess.get_sha256(a[0])!=a[1]:
		return fail("missing or inexact GLB")
	var s:=GLTFState.new()
	var f:=GLTFDocument.new()
	if f.append_from_file(a[0],s)!=OK:return fail("read GLB")
	var k:=f.generate_scene(s)
	if k==null:return fail("instantiate GLB")
	root.add_child(k)
	var wants:Dictionary={
		"K_Hood":{"K_Front_WineOuter":true,"K_Brass":false},
		"K_Mantle":{"K_Front_WineOuter":true,"K_Front_BoundEdging":false},
		"K_MantleLap":{"K_Front_WineOuter":true,"K_Front_BoundEdging":false},
		"K_Collar":{"K_Front_WineOuter":true,"K_Brass":false},
		"K_Tailoring":{"K_Front_Bodice":true,"K_Front_BodiceSide":true,
			"K_Front_BodiceCenter":true,"K_Front_TailoringThread":false},
		"K_Filigree":{"K_Front_CrossThread":false,"K_Brass":false},
		"K_Outfit":{"K_Front_Charcoal":true},
		"K_Cape":{"K_Wine":true},
		"K_Belt":{"K_Brass":false,"K_Leather":false},
		"K_Wraps":{"K_Ivory":false,"K_LinenEdge":false}
	}
	for ob in wants:
		var mesh:=find_mesh(k,ob)
		if mesh==null:return fail("missing mesh "+ob)
		var observed:={}
		for j in range(mesh.mesh.get_surface_count()):
			var mat:=mesh.mesh.surface_get_material(j)
			if mat==null:continue
			if not mat is StandardMaterial3D:return fail("bad runtime material")
			observed[mat.resource_name]=mat
		for name in wants[ob]:
			if not observed.has(name):return fail("missing "+ob+"/"+name+" "+str(observed.keys()))
			var m:StandardMaterial3D=observed[name]
			if wants[ob][name] and (m.albedo_texture==null or m.albedo_texture.get_width()<512):
				return fail("missing embedded cloth image")
			if name.begins_with("K_Front_") and (m.metallic!=0 or m.roughness<.78):
				return fail("metallic or insufficient roughness "+name)
		if ob in ["K_Cape","K_Belt","K_Wraps"]:
			for name in observed:
				if String(name).begins_with("K_Front_"):return fail("recolored an out-of-scope surface")
	print("FRONT_RUNTIME_MATERIAL_ROUTE_OK ",a[1]," ",wants.size()," verified garment/control meshes")
	quit()
