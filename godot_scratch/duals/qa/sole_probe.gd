extends SceneTree
func _initialize(): call_deferred("_run")
func _run():
	var args := OS.get_cmdline_user_args()
	var scene := (load("res://duals/dual_view.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	await process_frame
	scene.running=false
	var sk: Skeleton3D=scene.skeleton
	var mesh: MeshInstance3D=sk.find_child("Kane_Blackened_Plate",true,false)
	var ids: Array=[]
	var labels: Array=[]
	for i in mesh.skin.get_bind_count():
		var idx:=sk.find_bone(mesh.skin.get_bind_name(i))
		if idx < 0: idx=mesh.skin.get_bind_bone(i)
		if idx < 0: quit(3);return
		ids.append(idx)
		labels.append(str(sk.get_bone_name(idx)))
	var picked: Array=[]
	for j in mesh.mesh.get_surface_count():
		var surf:=mesh.mesh.surface_get_arrays(j)
		var verts: PackedVector3Array=surf[Mesh.ARRAY_VERTEX]
		var bis: PackedInt32Array=surf[Mesh.ARRAY_BONES]
		var ws: PackedFloat32Array=surf[Mesh.ARRAY_WEIGHTS]
		var k: int=bis.size()/verts.size()
		for v in verts.size():
			var mass := {"l":0.0,"r":0.0}
			for k2 in k:
				var tag: String=labels[bis[v*k+k2]]
				if tag.begins_with("foot_") or tag.begins_with("ball_"):
					mass[tag.right(1)]+=ws[v*k+k2]
			for side in ["l","r"]:
				if mass[side]<.4: continue
				var idxs: Array=[]
				for k2 in k:
					if ws[v*k+k2]<.001:continue
					idxs.append([bis[v*k+k2],ws[v*k+k2]])
				picked.append([side,verts[v],idxs])
	var out: Array=[]
	for f in range(38*2,76*2+1):
		var t:=float(f)/2
		scene.set_review_frame(t)
		var xf: Array=[]
		for bi in ids.size():
			xf.append(sk.global_transform*sk.get_bone_global_pose(ids[bi])*mesh.skin.get_bind_pose(bi))
		var lows: Dictionary={"r":5.0,"l":5.0}
		for item in picked:
			var p:=Vector3.ZERO
			for k in item[2]:
				p+=(xf[k[0]]*item[1])*k[1]
			lows[item[0]]=minf(lows[item[0]],p.y)
		out.append([t,lows["r"],lows["l"]])
	var dest:=FileAccess.open(args[0],FileAccess.WRITE)
	dest.store_string(JSON.stringify(out));dest.close()
	print("SOLE sampled=",out.size()," per frame weighted vertices=",picked.size())
	quit(0)
