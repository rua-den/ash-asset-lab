extends "../kagari_r1/motion_compare_runtime.gd"
## Actual Asset Lab raster proof of the exact imported 53-clip GLB.
## Preview-only equipment and timing marks; never ASH production.
const ORDER=[
	["KGR_Slash_Diag_LR_V1","01","Diagonal slash","CHARACTER LEFT → RIGHT", 18.0],
	["KGR_Slash_Diag_RL_V1","02","Diagonal slash","CHARACTER RIGHT → LEFT",-17.0],
	["KGR_Slash_Rising_V1","03","Rising slash","LOW → HIGH",27.0],
	["KGR_Punch_Lead_V1","04","Lead straight","LEFT HAND  /  RETIMED CANONICAL JAB",-49.0],
	["KGR_Punch_Rear_V1","05","Rear straight","RIGHT HAND  /  RETIMED CANONICAL CROSS",49.0],
	["KGR_Kick_Front_V1","06","Front kick","RIGHT LEG  /  LEFT PLANT",-68.0],
	["KGR_Kick_Side_V1","07","Side kick","LEFT LEG  /  RIGHT PLANT",23.0],
	["KGR_Bow_Fire_V1","08","Bow fire","READY  /  DRAW  /  HOLD  /  RELEASE",23.0],
]
const STAGE:=Vector2i(1334,886)
const LEFT:=Color("#6faec4")
const RIGHT:=Color("#dba56b")

var subject:Dictionary
var sword_root:Node3D
var bow_parts:Array[MeshInstance3D]=[]
var bow_caps:Array[MeshInstance3D]=[]
var lines:Array[MeshInstance3D]=[]
var arrow:MeshInstance3D
var arrow_feather:MeshInstance3D
var gold:Material
var brown:Material
var cream:Material
var steel:Material
var stage:Node3D
var meter:ColorRect
var mode:Label
var phase_mark:Label
var title_index:Label
var detail:Label
var time_mark:Label
var manifest:Dictionary

func v(a:Array)->Vector3:
	return Vector3(float(a[0]),float(a[1]),float(a[2]))

func segment_shell(rgb:Color,radius:float,metallic:float)->MeshInstance3D:
	var c:=CylinderMesh.new()
	c.radial_segments=8
	c.rings=1
	c.top_radius=radius
	c.bottom_radius=radius
	c.height=1.
	return mesh_at(stage,c,Vector3.ZERO,standard(rgb,metallic,.57))

func span(o:MeshInstance3D,a:Vector3,b:Vector3):
	var delta:=b-a
	if delta.length()<=.0001:
		o.visible=false
		return
	o.visible=true
	var y:=delta.normalized()
	var second:=Vector3.RIGHT if absf(y.dot(Vector3.RIGHT))<.91 else Vector3.FORWARD
	var x:=second.cross(y).normalized()
	var z:=x.cross(y).normalized()
	o.transform=Transform3D(Basis(x,y*delta.length(),z),(a+b)*.5)

func make_equipment():
	stage=(subject.ground as Node3D).get_parent()
	sword_root=subject.prop
	sword_root.reparent(stage)
	sword_root.hide()
	for i in range(14):
		bow_parts.append(segment_shell(Color("#85644c") if i in [0,13] else Color("#522d20"),.014 if i in [0,13] else .020,.22))
	for i in range(3):
		bow_caps.append(segment_shell(Color("#978269"),.022 if i==1 else .019,.20))
	for i in range(2):lines.append(segment_shell(Color("#dbd1ad"),.0026,.13))
	arrow=segment_shell(Color("#d6a76a"),.0065,.35)
	arrow_feather=segment_shell(Color("#a75244"),.014,.00)
	disable_bow()

func disable_bow():
	for x in bow_parts+bow_caps+lines:x.hide()
	arrow.hide()
	arrow_feather.hide()

func bone_world(sk:Skeleton3D,n:String)->Transform3D:
	return sk.global_transform*sk.get_bone_global_pose(sk.find_bone(n))

func sword_at(at:Vector3,axis:Vector3):
	var z:=axis.normalized()
	var world_up:=Vector3.UP if absf(z.dot(Vector3.UP))<.95 else Vector3.RIGHT
	var x:=world_up.cross(z).normalized()
	var y:=z.cross(x).normalized()
	sword_root.transform=Transform3D(Basis(x,y,z),at)
	sword_root.show()

