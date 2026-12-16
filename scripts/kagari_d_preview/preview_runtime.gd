extends "../kagari_goal_combat/motion_view_runtime.gd"
## Checkout-ready Kagari D preview: Asset Lab F5 or legacy script CLI.
const GLB_HASH:="adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d"
const MOTION_CRLF_HASH:="6093598c87bbd0e9aa43f05b6eafbce74c3db369a24aa80818766010402b52bb"
const MOTION_HASH:="70e4527568ad01ec83bc32de65899f928bc7a88dac89e738a9d34fa7414d165b"
const BUNDLED_PATH:="input/kagari_d_preview"
const CACHE_PATH:="output/kagari_d_preview"
const GLB_NAME:="KAGARI_SHOULDER_LEG.glb"
const PART_BYTES:=8280000
const PART_COUNT:=10
const GLB_BYTES:=77443520
const CAMERA_TAGS:=["Proof angle","Front","Profile","Rear 3/4"]

var ui:Control
var selection:OptionButton
var play_button:Button
var speed_button:Button
var camera_button:Button
var restart_button:Button
var ui_hint:Label
var seek_bar:HSlider
var active:int=-1
var spec:Dictionary
var key_rows:Array
var selected_name:String
var running:=false
var loaded:=false
var camera_index:=0
var playback:=1.
var clock:=0.
var current_frame:=-1
var grip_bind:=Vector3.ZERO
var draw_bind:=Vector3.ZERO
var blade_bind:=Vector3.FORWARD
var release_origin:=Vector3.ZERO
var release_dir:=Vector3.FORWARD
var draw_state:Dictionary
var asset_dir:String
var verify_mode:String
var screenshot:String
var missing_problem:String

func make_ui():
	root.title="Kagari D | ASH Asset Lab local preview"
	root.content_scale_size=BOARD
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	root.content_scale_aspect=Window.CONTENT_SCALE_ASPECT_KEEP
	ui=Control.new()
	root.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func show_problem(why:String):
	missing_problem=why
	var bg:=ColorRect.new()
	bg.color=INK
	bg.size=Vector2(BOARD)
	ui.add_child(bg)
	label(ui,Vector2(100,75),"KAGARI D  /  LOCAL PREVIEW",54,PAPER,true)
	label(ui,Vector2(103,177),why,29,GOLD)
	label(ui,Vector2(103,263),"Restore the packaged preview files from the Asset Lab checkout:",26,PAPER)
	label(ui,Vector2(103,324),BUNDLED_PATH+"/",32,GOLD)
	label(ui,Vector2(103,384),"KAGARI_SHOULDER_LEG.part00–09   +   motion.json",25,PAPER)
	label(ui,Vector2(103,461),"Press F5 again in the Asset Lab Godot project after restoring the files.",24,MUTED)
	label(ui,Vector2(103,518),"The historical V1/V2 viewer remains available as main.tscn.",23,MUTED)

func place(button:Control,x:int,y:int,w:int,h:int=45):
	button.position=Vector2(x,y)
	button.size=Vector2(w,h)
	button.add_theme_font_size_override("font_size",23)
	button.add_theme_font_override("font",text_font)
	ui.add_child(button)

func rig()->Skeleton3D:return subject.sk
func animator()->AnimationPlayer:return subject.animation

func set_frame(input:int):
	var f:=clampi(input,0,int(spec.end))
	animator().seek(float(f)/VIDEO_FPS,true)
	rig().force_update_all_bone_transforms()
	current_frame=f
	seek_bar.set_value_no_signal(f)
	meter.size.x=maxf(2.,399.*float(f)/float(spec.end))
	phase_mark.text=name_phase(spec.kind,f,int(spec.end),spec.beats)
	time_mark.text="%0.2fs  /  %0.2fs   ·   %s" % [float(f)/30.,float(spec.end)/30.,"½×" if playback<1. else "1×"]
	draw_state={}
	if spec.kind=="sword":
		var hand:=bone_world(rig(),"hand_r")
		sword_at(hand*grip_bind,(hand.basis*blade_bind).normalized())
	elif spec.kind=="bow":
		var grip_at:=bone_world(rig(),"hand_l")*grip_bind
		var draw_at:=bone_world(rig(),"hand_r")*draw_bind
		var aim:=(grip_at+Vector3(0,.045,0)-draw_at).normalized() if f<int(spec.release) else release_dir
		draw_state=bow_at(grip_at,draw_at,aim,f,int(spec.release),release_origin)

