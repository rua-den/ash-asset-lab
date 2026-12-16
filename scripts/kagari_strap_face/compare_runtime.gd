extends "../kagari_r1/motion_compare_runtime.gd"
## Rendered Asset Lab A/B test. Exact GLBs, matched pose clock/camera/light.
const D_HASH:="adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d"
const LENSES:=[[0.,"FRONT"],[-35.,"THREE-QUARTER"]]
const CLIPS:=["Jump_Start","Jump_Loop","Jump_Land"]
const CHECKS:=[.354167,1.854167,.104167]
var receipts:Array[Dictionary]=[]
func init_labels():
	for node in board.get_children():
		if not node is Label:continue
		if node.text.begins_with("BEFORE"):node.text="BEFORE   /   EXACT KAGARI D"
		if node.text.begins_with("AFTER"):node.text="AFTER   /   STRAP + FACE"
	for s in data:
		s.prop.hide()
		s.ground.position.y=-.017
		s.animation.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		var stage:Node=s.ground.get_parent()
		for n in stage.get_children():
			if n is Light3D:n.shadow_enabled=false

func stage_at(s:Dictionary,clip:String, t:float, degrees:float,face:bool):
	var a:AnimationPlayer=s.animation
	var id:StringName=s.clips[clip]
	if a.current_animation!=String(id):
		a.stop()
		s.sk.reset_bone_poses()
		a.play(id,0.)
		a.advance(0.)
	a.seek(t,true)
	s.sk.force_update_all_bone_transforms()
	var camera:Camera3D=s.camera
	var yaw:=deg_to_rad(degrees)
	var target:=Vector3(0.,1.61,.025) if face else Vector3(0.,.84,.05)
	camera.position=target+Vector3(sin(yaw)*4.4,0.015 if face else .30,cos(yaw)*4.4)
	camera.look_at(target)
	camera.size=.385 if face else 1.60
	(s.pane as SubViewport).render_target_update_mode=SubViewport.UPDATE_ONCE

func image_at(clip:String, t:float, degrees:float,face:bool):
	for s in data:stage_at(s,clip,t,degrees,face)
	for name in ["thigh_r","calf_r","thigh_l","Head"]:
		var i:int=data[0].sk.find_bone(name)
		var lhs:Transform3D=data[0].sk.get_bone_global_pose(i)
		var rhs:Transform3D=data[1].sk.get_bone_global_pose(i)
		if not lhs.is_equal_approx(rhs):
			fail("Compared body poses differ: "+name)
			return null
	board.render_target_update_mode=SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return board.get_texture().get_image()

func record(clip:String, t:float, yaw:float, face:bool, filename:String)->bool:
	var buf:Image=await image_at(clip,t,yaw,face)
	if buf==null or buf.is_empty() or buf.get_size()!=BOARD:return false
	var path:=out.path_join(filename)
	var result:=buf.save_jpg(path,.94) if filename.ends_with(".jpg") else buf.save_png(path)
	if result!=OK:return false
	receipts.append({"clip":clip,"elapsed_s":t,"yaw_deg":yaw,"face":face,"path":filename})
	return true

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()<4:return fail("D GLB, new GLB, new SHA-256, output dir, optional pilot")
	if DisplayServer.get_name().to_lower()=="headless":return fail("Needs an actual renderer")
	if FileAccess.get_sha256(args[0])!=D_HASH or FileAccess.get_sha256(args[1])!=args[2]:
		return fail("Unexpected model provenance")
	out=args[3]
	if DirAccess.make_dir_recursive_absolute(out)!=OK:return fail("Could not create output")
	if not setup(args[0],args[1]):return fail("Could not construct matched scratch stage")
	init_labels()
	var pilot:=args.size()==5 and args[4]=="pilot"
	var a:AnimationPlayer=data[0].animation
	var b:AnimationPlayer=data[1].animation
	if data[0].clips.size()!=53 or data[1].clips.size()!=53:return fail("Expected 53 clips")
	for n in CLIPS+["Idle_Loop","Sprint_Loop"]:
		var lhs:=a.get_animation(data[0].clips[n])
		var rhs:=b.get_animation(data[1].clips[n])
		if absf(lhs.length-rhs.length)>.00001:return fail("Clip timing differed")
	for lens in LENSES:
		action.text="FACE / "+lens[1]
		count.text="Idle pose  ·  same camera, light, and clock"
		if not await record("Idle_Loop",0.,lens[0],true,"face_"+String(lens[1]).to_lower()+".png"):
			return fail("Failed face image")
	var index:=0
	for i in range(CLIPS.size()):
		var n:String=CLIPS[i]
		var e:=a.get_animation(data[0].clips[n]).length
		action.text=n.to_upper().replace("_"," ")
		var t:=minf(CHECKS[i],e-.001)
		count.text="%0.3fs  ·  FRONT  ·  MATCHED AUTHORED POSE" % t
		if not await record(n,t,0.,false,"strap_%s.png"%n.to_lower()):return fail("Failed strap still")
		if pilot:continue
		var last:=int(ceilf(e*30.))
		for f in range(last+1):
			t=minf(e-.0001,f/30.0)
			count.text="%0.3fs  ·  FRONT  ·  0.5×" % t
			if not await record(n,t,0.,false,"frame_%04d.jpg"%index):return fail("Failed true animation frame")
			index+=1
	var f:=FileAccess.open(out.path_join("godot-proof.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"baseline":D_HASH,"candidate":args[2],"engine":Engine.get_version_info()["string"],
		"display":DisplayServer.get_name(),"renderer":RenderingServer.get_current_rendering_method(),
		"adapter":RenderingServer.get_video_adapter_name(),"motion_image_rate":15,
		"rendered_motion_frames":index,"receipts":receipts}, "  ")+"\n")
	f.close()
	print("KAGARI_DF_GODOT_AB_OK ",index," ",args[2])
	quit()
