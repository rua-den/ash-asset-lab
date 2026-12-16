extends "../kagari_r1/motion_compare_runtime.gd"
## Asset-Lab only. Exact V2 vs exact rebuilt asset. Same floor, lighting,
## signed camera yaw and clock; no mismatched game states or prop overlays.
const K_SHA := "c5ca2434ddaeaeab86d33df361e5495bcfc9e47e4bc30dbfb77cc9b172207884"
const ANGLES := [[0., "FRONT"], [86., "PROFILE"], [-43., "THREE-QUARTER"]]
const MOVES := [
	["KGR_Kick_Front_V1","FRONT KICK",[0,4,9,16,18,22,28,32,35]],
	["KGR_Kick_Side_V1","SIDE KICK",[0,5,12,19,21,25,31,36,39]],
	["KGR_Punch_Rear_V1","REAR PUNCH",[0,5,9,11,13,17,21,25,28]],
]
var foot_note: Label
func setup_pair(old: String, changed: String)->bool:
	if not setup(old,changed):return false
	for child in board.get_children():
		if not child is Label:continue
		if child.text.begins_with("BEFORE"):child.text="BEFORE  /  FROZEN K V2"
		if child.text.begins_with("AFTER"):child.text="AFTER  /  SHOULDER + LOWER BODY"
		if child.text.begins_with("SAME CAMERA"):child.text="SAME FLOOR, CAMERA, CLOCK AND LIGHT"
		if child.text.contains("MOTION COMPARISON"):child.text="ASH REQUIEM / ASSET LAB / FOOTWORK COMPARISON"
	count.position.x=810
	for s in data:
		s.ground.position.y=-.017
		s.animation.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		s.prop.hide()
	foot_note=label(board,Vector2(430,1004),"",18,GOLD)
	return true
func tag(move: String,f: int,k: Array)->String:
	if f<=0:return "GUARD"
	if "PUNCH" in move:
		if f<int(k[3]):return "LOAD"
		if f<=int(k[4]):return "STRIKE"
		if f<=int(k[6]):return "RETURN"
		return "BACK TO GUARD"
	if f<int(k[2]):return "LIFT"
	if f<int(k[3]):return "CHAMBER"
	if f<=int(k[4]):return "EXTEND"
	if f<int(k[6]):return "RECOIL"
	if f<int(k[7]):return "REPLANT"
	return "BACK TO GUARD"
func render_pair(clip_id: String,deg: float,t: float):
	var angle:=deg_to_rad(deg)
	var point:=Vector3(0,.87,.06)
	for s in data:
		var cam:Camera3D=s.camera
		cam.position=point+Vector3(sin(angle)*4.4,.52,cos(angle)*4.4)
		cam.look_at(point)
		cam.size=2.11
		var a:AnimationPlayer=s.animation
		var id: StringName=s.clips[clip_id]
		if a.current_animation!=String(id):
			a.play(id,0.)
			a.advance(0.)
		a.seek(t,true)
		s.sk.force_update_all_bone_transforms()
		(s.pane as SubViewport).render_target_update_mode=SubViewport.UPDATE_ONCE
	board.render_target_update_mode=SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return board.get_texture().get_image()
func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()<4:return fail("K GLB, revised GLB, SHA256 and output dir required")
	if DisplayServer.get_name().to_lower()=="headless":return fail("Actual graphical Godot required")
	if FileAccess.get_sha256(args[0])!=K_SHA or FileAccess.get_sha256(args[1])!=args[2]:
		return fail("Exact asset hash mismatch")
	out=args[3]
	if DirAccess.make_dir_recursive_absolute(out)!=OK:return fail("Cannot create output")
	var mode:=args[4] if args.size()>4 else "full"
	var pilot:=mode=="pilot"
	var proof:=mode in ["proof","smooth"]
	var smooth:=mode=="smooth"
	var risk:=mode=="risk"
	if not mode in ["pilot","proof","smooth","risk","full"]:return fail("mode must be pilot, proof, smooth, or risk (default full)")
	if not setup_pair(args[0],args[1]):return fail("GLB stage failed")
	var count_saved:=0
	var metadata:=[]
	var catalogue=[]
	catalogue.assign(MOVES)
	if risk:catalogue=[["KGR_Slash_Diag_LR_V1","DIAGONAL L TO R",[4,10,12]],
		["KGR_Slash_Diag_RL_V1","DIAGONAL R TO L",[5,6,8]],
		["KGR_Slash_Rising_V1","RISING SLASH",[13,22,23]],
		["KGR_Kick_Side_V1","SIDE KICK",[8,20,23]],
		["KGR_Punch_Rear_V1","REAR PUNCH",[11,13,14]],
		["KGR_Bow_Fire_V1","BOW",[10,11,12]]]
	for m in catalogue:
		var n:String=m[0]
		if not data[0].clips.has(n) or not data[1].clips.has(n):return fail("Missing "+n)
		var e:float=data[0].animation.get_animation(data[0].clips[n]).length
		if absf(e-data[1].animation.get_animation(data[1].clips[n]).length)>.0001:return fail("Duration differs")
		var frames:=int(round(e*30.))
		var keys:Array=m[2]
		for angle in ANGLES:
			if risk and angle[1]=="FRONT":continue
			if smooth:
				var lens: String=angle[1]
				if (m[1]=="FRONT KICK" and lens!="PROFILE") or (m[1]=="SIDE KICK" and lens!="THREE-QUARTER") or (m[1]=="REAR PUNCH" and lens!="PROFILE"):continue
			if not pilot and m[1]=="REAR PUNCH" and angle[1]=="FRONT":continue
			var seq:=[]
			if pilot or risk:
				for k in keys:seq.append(k*2)
			else:
				for f in range(0,frames*2+1,2 if smooth else (4 if proof else 1)):seq.append(f)
				if seq[-1]<frames*2:seq.append(frames*2)
			for f in seq:
				var t:=float(f)/60.
				var tag_name:="CLOTH RISK POSE" if risk else tag(m[1],int(f/2.),keys)
				action.text=m[1]+"  /  "+angle[1]
				foot_note.text=tag_name
				count.text="%04.2fs  •  0.5×" % t if not (pilot or risk) else "%04.2fs  •  phase sample" % t
				var pixels:Image=await render_pair(n,float(angle[0]),t)
				if pixels==null or pixels.is_empty() or pixels.get_size()!=BOARD:return fail("No 1080p rendered framebuffer")
				if (pixels.save_jpg(out.path_join("frame_%04d.jpg"%count_saved),.93) if proof else pixels.save_png(out.path_join("frame_%04d.png"%count_saved)))!=OK:return fail("Could not save")
				metadata.append({"n":n,"lens":angle[1],"time":t,"phase":tag_name,"file_index":count_saved})
				count_saved+=1
			print("FIT_COMPARE_VIEW ",m[1]," ",angle[1]," ",count_saved)
	var f:=FileAccess.open(out.path_join("comparison.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"frames":metadata,"k_sha":K_SHA,"rebuild_sha":args[2],
		"floor_m":-.017,"fps":15 if smooth else (7.5 if proof else 30),"speed":.5,"mode":mode,"engine":Engine.get_version_info()["string"],
		"renderer":RenderingServer.get_current_rendering_method(),"adapter":RenderingServer.get_video_adapter_name(),
		"display":DisplayServer.get_name(),"props":false}, "  ")+"\n")
	f.close()
	print("FIT_COMPARE_OK ",count_saved)
	quit()