func configure_active(index:int):
	active=posmod(index,ORDER.size())
	selection.select(active)
	var shot:Array=ORDER[active]
	selected_name=shot[0]
	spec=manifest.clips[selected_name]
	key_rows=manifest.sample_data[selected_name]
	var a:=animator()
	a.stop()
	rig().reset_bone_poses()
	rig().force_update_all_bone_transforms()
	a.play(subject.clips[selected_name],0.)
	a.advance(0.)
	rig().force_update_all_bone_transforms()
	sword_root.hide()
	disable_bow()
	var first:Dictionary=key_rows[0]
	if spec.kind=="sword":
		var hand:=bone_world(rig(),"hand_r")
		grip_bind=hand.affine_inverse()*v(first.grip)
		blade_bind=(hand.basis.inverse()*v(first.blade_dir)).normalized()
	elif spec.kind=="bow":
		grip_bind=bone_world(rig(),"hand_l").affine_inverse()*v(first.grip)
		draw_bind=bone_world(rig(),"hand_r").affine_inverse()*v(first.draw)
		a.seek(float(int(spec.release)-1)/VIDEO_FPS,true)
		rig().force_update_all_bone_transforms()
		release_origin=bone_world(rig(),"hand_r")*draw_bind
		release_dir=(bone_world(rig(),"hand_l")*grip_bind+Vector3(0,.045,0)-release_origin).normalized()
	seek_bar.max_value=int(spec.end)
	mode.text=shot[2]
	detail.text=shot[3]
	title_index.text=shot[1]+" / 08"
	ui_hint.text="Bow release: draft timing, not an art sign-off." if spec.kind=="bow" else "Local playback only · SHA-256 adac77c8"
	apply_camera()
	clock=0.
	set_frame(0)
	set_running(true)

func apply_camera():
	var cam:Camera3D=subject.camera
	var angle:=deg_to_rad(float([ORDER[active][4],0.,86.,-137.][camera_index]))
	var target:=Vector3(.05,.96,.09)
	if spec.kind=="kick":target.y=.80
	if spec.kind=="bow":target.x=.12
	cam.position=target+Vector3(sin(angle)*4.4,.69,cos(angle)*4.4)
	cam.look_at(target)
	cam.size=2.30 if spec.kind in ["sword","bow"] else 1.98
	camera_button.text=CAMERA_TAGS[camera_index]

func set_running(value:bool):
	running=value
	play_button.text="Pause" if value else "Play"

func switch_play():
	if not running and current_frame==int(spec.end):
		clock=0.
		set_frame(0)
	set_running(not running)

func switch_speed():
	playback=.5 if is_equal_approx(playback,1.) else 1.
	speed_button.text="0.5×" if playback<1. else "1×"
	set_frame(current_frame)

func restart():
	clock=0.
	set_frame(0)
	set_running(true)

func cycle_camera():
	camera_index=(camera_index+1)%CAMERA_TAGS.size()
	apply_camera()

func seek_from_ui(value:float):
	set_running(false)
	clock=value/VIDEO_FPS
	set_frame(int(value))

func keyboard(event:InputEvent):
	if not loaded or not event is InputEventKey or not event.pressed or event.echo or event.alt_pressed or event.ctrl_pressed or event.meta_pressed:return
	var k:InputEventKey=event
	match k.physical_keycode:
		KEY_SPACE:switch_play()
		KEY_R:restart()
		KEY_C:cycle_camera()
		KEY_S:switch_speed()
		_:
			if k.physical_keycode>=KEY_1 and k.physical_keycode<=KEY_8:
				configure_active(k.physical_keycode-KEY_1)
			else:return
	root.set_input_as_handled()

func controls():
	var screen:=TextureRect.new()
	screen.texture=board.get_texture()
	screen.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	screen.stretch_mode=TextureRect.STRETCH_SCALE
	screen.mouse_filter=Control.MOUSE_FILTER_IGNORE
	ui.add_child(screen)
	screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for child in board.get_children():
		if child is Label and child.text.begins_with("ASH REQUIEM"):child.text="ASH REQUIEM   /   ASSET LAB   /   LOCAL D PREVIEW"
		if child is Label and child.text.begins_with("30 FPS"):child.text="EXACT D   ·   65 JOINTS   ·   53 IMPORTED CLIPS"
	board.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	(subject.pane as SubViewport).render_target_update_mode=SubViewport.UPDATE_ALWAYS
	selection=OptionButton.new()
	selection.clip_text=true
	for shot in ORDER:
		selection.add_item("%s   %s" % [shot[1],["Diagonal L → R","Diagonal R → L","Rising slash","Lead punch","Rear punch","Front kick","Side kick","Bow fire"][int(shot[1])-1]])
	place(selection,56,610,400)
	selection.item_selected.connect(configure_active)
	play_button=Button.new()
	speed_button=Button.new()
	restart_button=Button.new()
	camera_button=Button.new()
	for item in [[play_button,"Pause",56,670,124],[speed_button,"1×",189,670,90],
				 [restart_button,"Replay",288,670,168],[camera_button,"Proof angle",56,728,400]]:
		var b:Button=item[0];b.text=item[1];b.focus_mode=Control.FOCUS_NONE
		place(b,item[2],item[3],item[4])
	play_button.pressed.connect(switch_play)
	speed_button.pressed.connect(switch_speed)
	restart_button.pressed.connect(restart)
	camera_button.pressed.connect(cycle_camera)
	seek_bar=HSlider.new()
	seek_bar.step=1.
	seek_bar.scrollable=false
	place(seek_bar,56,789,400,30)
	seek_bar.value_changed.connect(seek_from_ui)
	ui_hint=label(ui,Vector2(57,827),"",19,GOLD)
	label(ui,Vector2(56,962),"1–8 clips  ·  Space play/pause  ·  S speed",17,MUTED)
	label(ui,Vector2(56,986),"R replay  ·  C angle  ·  drag slider to scrub",17,MUTED)
	root.window_input.connect(keyboard)

