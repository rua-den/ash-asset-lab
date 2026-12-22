extends SceneTree
func _initialize() -> void: call_deferred("_run")
func _run() -> void:
	var a := OS.get_cmdline_user_args()
	var scene := (load("res://duals/dual_view.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	current_scene=scene
	await process_frame
	scene.running=false
	var skel: Skeleton3D=scene.skeleton
	var gloves := skel.find_child("Kane_Blackened_Plate",true,false) as MeshInstance3D
	if gloves==null or gloves.skin==null:
		push_error("missing skinned glove")
		quit(1)
		return
	var bones: Array[int]=[]
	var sides: Array[String]=[]
	for i: int in gloves.skin.get_bind_count():
		var name := gloves.skin.get_bind_name(i)
		var index := skel.find_bone(name)
		if index < 0:
			index = gloves.skin.get_bind_bone(i)
			name = skel.get_bone_name(index)
		if index < 0:
			push_error("invalid skin mapping")
			quit(1)
			return
		bones.append(index)
		var prefix := String(name.get_slice("_",0))
		sides.append(String(name.get_slice("_",name.get_slice_count("_")-1)) if prefix in ["hand","index","middle","ring","pinky","thumb"] else "")
	var out := {}
	for f: float in [0.0,17.0,33.0,50.0,66.0,86.0,88.5,111.0]:
		scene.set_review_frame(f)
		skel.force_update_all_bone_transforms()
		var t: Array[Transform3D]=[]
		for bi in bones.size():
			t.append(gloves.global_transform * skel.get_bone_global_pose(bones[bi]) * gloves.skin.get_bind_pose(bi))
		var result := {"r":{"points":[],"faces":[]},"l":{"points":[],"faces":[]}}
		var grip: Dictionary={}
		for side in ["r","l"]:
			var name := ("Ember" if side == "r" else "Rime")+"Grip"
			grip[side] = ((scene.find_child(name,true,false) as Node3D).global_transform).affine_inverse()
		for j: int in gloves.mesh.get_surface_count():
			var surface := gloves.mesh.surface_get_arrays(j)
			var ps := surface[Mesh.ARRAY_VERTEX] as PackedVector3Array
			var ids := surface[Mesh.ARRAY_BONES] as PackedInt32Array
			var weights := surface[Mesh.ARRAY_WEIGHTS] as PackedFloat32Array
			var triangles := surface[Mesh.ARRAY_INDEX] as PackedInt32Array
			var influences: int=ids.size()/ps.size()
			var indices := {"r":{},"l":{}}
			for i: int in ps.size():
				var mass := {"r":0.0,"l":0.0}
				var deformed := Vector3.ZERO
				for k: int in influences:
					var b: int=ids[i*influences+k]
					var w: float=weights[i*influences+k]
					var label:=sides[b]
					if not label.is_empty(): mass[label]+=w
					deformed+=t[b]*ps[i]*w
				for side in ["r","l"]:
					if mass[side] < 0.40: continue
					var p: Vector3=grip[side]*deformed
					indices[side][i]=result[side]["points"].size()
					result[side]["points"].append([p.x,p.y,p.z])
			for k in range(0,triangles.size(),3):
				for side in ["r","l"]:
					var m: Dictionary=indices[side]
					if m.has(triangles[k]) and m.has(triangles[k+1]) and m.has(triangles[k+2]):
						result[side]["faces"].append([m[triangles[k]],m[triangles[k+1]],m[triangles[k+2]]])
		for side in ["r","l"]:
			var eval:= {}
			for n in ["index_01","middle_01","ring_01","pinky_01","thumb_01","index_02","middle_02","ring_02","pinky_02","thumb_02","index_03","middle_03","ring_03","pinky_03","thumb_03"]:
				var p: Vector3 = grip[side] * (skel.global_transform * skel.get_bone_global_pose(skel.find_bone(n+"_"+side)).origin)
				eval[n]=[p.x,p.y,p.z]
			result[side]["finger_markers"]=eval
		out[str(f)]=result
	var dest := FileAccess.open(a[0],FileAccess.WRITE)
	dest.store_string(JSON.stringify(out))
	dest.close()
	print("GLOVES_EVAL frames=%d real_vertices=%d/%d" % [out.size(),out["0.0"]["r"]["points"].size(),out["0.0"]["l"]["points"].size()])
	quit()
