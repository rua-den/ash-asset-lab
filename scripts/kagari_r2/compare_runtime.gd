extends "../kagari_r1/motion_compare_runtime.gd"
## R2 test uses the unmodified R1 camera/lighting **implementation**, and the
## genuine mesh import. The only cloth deformation seen is in the R2 GLB.
const R2_SHOTS := [
	["Sprint_Loop",69,133.0, "01  /  SPRINT · REAR 3/4",1.0,-1],
	["Jog_Fwd_Loop",65,-118.0, "02  /  JOG · LOOP AT 0.60×",.60,-1],
	["Sprint_Loop",72,-102.0, "03  /  SPRINT → STOP",1.0,39],
	["Sword_Attack",51,35.0, "04  /  SLASH · GUARDRAIL",.89,-1],
]
const BLEND_SECONDS:=.40

func weights(node:MeshInstance3D)->Array:
	var out_:=[]
	for i in range(node.mesh.get_blend_shape_count()):
		out_.append(node.get_blend_shape_value(i))
	return out_

func r2_setup(v2:String,r1:String)->bool:
	if not setup(v2,r1):return false
	for child in board.get_children():
		if not child is Label:continue
		if child.text.begins_with("BEFORE"):
			child.text="BEFORE   /   KAGARI R1"
		if child.text.begins_with("AFTER"):
			child.text="AFTER   /   KAGARI R2"
		if child.text.begins_with("ASH REQUIEM"):
			child.text="ASH REQUIEM    /    ASSET LAB    /    CAPE MOTION CHECK"
	for s in data:
		var a:AnimationPlayer=s.animation
		a.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		for key in ["Jog_Fwd_Loop","Sprint_Loop","Idle_Loop"]:
			a.get_animation(s.clips[key]).loop_mode=Animation.LOOP_LINEAR
		s["cape"]=s.actor.find_child("K_Cape",true,false) as MeshInstance3D
		if s.cape==null:return false
		s["pose_index"]=s.sk.find_bone("thigh_r")
	if data[0].cape.mesh.get_blend_shape_count()!=0 or data[1].cape.mesh.get_blend_shape_count()!=6:
		return false
	return weights(data[1].cape).all(func(v):return absf(v)<.000001)

func align(s:Dictionary,shot:Array):
	s.camera.size=2.38 if shot[0]=="Sword_Attack" else 2.24
	s.prop.visible=shot[0]=="Sword_Attack"
	var yaw:=deg_to_rad(float(shot[2]))
	var target:=Vector3(0,.87,0)
	s.camera.position=target+Vector3(sin(yaw)*4.3,.98,cos(yaw)*4.3)
	s.camera.look_at(target)

func initialize(s:Dictionary,shot:Array):
	align(s,shot)
	var a:AnimationPlayer=s.animation
	# Restart independently at the beginning of each shot. No cross-shot
	# blend; the within-shot sprint->idle transition below is a real blend.
	a.stop()
	a.play(s.clips[shot[0]],0.0)
	a.advance(0.)

func tick(s:Dictionary,shot:Array,f:int)->Dictionary:
	var a:AnimationPlayer=s.animation
	if f==shot[5] and f>=0:
		a.play(s.clips["Idle_Loop"],BLEND_SECONDS)
		a.advance(0.)
	elif f>0:
		a.advance(float(shot[4])/VIDEO_FPS)
	var floor_mat:ShaderMaterial=s.ground.material_override
	var scrolling:int=f if int(shot[5])<0 else min(f,int(shot[5]))
	floor_mat.set_shader_parameter("scroll",
		float(scrolling)/VIDEO_FPS*1.37*float(shot[4]) if shot[0]!="Sword_Attack" else 0.)
	var pos:Transform3D=s.sk.get_bone_global_pose(s.pose_index)
	var hand:Transform3D=s.sk.get_bone_global_pose(s.sk.find_bone("hand_r"))
	return {"time":a.current_animation_position,"clip":a.current_animation,
		"pose":pos,"hand":hand,"weights":weights(s.cape)}