func tick_motion(delta:float):
	if not loaded or not running:return
	var end:=int(spec.end)
	clock=minf(float(end)/VIDEO_FPS,clock+maxf(0.,delta)*playback)
	var f:=mini(end,floori(clock*VIDEO_FPS+.00002))
	if f!=current_frame:set_frame(f)
	if f==end:set_running(false)

func _process(delta:float)->void:
	tick_motion(delta)

func matches_manifest(path:String)->bool:
	var hash:=FileAccess.get_sha256(path)
	# A pre-fix Windows checkout may still have Git's exact CRLF conversion.
	return hash==MOTION_HASH or hash==MOTION_CRLF_HASH

func matches_glb(path:String)->bool:
	return FileAccess.file_exists(path) and FileAccess.get_sha256(path)==GLB_HASH

func resolve_bundled_glb()->String:
	var folder:=ProjectSettings.globalize_path("res://../"+CACHE_PATH).simplify_path()
	var cached:=folder.path_join(GLB_NAME)
	if matches_glb(cached):return cached
	if DirAccess.make_dir_recursive_absolute(folder)!=OK:return ""
	var tmp:=cached+".%d.tmp" % OS.get_process_id()
	var dest:=FileAccess.open(tmp,FileAccess.WRITE)
	if dest==null:return ""
	for i in PART_COUNT:
		var src:=FileAccess.open(asset_dir.path_join("KAGARI_SHOULDER_LEG.part%02d" % i),FileAccess.READ)
		var length:=mini(PART_BYTES,GLB_BYTES-i*PART_BYTES)
		if src==null or src.get_length()!=length:
			dest.close()
			DirAccess.remove_absolute(tmp)
			return ""
		while src.get_position()<length:
			var want:=mini(1048576,length-src.get_position())
			var data:=src.get_buffer(want)
			if data.size()!=want or not dest.store_buffer(data):
				dest.close()
				DirAccess.remove_absolute(tmp)
				return ""
		src.close()
	dest.close()
	if not matches_glb(tmp):
		DirAccess.remove_absolute(tmp)
		return ""
	if DirAccess.rename_absolute(tmp,cached)!=OK:
		DirAccess.remove_absolute(tmp)
	if not matches_glb(cached):return ""
	return cached