func bow_at(at:Vector3,nock:Vector3,dir:Vector3,f:int,release:int, origin_shot:Vector3)->Dictionary:
	var up:=(Vector3.UP-dir*Vector3.UP.dot(dir)).normalized()
	var use_string:=f>=7 and f<release
	var pull:=clampf((at-nock).dot(dir),.115,.68) if use_string else .125
	var max_warp:=clampf((pull-.115)/.58,0.,1.)
	var hinge:=.045+.021*max_warp
	var arc:=[]
	for i in range(15):
		var a:=float(i-7)/7.
		var swing:=.20*pow(absf(a),1.69)-.016*sin(PI*absf(a))+hinge*a*a
		arc.append(at+up*(a*(.558-.049*max_warp))-dir*swing)
	for i in range(14):span(bow_parts[i],arc[i],arc[i+1])
	span(bow_caps[0],arc[0],arc[1])
	span(bow_caps[1],at-up*.053,at+up*.053)
	span(bow_caps[2],arc[-2],arc[-1])
	var centre := at-dir*.175+up*.033
	if use_string:centre=nock
	elif f>=release and f<release+5:
		var dt:=float(f-release)/4.
		centre+=dir*(sin(dt*TAU*1.25)*.067*(1.-dt))
	span(lines[0],arc[0],centre)
	span(lines[1],centre,arc[-1])
	var draw_origin:=centre
	if f>=release:draw_origin=origin_shot+dir*(float(f-release)*.255)
	if f>=7 and f<release+11:
		span(arrow,draw_origin,draw_origin+dir*.75)
		span(arrow_feather,draw_origin+dir*.06,draw_origin+dir*.17)
	else:
		arrow.hide()
		arrow_feather.hide()
	return {"center":centre,"hand_to_nock_m":centre.distance_to(nock) if use_string else 0.}

func setup_cards(path:String)->bool:
	comp_font=SystemFont.new()
	comp_font.font_names=PackedStringArray(["Cormorant Garamond","DejaVu Serif"])
	text_font=SystemFont.new()
	text_font.font_names=PackedStringArray(["DejaVu Sans"])
	board=SubViewport.new()
	board.size=BOARD
	board.render_target_update_mode=SubViewport.UPDATE_ONCE
	root.add_child(board)
	pbr=ShaderMaterial.new()
	pbr.shader=Shader.new()
	pbr.shader.code="""shader_type spatial;
		void fragment(){
			vec2 p=(UV-vec2(0.5))*130.;
			float x=1.-smoothstep(.007,.018,abs(fract(p.x*2.-.5)-.5));
			float z=1.-smoothstep(.007,.018,abs(fract(p.y*2.-.5)-.5));
			float fade=1.-smoothstep(.7,4.7,length(p));
			ALBEDO=vec3(.017,.020,.028)+max(x,z)*fade*vec3(.025,.027,.033);
			ROUGHNESS=.91;
		}"""
	rect(Vector2.ZERO,Vector2(BOARD),INK)
	rect(Vector2(522,119),Vector2(STAGE)+Vector2(4,4),Color("#50443d"))
	subject=make_stage(path,524)
	if subject.is_empty():return false
	var vp:SubViewport=subject.pane
	vp.size=STAGE
	for obj in board.get_children():
		if obj is TextureRect:
			obj.position=Vector2(524,121)
			obj.size=Vector2(STAGE)
	label(board,Vector2(54,21),"K A G A R I",58,PAPER,true)
	label(board,Vector2(398,49),"ASH REQUIEM   /   ASSET LAB   /   GAME ANIMATION STUDY",21,GOLD)
	label(board,Vector2(1514,49),"GODOT 4.7.2   ·   ACTUAL GLB",18,MUTED)
	rect(Vector2(53,91),Vector2(1810,1),Color("#655246"))
	title_index=label(board,Vector2(56,144),"",62,GOLD,true)
	mode=label(board,Vector2(56,245),"",39,PAPER,true)
	detail=label(board,Vector2(58,310),"",14,MUTED)
	label(board,Vector2(62,428),"CURRENT PHASE",16,MUTED)
	phase_mark=label(board,Vector2(56,471),"",28,PAPER)
	rect(Vector2(57,526),Vector2(399,2),Color("#3e4048"))
	meter=rect(Vector2(57,525),Vector2(5,4),GOLD)
	time_mark=label(board,Vector2(57,557),"",19,MUTED)
	label(board,Vector2(57,869),"LAB PREVIEW    /    NO GAMEPLAY",17,MUTED)
	label(board,Vector2(57,918),"L / R = character's own sides",16,MUTED)
	rect(Vector2(55,1029),Vector2(1812,1),Color("#3f3d40"))
	label(board,Vector2(55,1041),"30 FPS PLAYBACK  ·  65 JOINTS  ·  ORIGINAL 45 CLIPS RETAINED",17,MUTED)
	label(board,Vector2(1294,1041),"SWORD / BOW ARE LAB PREVIEW PROPS",17,MUTED)
	make_equipment()
	subject.ground.position.y=-.018
	return true

