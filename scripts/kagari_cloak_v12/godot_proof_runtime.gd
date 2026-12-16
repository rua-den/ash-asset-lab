extends "../kagari_r1/motion_compare_runtime.gd"
## A genuine raster comparison of two exact standalone GLBs, not the game.
const BASELINE = "678f5e4bd65c28c9bcd81bd91567a04a3d518d263421406946737888d66cb684"
const WALKTHROUGHS=[
	["Idle_Loop",15,135.0,1.0,"REAR 3/4 · STANDING"],
	["Sprint_Loop",30,90.0,1.0,"SIDE · SPRINT"],
	["Sprint_Loop",30,134.0,1.0,"REAR 3/4 · SPRINT"],
	["Jog_Fwd_Loop",26,225.0,0.25,"REAR 3/4 · JOG 0.25×"],
	["Pistol_Reload",20,142.0,1.0,"UPPER-CLOAK CLEARANCE · RELOAD"],
]

func cape_weights(c:MeshInstance3D) -> Array:
	var out_:=[]
	for i in range(c.mesh.get_blend_shape_count()):out_.append(c.get_blend_shape_value(i))
	return out_

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=4:return fail("exact baseline, candidate, expected SHA, fresh output dir")
	if DisplayServer.get_name().to_lower()=="headless":return fail("A graphical render is mandatory")
	if FileAccess.get_sha256(args[0])!=BASELINE or FileAccess.get_sha256(args[1])!=args[2]:
		return fail("Input GLB SHA")
	out=args[3]
	if DirAccess.make_dir_recursive_absolute(out)!=OK:return fail("Cannot create output")
	if not setup(args[0],args[1]):return fail("Asset Lab staging")
	for child in board.get_children():
		if not child is Label:continue
		if child.text.begins_with("BEFORE"):child.text="BEFORE   /   FRONT PASS + CLOAK V1.1"
		if child.text.begins_with("AFTER"):child.text="AFTER   /   CLOAK V1.2"
	for s in data:
		var a:AnimationPlayer=s.animation
		s["cape"]=s.actor.find_child("K_Cape",true,false) as MeshInstance3D
		s.prop.visible=false
		a.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		if s.cape==null:return fail("Missing long cape")
		for key in ["Idle_Loop","Sprint_Loop","Jog_Fwd_Loop"]:
			a.get_animation(s.clips[key]).loop_mode=Animation.LOOP_LINEAR
	if data[0].cape.mesh.get_blend_shape_count()!=6 or data[1].cape.mesh.get_blend_shape_count()!=9:
		return fail("Incorrect morph counts")
	var written:=0
	var seen:=0
	var moments:=[]
	for shot in WALKTHROUGHS:
		action.text=shot[4]
		var states:=[]
		for s in data:
			var a:AnimationPlayer=s.animation
			a.stop()
			a.play(s.clips[shot[0]],0.)
			a.advance(0.)
			var k:=deg_to_rad(float(shot[2]))
			var target:=Vector3(0,.83,-.1)
			s.camera.position=target+Vector3(sin(k)*4.4,.53,cos(k)*4.4)
			s.camera.look_at(target)
			s.camera.size=2.05
		for f in range(shot[1]):
			var x:=[]
			for s in data:
				var a:AnimationPlayer=s.animation
				if f>0:a.advance(shot[3]/float(VIDEO_FPS))
				var pelvis:Transform3D=s.sk.get_bone_global_pose(s.sk.find_bone("pelvis"))
				var thigh:Transform3D=s.sk.get_bone_global_pose(s.sk.find_bone("thigh_r"))
				x.append([a.current_animation_position,pelvis,thigh,cape_weights(s.cape)])
				s.pane.render_target_update_mode=SubViewport.UPDATE_ONCE
			if not is_equal_approx(x[0][0],x[1][0]) or not x[0][1].is_equal_approx(x[1][1]) or not x[0][2].is_equal_approx(x[1][2]):
				return fail("Protected body timing mismatch")
			seen+=1
			count.text="EXACT GLB  ·  frame %d" % written
			board.render_target_update_mode=SubViewport.UPDATE_ONCE
			await RenderingServer.frame_post_draw
			var png:=board.get_texture().get_image()
			if png==null or png.is_empty() or png.get_size()!=BOARD:return fail("Expected 1080p framebuffer")
			if png.save_png(out.path_join("frame_%04d.png"%written))!=OK:return fail("Cannot save frame")
			written+=1
			if f==int(shot[1]/2):
				states.append({"time":x[0][0],"before":x[0][3],"after":x[1][3],"frame":written-1})
		moments.append({"shot":shot,"capture_sample":states})
	var report:=FileAccess.open(out.path_join("godot-visual.json"),FileAccess.WRITE)
	if not report:return fail("Cannot write evidence")
	report.store_string(JSON.stringify({
		"engine":Engine.get_version_info()["string"],"adapter":RenderingServer.get_video_adapter_name(),
		"renderer":RenderingServer.get_current_rendering_method(),"display":DisplayServer.get_name(),
		"candidate_sha256":args[2],"baseline_sha256":BASELINE,"actual_rendered_frames":written,
		"protected_motion_sync_samples":seen,"comparison_samples":moments,
		"fps_output_playback_not_benchmark":VIDEO_FPS}, "  ")+"\n")
	print("V12_GODOT_RENDER_OK ",written," ",args[2])
	quit()
