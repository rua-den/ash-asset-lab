"""Godot 4 runtime validation. Renders when a real renderer is used; metrics
are valid headless as animation/shape track values, never as visual capture.
Args: expected_sha256 exact.glb fresh_report.json
"""
extends SceneTree

const TARGET_CLIPS := ["Jog_Fwd_Loop","Sprint_Loop"]
const TARGET_SPEEDS := [1.0,0.25]
const CHECK_HZ := 120.0
const CYCLES := 10

func _initialize() -> void:
	call_deferred("go")

func fail(reason: String) -> void:
	printerr("CLOAK_REVIEW_FAIL: ",reason)
	quit(1)

func find(n:Node, c:String) -> Node:
	if n.is_class(c):return n
	for ch in n.get_children():
		var hit := find(ch,c)
		if hit:return hit
	return null

func weights(cape:MeshInstance3D) -> Array:
	var x := []
	for i in range(cape.mesh.get_blend_shape_count()):
		x.append(cape.get_blend_shape_value(i))
	return x

func diff(a:Array,b:Array) -> float:
	var m := 0.0
	for i in range(a.size()):
		m=maxf(m,absf(a[i]-b[i]))
	return m

func seq_loop(a:AnimationPlayer,key:String,cape:MeshInstance3D,sk:Skeleton3D,speed:float) -> Dictionary:
	var length := a.get_animation(key).length
	a.get_animation(key).loop_mode=Animation.LOOP_LINEAR
	a.stop()
	a.play(key,0.0)
	a.advance(0.0)
	var start := a.current_animation_position
	var old_w := weights(cape)
	var lo := old_w.duplicate()
	var hi := old_w.duplicate()
	var phase_max := 0.0
	var wrap_max := 0.0
	var joint_wrap := 0.0
	var old_hip := sk.get_bone_global_pose(sk.find_bone("thigh_r")).origin
	var wraps := 0
	var steps := 0
	var eps := 1e-6
	var max_steps:=ceili(length*float(CYCLES+1)*CHECK_HZ/speed)
	while wraps<CYCLES and steps<max_steps:
		a.advance(speed/CHECK_HZ)
		var t := a.current_animation_position
		var w := weights(cape)
		if not w.all(func(x):return is_finite(x) and x>=-eps and x<=1.0+eps):
			return {"reason":"invalid cloak weights","frame":steps,"values":w}
		var new_hip := sk.get_bone_global_pose(sk.find_bone("thigh_r")).origin
		for i in range(w.size()):
			lo[i]=minf(lo[i],w[i])
			hi[i]=maxf(hi[i],w[i])
		var change := diff(w,old_w)
		if t+eps<start:
			wraps+=1
			wrap_max=maxf(wrap_max,change)
			joint_wrap=maxf(joint_wrap,old_hip.distance_to(new_hip))
		else:
			phase_max=maxf(phase_max,change)
		old_hip=new_hip
		old_w=w
		start=t
		steps+=1
	return {"cycles":wraps,"steps":steps,"speed":speed,"length_s":length,
	    "weights_min":lo,"weights_max":hi,"largest_regular_axis_step":phase_max,
	    "largest_wrap_axis_step":wrap_max,"largest_wrap_thigh_step_m":joint_wrap,
	    "runtime_ticks_per_unscaled_second":CHECK_HZ}

func transition(a:AnimationPlayer,sprint:String,idle:String,cape:MeshInstance3D) -> Dictionary:
	a.stop()
	a.play(idle,0.0)
	a.advance(.70)
	var before:=weights(cape)
	a.play(sprint,.40)
	a.advance(0.0)
	var go_change:=diff(before,weights(cape))
	for _i in range(130):
		a.advance(1.0/CHECK_HZ)
	var run:=weights(cape)
	a.play(idle,.40)
	a.advance(0.0)
	var stop_change:=diff(run,weights(cape))
	var max_change:=0.0
	for _i in range(130):
		var old:=weights(cape)
		a.advance(1.0/CHECK_HZ)
		max_change=maxf(max_change,diff(old,weights(cape)))
	var settled:=weights(cape)
	return {"idle":before,"sprint":run,"settled":settled,"start_no_elapsed_jump":go_change,
	  "stop_no_elapsed_jump":stop_change,"max_step_after_stop":max_change,"blend_s":.40}

func go() -> void:
	var args:=OS.get_cmdline_user_args()
	if args.size()!=3:return fail("expected sha, glb, new report")
	var file_sha:=FileAccess.get_sha256(args[1])
	if file_sha!=args[0]:return fail("wrong GLB SHA")
	if FileAccess.file_exists(args[2]):return fail("refuse to overwrite report")
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(args[1],state)!=OK:return fail("GLB import failed")
	var model:=doc.generate_scene(state)
	if model==null:return fail("scene generation failed")
	root.add_child(model)
	var a:=find(model,"AnimationPlayer") as AnimationPlayer
	var sk:=find(model,"Skeleton3D") as Skeleton3D
	var c:=model.find_child("K_Cape",true,false) as MeshInstance3D
	if a==null or sk==null or c==null or sk.get_bone_count()!=65:return fail("incomplete actor rig")
	a.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var clips:={}
	var shapes:int=c.mesh.get_blend_shape_count()
	for k in a.get_animation_list():
		clips[String(k).get_slice("_Armature",0)]=k
	if shapes<1 or clips.size()!=45:return fail("expected cloak mesh morphs, 45 original clip names")
	var receipt:={"engine":Engine.get_version_info()["string"],"renderer":RenderingServer.get_current_rendering_method(),
	  "display":DisplayServer.get_name(),"sha256":file_sha,"bones":sk.get_bone_count(),"clips":clips.size(),"cape_targets":shapes}
	var runs:=[]
	for key in TARGET_CLIPS:
		for rate in TARGET_SPEEDS:
			var run:=seq_loop(a,clips[key],c,sk,rate)
			if run.get("cycles",0)!=CYCLES:return fail("incomplete real loop: "+str(run))
			var spread:=diff(run.weights_min,run.weights_max)
			if spread<.016:return fail("no cloth motion")
			run["clip"]=key
			runs.append(run)
	receipt["runs"]=runs
	receipt["blend"]=transition(a,clips["Sprint_Loop"],clips["Idle_Loop"],c)
	var output:=FileAccess.open(args[2],FileAccess.WRITE)
	if not output:return fail("can't save report")
	output.store_string(JSON.stringify(receipt,"  ")+"\n")
	output.close()
	print("CLOAK_ROUNDTRIP_OK ",file_sha," ",runs.size()," continuous loop tests / 10 cycles each.")
	quit(0)