func frame_error(row:Dictionary,sk:Skeleton3D)->float:
	var e:=0.
	for n in ["hand_r","hand_l","foot_r","foot_l"]:
		if row.has(n):e=maxf(e,bone_world(sk,n).origin.distance_to(v(row[n])))
	return e

func name_phase(which:String, f:int,end:int,beat:Array)->String:
	if which=="bow":
		if f<int(beat[1]):return "Raise / ready"
		if f<int(beat[2]):return "Draw"
		if f<int(beat[3]):return "Hold / aim"
		if f<int(beat[3])+4:return "Release"
		return "Recover"
	if f < int(beat[1]):return "Guard / anticipate"
	if f < int(beat[2]):return "Drive"
	if f < int(beat[2])+3:return "Strike"
	if f <= int(beat[3]):return "Follow-through"
	if f==end:return "Recover / guard"
	return "Recover"

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=4 and args.size()!=5:return fail("GLB exact hash, motion.json, output dir, [pilot]")
	if FileAccess.get_sha256(args[0])!=args[1]:return fail("GLB hash mismatch")
	var inspect:=args.size()==5 and args[4]=="opposite"
	var pilot:=args.size()==5 and args[4] in ["pilot","opposite"]
	var lite:=args.size()==5 and args[4]=="lite"
	if DisplayServer.get_name().to_lower()=="headless":return fail("Real renderer required")
	out=args[3]
	if DirAccess.make_dir_recursive_absolute(out)!=OK:return fail("Cannot create output")
	manifest=JSON.parse_string(FileAccess.get_file_as_string(args[2]))
	if manifest.is_empty() or manifest.fps!=30:return fail("No 30Hz manifest")
	if not setup_cards(args[0]):return fail("Cannot instantiate exact GLB")
	var sk:Skeleton3D=subject.sk
	var a:AnimationPlayer=subject.animation
	a.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if subject.clips.size()!=53:return fail("Expected 53 imported clips")
	for n in manifest.existing:
		if not subject.clips.has(n):return fail("Missing protected "+n)
	var report:={}
	var count:=0
	# At WIP proof stage permit diagnostic error reporting; only a small
	# validated value may be accepted in the final run.
	for shot in ORDER:
		var name:String=shot[0]
		if not subject.clips.has(name):return fail("Missing "+name)
		var k:Dictionary=manifest.clips[name]
		var rows:Array=manifest.sample_data[name]
		var clip_id:StringName=subject.clips[name]
		var clip:Animation=a.get_animation(clip_id)
		var f_end:=int(k.end)
		if absf(float(f_end)/VIDEO_FPS-clip.length)>.0002 or clip.loop_mode!=Animation.LOOP_NONE:
			return fail("Duration or loop drift: "+name)
		var kind:String=k.kind
		var cam:Camera3D=subject.camera
		var angle:=deg_to_rad(float(shot[4])-(85. if inspect else 0.))
		var target:=Vector3(.05,.96,.09)
		if kind=="kick":target.y=.80
		if kind=="bow":target.x=.12
		if inspect:target.y=1.30
		var arm_zoom:=2.30 if kind in ["sword","bow"] else 1.98
		cam.position=target+Vector3(sin(angle)*4.4,.69,cos(angle)*4.4)
		cam.look_at(target)
		cam.size=1.49 if inspect else arm_zoom
		title_index.text=shot[1]+" / 08"
		mode.text=shot[2]
		detail.text=shot[3]
		a.stop()
		sk.reset_bone_poses()
		sk.force_update_all_bone_transforms()
		subject.ground.position.y=float(manifest.get("rig_rebake",{}).get("floor_m",-.054 if kind=="retarget" else -.017))
		a.play(clip_id,0.)
		a.advance(0.)
		sword_root.hide()
		disable_bow()
		var hand0:=Transform3D.IDENTITY
		var hand1:=Transform3D.IDENTITY
		var bind0:=Vector3.ZERO
		var bind1:=Vector3.ZERO
		var bind_dir:=Vector3.FORWARD
		var shot_origin:=Vector3.ZERO
		var shot_dir:=Vector3.ZERO
		var max_err:=0.
		var max_grip:=0.
		var max_axis:=0.
		var end_frames:=[]
		var pose_rows:=[]
		var states:={}
		for f in range(f_end+1):
			if f>0:a.advance(1./VIDEO_FPS)
			sk.force_update_all_bone_transforms()
			var r:Dictionary=rows[f]
			var e:=frame_error(r,sk)
			if absf(a.current_animation_position-f/float(VIDEO_FPS))>.0004:return fail("Clock/sample drift "+name+" "+str(f))
			max_err=maxf(max_err,e)
			if kind=="sword":
				hand0=bone_world(sk,"hand_r")
				if f==0:
					bind0=hand0.affine_inverse()*v(r.grip)
					bind_dir=(hand0.basis.inverse()*v(r.blade_dir)).normalized()
				var grip_at:=hand0*bind0
				var dir:=(hand0.basis*bind_dir).normalized()
				max_grip=maxf(max_grip,grip_at.distance_to(v(r.grip)))
				max_axis=maxf(max_axis,rad_to_deg(dir.angle_to(v(r.blade_dir).normalized())))
				sword_at(grip_at,dir)
			elif kind=="bow":
				hand0=bone_world(sk,"hand_l")
				hand1=bone_world(sk,"hand_r")
				if f==0:
					bind0=hand0.affine_inverse()*v(r.grip)
					bind1=hand1.affine_inverse()*v(r.draw)
				var grip_at:=hand0*bind0
				var draw_at:=hand1*bind1
				var aim_now:=(grip_at+Vector3(0,.045,0)-draw_at).normalized()
				if f==int(k.release)-1:
					shot_origin=draw_at
					shot_dir=aim_now
				if f>=int(k.release):aim_now=shot_dir
				max_grip=maxf(max_grip,maxf(grip_at.distance_to(v(r.grip)),draw_at.distance_to(v(r.draw))))
				states=bow_at(grip_at,draw_at,aim_now,f,int(k.release),shot_origin)
			var tag:=name_phase(kind,f,f_end,k.beats)
			phase_mark.text=tag
			time_mark.text="%04.2fs    /    %04.2fs" % [float(f)/30.,clip.length]
			meter.size.x=maxf(2.,399.*float(f)/float(f_end))
			var keep:bool=f in Array(k.beats).map(func(x): return int(x)) or f==int(k.beats[2])+2
			if (not pilot and (not lite or f%2==0 or f==f_end)) or (pilot and keep):
				board.render_target_update_mode=SubViewport.UPDATE_ONCE
				(subject.pane as SubViewport).render_target_update_mode=SubViewport.UPDATE_ONCE
				await RenderingServer.frame_post_draw
				var png:=board.get_texture().get_image()
				if png==null or png.is_empty() or png.get_size()!=BOARD:return fail("No graphical 1080p frame")
				var padding:=(4 if lite else 7) if (f==0 or f==f_end) and not pilot else 1
				for i in range(padding):
					if (png.save_jpg(out.path_join("frame_%04d.jpg"%count),.93) if lite else png.save_png(out.path_join("frame_%04d.png"%count)))!=OK:return fail("Failed frame write")
					if keep and i==0:
						end_frames.append({"phase":tag,"frame":f,"encoded_frame":count})
					count+=1
			pose_rows.append({"f":f,"pose_error_m":e,"t":a.current_animation_position})
		report[name]={"duration":clip.length,"samples":rows.size(),"max_body_pose_error_m":max_err,
			"max_grip_expected_error_m":max_grip,"sword_max_axis_disagreement_degrees":max_axis,
			"review_frames":end_frames,"timing_samples":pose_rows}
		print("KGR_GODOT_ACTION ",name," ",rows.size()," pose-error=",max_err," grip=",max_grip," axis=",max_axis)
	var file:=FileAccess.open(out.path_join("godot-motion.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"exact_glb_sha256":args[1],"fps":VIDEO_FPS,
		"engine":Engine.get_version_info()["string"],"renderer":RenderingServer.get_current_rendering_method(),
		"adapter":RenderingServer.get_video_adapter_name(),"display":DisplayServer.get_name(),
		"actual_rendered_1080p_frames":count,"result":report,"pilot":pilot,"video_capture_fps":15 if lite else 30,"lite":lite},"  ")+"\n")
	file.close()
	print("KGR_GODOT_RENDER_OK ",count," ",args[1])
	quit()