func actual_seam(key:String)->Dictionary:
	# Compare imported Godot runtime values at exact key endpoints, not
	# video timestamps. The body may retain canonical root/foot discrepancies.
	var s:=data[1]
	var a:AnimationPlayer=s.animation
	var clip:Animation=a.get_animation(s.clips[key])
	var w:=[]
	var d:=[]
	for t in [1./24.,clip.length-.00001]:
		a.stop()
		a.play(s.clips[key],0.0)
		a.advance(0.)
		a.seek(t,true)
		a.advance(0.)
		w.append(weights(s.cape))
		d.append(s.sk.get_bone_global_pose(s.pose_index))
	var diff:=0.
	for i in range(w[0].size()):diff=maxf(diff,absf(w[0][i]-w[1][i]))
	return {"weight_endpoint_delta_max":diff,"thigh_origin_delta_m":d[0].origin.distance_to(d[1].origin),
		"godot_duration_s":clip.length,"start_s":1./24.,"end_s":clip.length-.00001}

func run():
	var arg:=OS.get_cmdline_user_args()
	if arg.size()<4:return fail("Provide R1, R2, verified SHA of R2, fresh output dir")
	if DisplayServer.get_name().to_lower()=="headless":return fail("A renderer is required")
	if FileAccess.get_sha256(arg[0])!=R1_SHA or FileAccess.get_sha256(arg[1])!=arg[2]:
		return fail("Exact model verification failed")
	out=arg[3]
	if DirAccess.make_dir_recursive_absolute(out)!=OK:return fail("Output directory unavailable")
	var pilot:=arg.size()>4 and arg[4]=="pilot"
	if not r2_setup(arg[0],arg[1]):return fail("R2 import or neutral morph weights check failed")
	var seams:={}
	for name in ["Sprint_Loop","Jog_Fwd_Loop"]:
		seams[name]=actual_seam(name)
		print("R2_ENDPOINT ",name," ",JSON.stringify(seams[name]))
		if seams[name].weight_endpoint_delta_max>.0005:return fail("Godot cape endpoint pop: "+name)
	root.content_scale_size=Vector2i(850,480)
	var frame_number:=0
	var captures:=0
	var audit_all:Array=[]
	for shot in R2_SHOTS:
		for s in data:initialize(s,shot)
		var audit_frames:Array=[]
		action.text=shot[3]
		for f in range(shot[1]):
			var pair:=[]
			for s in data:pair.append(tick(s,shot,f))
			if not is_equal_approx(pair[0].time,pair[1].time) or not pair[0].pose.is_equal_approx(pair[1].pose) or not pair[0].hand.is_equal_approx(pair[1].hand):
				return fail("Body or hand timing mismatch at frame %d" % frame_number)
			if pair[1].weights.size()!=6:return fail("Missing runtime cape weights")
			audit_frames.append({"frame":f,"time":pair[1].time,"tracks":pair[1].weights,"clip":pair[1].clip})
			var keep:=[0,4,9,12,15,19,24,37,38,39,40,45,55,62]
			if not pilot or f in keep:
				for s in data:s.pane.render_target_update_mode=SubViewport.UPDATE_ONCE
				count.text="%s  ·  GLB animation preview" % (pair[1].clip as String).get_slice("_Armature",0)
				board.render_target_update_mode=SubViewport.UPDATE_ONCE
				await RenderingServer.frame_post_draw
				var png:=board.get_texture().get_image()
				if png==null or png.is_empty() or png.get_size()!=BOARD:return fail("Expected a 1080p framebuffer")
				if png.save_png(out.path_join("frame_%04d.png" % frame_number))!=OK:return fail("Unable to save frame")
				captures+=1
			frame_number+=1
			if frame_number%30==0:print("R2_FRAME ",frame_number)
		audit_all.append({"shot":shot,"frames":audit_frames})
	var meta:={"engine":Engine.get_version_info()["string"],"renderer":RenderingServer.get_current_rendering_method(),
		"video_adapter":RenderingServer.get_video_adapter_name(),"capture_fps":VIDEO_FPS,"capture_count":captures,
		"pilot":pilot,"r1_sha256":FileAccess.get_sha256(arg[0]),"r2_sha256":arg[2],"viewport":[BOARD.x,BOARD.y],
		"loop_endpoints":seams,"transition_blend_s":BLEND_SECONDS,"body_hand_pose_sync":true,
		"sequences":audit_all}
	var receipt:=FileAccess.open(out.path_join("godot-motion.json"),FileAccess.WRITE)
	if not receipt:return fail("Cannot write video receipt")
	receipt.store_string(JSON.stringify(meta,"  ")+"\n")
	receipt.close()
	print("R2_GODOT_MOTION_OK ",captures,' ',arg[2])
	quit()
