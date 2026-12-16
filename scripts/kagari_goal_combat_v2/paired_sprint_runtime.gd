extends "../kagari_r1/motion_compare_runtime.gd"
## Matched actual-GLB side sprint proof. F and V2 retain all 53 action streams.
const F:="b7d4bb6a8b01af59a7604bb022651b90f05011986d324450b5c489a01f78b627"
func run():
	var a:=OS.get_cmdline_user_args()
	if a.size()!=4:return fail("F exact, alternate candidate, verified SHA, new output")
	if FileAccess.get_sha256(a[0])!=F or FileAccess.get_sha256(a[1])!=a[2]:
		return fail("Asset identity mismatch")
	if DisplayServer.get_name().to_lower()=="headless":
		return fail("Real viewport required")
	out=a[3]
	if DirAccess.make_dir_recursive_absolute(out)!=OK:return fail("Output path")
	if not setup(a[0],a[1]):return fail("Cannot instantiate same 53 clip sets")
	for child in board.get_children():
		if not child is Label:continue
		if child.text.begins_with("BEFORE"):child.text="BEFORE   /   FROZEN F"
		if child.text.begins_with("AFTER"):child.text="AFTER   /   KAGARI VISUAL V2"
	var paired_max:=0.
	for s in data:
		var sk:Skeleton3D=s.sk
		var anim:AnimationPlayer=s.animation
		anim.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		anim.get_animation(s.clips["Sprint_Loop"]).loop_mode=Animation.LOOP_LINEAR
		anim.play(s.clips["Sprint_Loop"])
		anim.advance(0.)
		s.prop.hide()
		var target:=Vector3(0,.86,-.26)
		s.camera.position=target+Vector3(4.9,.12,0.)
		s.camera.look_at(target)
		s.camera.size=2.05
	action.text="SPRINT  /  SIDE   ·   SAME CLIP"
	for f in range(60):
		var rows:=[]
		for s in data:
			var anim:AnimationPlayer=s.animation
			var sk:Skeleton3D=s.sk
			if f>0:anim.advance(1./VIDEO_FPS)
			sk.force_update_all_bone_transforms()
			var state:=[]
			for bn in ["pelvis","thigh_l","thigh_r","foot_l","foot_r","spine_03","Head"]:
				state.append(sk.get_bone_global_pose(sk.find_bone(bn)))
			rows.append(state)
			(s.ground.material_override as ShaderMaterial).set_shader_parameter("scroll",float(f)/30.*2.2)
			s.pane.render_target_update_mode=SubViewport.UPDATE_ONCE
		for j in range(rows[0].size()):
			if not rows[0][j].is_equal_approx(rows[1][j]):return fail("Body stream disagrees")
			paired_max=maxf(paired_max,rows[0][j].origin.distance_to(rows[1][j].origin))
		count.text="MATCHED SAMPLE   %02d / 60" % (f+1)
		board.render_target_update_mode=SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		var image:=board.get_texture().get_image()
		if image==null or image.is_empty() or image.get_size()!=BOARD:return fail("No actual 1080p frame")
		if image.save_png(out.path_join("frame_%04d.png"%f))!=OK:return fail("Cannot write frame")
	var log:=FileAccess.open(out.path_join("paired-sprint.json"),FileAccess.WRITE)
	log.store_string(JSON.stringify({"old":F,"new":a[2],"equal_body_samples":60,"max_body_origin_delta_m":paired_max,
		"engine":Engine.get_version_info()["string"],"device":RenderingServer.get_video_adapter_name(),
		"renderer":RenderingServer.get_current_rendering_method(),"fps":30},"  ")+"\n")
	log.close()
	print("KGR_V2_MATCHED_SPRINT_OK 60 ",a[2])
	quit()