func run():
	asset_dir=ProjectSettings.globalize_path("res://../"+BUNDLED_PATH).simplify_path()
	var explicit_assets:=false
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--asset-dir="):
			asset_dir=arg.trim_prefix("--asset-dir=")
			explicit_assets=true
		elif arg.begins_with("--verify="):verify_mode=arg.trim_prefix("--verify=")
		elif arg.begins_with("--screenshot="):screenshot=arg.trim_prefix("--screenshot=")
	var receipt:=asset_dir.path_join("motion.json")
	var glb:=asset_dir.path_join(GLB_NAME) if explicit_assets else ""
	if not FileAccess.file_exists(receipt):
		missing_problem="Preview manifest not found."
	elif not matches_manifest(receipt):
		missing_problem="The preview manifest checksum does not match."
	else:
		if not explicit_assets:glb=resolve_bundled_glb()
		if glb.is_empty() or not FileAccess.file_exists(glb):
			missing_problem="Preview model missing, damaged, or cannot be written."
		elif explicit_assets and not matches_glb(glb):
			missing_problem="The preview model checksum does not match."
	if verify_mode=="bundle":
		if not missing_problem.is_empty():return fail(missing_problem)
		var document:=GLTFDocument.new()
		var state:=GLTFState.new()
		if document.append_from_file(glb,state)!=OK or state.get_animations().size()!=53:
			return fail("Bundled GLB failed Godot import or expected 53-clip check")
		print("KAGARI_D_BUNDLE_OK ",GLB_HASH," clips=53 default_scene=",get_tree().current_scene!=null)
		quit()
		return
	if DisplayServer.get_name().to_lower()=="headless":return fail("Kagari D local preview needs a graphical Godot backend")
	make_ui()
	comp_font=SystemFont.new()
	comp_font.font_names=PackedStringArray(["Georgia","DejaVu Serif"])
	text_font=SystemFont.new()
	text_font.font_names=PackedStringArray(["Segoe UI","DejaVu Sans"])
	if missing_problem.is_empty():
		manifest=JSON.parse_string(FileAccess.get_file_as_string(receipt))
		if manifest.is_empty() or int(manifest.fps)!=30 or not setup_cards(glb):
			missing_problem="Godot could not open the exact preview files."
	if not missing_problem.is_empty():show_problem(missing_problem)
	if missing_problem!="":
		if not verify_mode.is_empty():
			await RenderingServer.frame_post_draw
			if verify_mode!="missing":return fail(missing_problem)
			if not save_screen():return fail("Could not record missing-asset setup screen")
			print("KAGARI_D_PREVIEW_SETUP_OK ",missing_problem)
			quit()
		return
	if verify_mode=="missing":return fail("Expected setup instead of asset playback")
	var a:=animator()
	a.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if subject.clips.size()!=53:return fail("Expected 53 imported clips")
	for shot in ORDER:
		var n:String=shot[0]
		if not subject.clips.has(n):return fail("Missing preview clip "+n)
		var clip:Animation=a.get_animation(subject.clips[n])
		if clip.loop_mode!=Animation.LOOP_NONE or absf(clip.length-float(manifest.clips[n].end)/VIDEO_FPS)>.0002:
			return fail("Unexpected clip clock "+n)
	subject.ground.position.y=float(manifest.rig_rebake.floor_m)
	controls()
	configure_active(0)
	loaded=true
	if verify_mode=="controls":await verify_controls()

func save_screen()->bool:
	if screenshot.is_empty():return true
	var snap:=root.get_texture().get_image()
	return snap!=null and not snap.is_empty() and snap.save_png(screenshot)==OK

func verify_controls():
	# Exercise the actual GUI signal path and its real actors, not a mock viewer.
	play_button.pressed.emit()
	if running:return fail("Pause button failed")
	clock=0.
	tick_motion(.4)
	if current_frame!=0:return fail("Paused motion advanced")
	speed_button.pressed.emit()
	if not is_equal_approx(playback,.5):return fail("Slow-speed button failed")
	play_button.pressed.emit()
	tick_motion(.4)
	if current_frame!=6:return fail("Slow speed did not advance 6 frames")
	speed_button.pressed.emit()
	tick_motion(.4)
	if current_frame!=18:return fail("Normal speed did not advance 12 more frames")
	restart_button.pressed.emit()
	if current_frame!=0 or not running:return fail("Replay did not reset")
	camera_button.pressed.emit()
	if camera_index!=1:return fail("Camera did not cycle")
	camera_index=0
	var max_error:=0.
	for i in range(ORDER.size()):
		selection.item_selected.emit(i)
		set_running(false)
		if active!=i:return fail("Clip selector did not change")
		for f in range(int(spec.end)+1):
			set_frame(f)
			max_error=maxf(max_error,frame_error(key_rows[f],rig()))
			if spec.kind=="sword" and not sword_root.visible:return fail("Missing scratch sword")
			if spec.kind=="bow":
				if not bow_parts[0].visible or not lines[0].visible:return fail("Missing bow or string")
				if f>=7 and f<int(spec.release):
					if not arrow.visible or draw_state.hand_to_nock_m>.00001:return fail("Bow draw lost nock")
	if max_error>.00001:return fail("Rig components do not match exact proof")
	if arrow.visible:return fail("Arrow persists after recovery")
	seek_bar.value=int(spec.release)-2
	if running or not arrow.visible or current_frame!=int(spec.release)-2:return fail("Direct scrub did not restore drawn arrow")
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	if not save_screen():return fail("Preview frame not captured")
	print("KAGARI_D_PREVIEW_CONTROLS_OK ",JSON.stringify({"clips":ORDER.size(),"max_pose_error_m":max_error,
		"display":DisplayServer.get_name(),"renderer":RenderingServer.get_current_rendering_method(),
		"exact_glb_sha256":GLB_HASH,"exact_manifest_sha256":MOTION_HASH,"scrub_bow":true,"pause":true,
		"normal_and_half_speed":true,"camera":true,"restart":true}))
	quit()
