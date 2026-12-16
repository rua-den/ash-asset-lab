extends Node
## Actual Godot raster frames: identical timing, cameras and scratch-only sword.
## Arguments after -- : exact V2, exact R1, fresh output dir, optional "pilot".
const V2_SHA := "c18967b22448582d8ae4e778b65d90d69e00cbf5c58c3e7b30d390ea782dceb2"
const R1_SHA := "13da4c7b1bc19dd43f7951839823542c0da5591e367c05c3ab1971dd7eb52c45"
const VIDEO_FPS := 30
const BOARD := Vector2i(1920,1080)
const TILE := Vector2i(881,806)
const SHOTS := [
	["Sprint_Loop", 71, 42.0, "01  /  RUN", 1.0],
	["Sword_Attack", 47, 38.0, "02  /  SLASH", 1.0],
	["Sprint_Loop", 55, -54.0, "03  /  RUN", 1.0],
	["Sword_Attack", 65, -35.0, "04  /  SLASH · 0.72×", 0.72],
]
const INK := Color("#14171c")
const GOLD := Color("#d7aa73")
const PAPER := Color("#eae4da")
const MUTED := Color("#a4a5ac")

var board:SubViewport
var title:Label
var action:Label
var count:Label
var data:Array[Dictionary]=[]
var out:String
var comp_font:SystemFont
var text_font:SystemFont
var pbr:ShaderMaterial

var root:Window:
	get:return get_tree().root

func _ready():
	run.call_deferred()

func quit(exit_code:int=0):
	get_tree().quit(exit_code)

func fail(why:String):
	printerr("MOTION_COMPARE_FAILURE  ", why)
	quit(1)

func find(n:Node, kind:String)->Node:
	if n.is_class(kind):return n
	for child in n.get_children():
		var hit:=find(child,kind)
		if hit:return hit
	return null

func label(parent:Node, at:Vector2, line:String, size_px:int, color:Color, serif:bool=false)->Label:
	var l:=Label.new()
	l.position=at
	l.text=line
	l.add_theme_color_override("font_color",color)
	l.add_theme_font_override("font",comp_font if serif else text_font)
	l.add_theme_font_size_override("font_size",size_px)
	l.mouse_filter=Control.MOUSE_FILTER_IGNORE
	parent.add_child(l)
	return l

func rect(at: Vector2, size:Vector2, color:Color):
	var r:=ColorRect.new()
	r.position=at
	r.size=size
	r.color=color
	board.add_child(r)
	return r

func standard(base:Color, metallic:float, rough:float)->StandardMaterial3D:
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=base
	mat.metallic=metallic
	mat.roughness=rough
	return mat

func mesh_at(parent:Node3D, mesh:Mesh, p:Vector3, mat:Material)->MeshInstance3D:
	var node:=MeshInstance3D.new()
	node.mesh=mesh
	node.material_override=mat
	node.position=p
	parent.add_child(node)
	return node

func sword(sk:Skeleton3D)->Node3D:
	# Stylized neutral demo prop, not ASH combat or a physical weapon design.
	var att:=BoneAttachment3D.new()
	att.bone_name="hand_r"
	sk.add_child(att)
	var mount:=Node3D.new()
	att.add_child(mount)
	mount.position=Vector3(-.017,.082,.001)
	mount.rotation_degrees=Vector3(10.,-3.,-7.5)
	var steel:=standard(Color("#d5dbe7"),.36,.28)
	var bevel:=standard(Color("#8f9bac"),.38,.36)
	var brass:=standard(Color("#927351"),.44,.42)
	var hide:=standard(Color("#281d20"),.0,.78)
	var surface:=SurfaceTool.new()
	var blade:=ArrayMesh.new()
	var sections: Array[Vector3]=[Vector3(.060,.033,.0065),Vector3(.158,.032,.0065),Vector3(.570,.026,.0056),
								 Vector3(.660,.018,.004),Vector3(.735,.0005,.0006)]
	var section:=[]
	for k in sections:
		section.append([Vector3(k.z,k.y*.18,k.x),Vector3(0,k.y,k.x),Vector3(-k.z,k.y*.18,k.x),Vector3(0,-k.y,k.x)])
	for m in [0,1]:
		surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		surface.set_material(steel if m==0 else bevel)
		for j in range(section.size()-1):
			for i in range(m*2,m*2+2):
				var k:=(i+1)%4
				var quad:=[section[j][i],section[j+1][i],section[j+1][k],section[j][k]]
				for index in [0,1,2,0,2,3]:surface.add_vertex(quad[index])
		surface.generate_normals()
		surface.commit(blade)
	mesh_at(mount,blade,Vector3.ZERO,null)
	# Brass guard/finials and a dark oval grip.
	var guard:=BoxMesh.new()
	guard.size=Vector3(.029,.157,.023)
	mesh_at(mount,guard,Vector3(0,0,.053),brass)
	for y in [-.080,.080]:
		var finial:=SphereMesh.new()
		finial.radius=.015
		finial.height=.025
		finial.radial_segments=10
		finial.rings=5
		mesh_at(mount,finial,Vector3(0,y,.053),brass)
	var grip:=CylinderMesh.new()
	grip.top_radius=.0145
	grip.bottom_radius=.0165
	grip.height=.142
	grip.radial_segments=10
	var handle:=mesh_at(mount,grip,Vector3(0,0,-.024),hide)
	handle.rotation_degrees.x=90
	var pommel:=SphereMesh.new()
	pommel.radius=.019
	pommel.height=.034
	pommel.radial_segments=10
	pommel.rings=5
	mesh_at(mount,pommel,Vector3(0,0,-.097),brass)
	return mount

func light(parent:Node3D, rot:Vector3, color:Color, strength:float, shadows:bool):
	var l:=DirectionalLight3D.new()
	l.rotation_degrees=rot
	l.light_color=color
	l.light_energy=strength
	l.shadow_enabled=shadows
	l.directional_shadow_max_distance=8.
	parent.add_child(l)

func make_stage(path:String, x:int)->Dictionary:
	var pane:=SubViewport.new()
	pane.size=TILE
	pane.own_world_3d=true
	pane.msaa_3d=Viewport.MSAA_2X
	board.add_child(pane)
	var td:=TextureRect.new()
	td.position=Vector2(x,146)
	td.size=Vector2(TILE)
	td.texture=pane.get_texture()
	td.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	board.add_child(td)
	var stage:=Node3D.new()
	pane.add_child(stage)
	var env:=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("#22262e")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("#dad9e2")
	env.ambient_light_energy=.53
	var world:=WorldEnvironment.new()
	world.environment=env
	stage.add_child(world)
	light(stage,Vector3(-38,-41,5),Color("#fff0dc"),.98,true)
	light(stage,Vector3(-31,164,-16),Color("#b9ccf4"),.66,false)
	light(stage,Vector3(-26,48,-20),Color("#ead1b9"),.30,false)
	var ground:=PlaneMesh.new()
	ground.size=Vector2(130,130)
	var floor_node:=mesh_at(stage,ground,Vector3(0,-.042,0),pbr.duplicate())
	var cam:=Camera3D.new()
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.near=.04
	cam.far=30.
	stage.add_child(cam)
	cam.current=true
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(path,state)!=OK:return {}
	var actor:=doc.generate_scene(state) as Node3D
	if not actor:return {}
	stage.add_child(actor)
	var sk:=find(actor,"Skeleton3D") as Skeleton3D
	var anim:=find(actor,"AnimationPlayer") as AnimationPlayer
	if not sk or not anim or sk.get_bone_count()!=65:return {}
	var clips:={}
	for key in anim.get_animation_list():
		clips[String(key).get_slice("_Armature",0)]=key
	for required in ["Sprint_Loop","Sword_Attack"]:
		if not clips.has(required):return {}
		anim.set_blend_time(clips[required],clips[required],0.)
	var prop:=sword(sk)
	return {"pane":pane,"camera":cam,"actor":actor,"animation":anim,"sk":sk,
		"prop":prop,"clips":clips,"ground":floor_node}

func setup(v2:String, r1:String)->bool:
	comp_font=SystemFont.new()
	comp_font.font_names=PackedStringArray(["Cormorant Garamond","DejaVu Serif"])
	text_font=SystemFont.new()
	text_font.font_names=PackedStringArray(["Inter","DejaVu Sans"])
	board=SubViewport.new()
	board.size=BOARD
	board.render_target_update_mode=SubViewport.UPDATE_ONCE
	root.add_child(board)
	pbr=ShaderMaterial.new()
	pbr.shader=Shader.new()
	pbr.shader.code="""shader_type spatial;
	uniform float scroll=0.0;
	void fragment(){
		vec2 p=(UV-vec2(0.5))*130.;
		float gridx=1.0-smoothstep(0.006,0.013,abs(fract(p.x*2.0-.5)-.5));
		float gridz=1.0-smoothstep(0.008,0.019,abs(fract((p.y+scroll)*2.0-.5)-.5));
		float fade=1.0-smoothstep(0.5,3.5,length(p));
		float d=0.012+0.009*fade+(max(gridx,gridz))*fade*0.011;
		ALBEDO=vec3(d,d*1.13,d*1.35);
		ROUGHNESS=.96;
	}"""
	rect(Vector2.ZERO,Vector2(BOARD),INK)
	for offsets in [Vector2(55,145),Vector2(983,145)]:
		rect(offsets,Vector2(TILE)+Vector2(2,2),Color("#393a41"))
	data=[make_stage(v2,56),make_stage(r1,984)]
	if data[0].is_empty() or data[1].is_empty():return false
	title=label(board,Vector2(55,13),"K A G A R I",58,PAPER,true)
	label(board,Vector2(383,42),"ASH REQUIEM    /    ASSET LAB    /    MOTION COMPARISON",21,GOLD)
	label(board,Vector2(1541,39),"GODOT 4.7.2  ·  LIVE RENDER",19,MUTED)
	rect(Vector2(55,88),Vector2(1812,1),Color("#6d5746"))
	label(board,Vector2(57,105),"BEFORE   /   FROZEN V2",24,PAPER)
	label(board,Vector2(985,105),"AFTER   /   KAGARI R1",24,GOLD)
	rect(Vector2(55,974),Vector2(1812,1),Color("#40414a"))
	action=label(board,Vector2(55,1001),"",23,PAPER)
	count=label(board,Vector2(480,1004),"",19,MUTED)
	label(board,Vector2(1327,1006),"SAME CAMERA, LIGHT AND MOTION ON BOTH SIDES",17,MUTED)
	return data[0].clips.keys()==data[1].clips.keys()

func pose(s:Dictionary, shot:Array, f:int)->Array:
	var name:String=s.clips[shot[0]]
	var clip:Animation=s.animation.get_animation(name)
	var t:=float(f)/VIDEO_FPS*float(shot[4])
	if shot[0]=="Sprint_Loop":
		t=fmod(t,clip.length)
	else:
		t=min(t,clip.length)
	s.animation.play(name)
	s.animation.pause()
	s.animation.seek(t,true)
	s.camera.size=2.40 if shot[0]=="Sword_Attack" else 2.15
	s.prop.visible=shot[0]=="Sword_Attack"
	var yaw:=deg_to_rad(float(shot[2]))
	var target:=Vector3(0,.85,0)
	s.camera.position=target+Vector3(sin(yaw)*4.3,1.06,cos(yaw)*4.3)
	s.camera.look_at(target)
	var floor_mat:ShaderMaterial=s.ground.material_override
	floor_mat.set_shader_parameter("scroll", float(f)/VIDEO_FPS*1.40 if shot[0]=="Sprint_Loop" else 0.)
	var index:int=s.sk.find_bone("hand_r")
	return [t,s.sk.get_bone_global_pose(index)]

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()<3:return fail("V2 reference, R1 variant and output paths required")
	if DisplayServer.get_name().to_lower()=="headless":
		return fail("Godot needs its real renderer, not the dummy headless driver")
	if FileAccess.get_sha256(args[0])!=V2_SHA or FileAccess.get_sha256(args[1])!=R1_SHA:
		return fail("Unexpected source model hash")
	out=args[2]
	var mkdir_result:=DirAccess.make_dir_recursive_absolute(out)
	if mkdir_result!=OK:return fail("Couldn't create frame directory")
	var pilot:=args.size()>3 and args[3]=="pilot"
	if not setup(args[0],args[1]):return fail("Failed to load or match both exact GLBs")
	root.content_scale_size=Vector2i(850,480)
	var frame_number:=0
	var captures:=0
	for shot in SHOTS:
		action.text=shot[3]
		for f in range(shot[1]):
			if pilot and f not in [0,6,14,21,34]:
				frame_number+=1
				continue
			var pair:=[]
			for s in data:
				pair.append(pose(s,shot,f))
				s.pane.render_target_update_mode=SubViewport.UPDATE_ONCE
			if not is_equal_approx(pair[0][0],pair[1][0]) or not pair[0][1].is_equal_approx(pair[1][1]):
				return fail("Hand poses or timing differ at frame %d" % frame_number)
			count.text="%s  ·  animation preview" % shot[0]
			board.render_target_update_mode=SubViewport.UPDATE_ONCE
			await RenderingServer.frame_post_draw
			var pixels:=board.get_texture().get_image()
			if pixels==null or pixels.is_empty() or pixels.get_size()!=BOARD:
				return fail("No rendered 1920x1080 framebuffer")
			var path:=out.path_join("frame_%04d.png" % frame_number)
			if pixels.save_png(path)!=OK:return fail("Could not save framebuffer")
			frame_number+=1
			captures+=1
			if frame_number%30==1:print("MOTION_COMPARE_FRAME ",frame_number," ",shot[0])
	print("MOTION_COMPARE_OK ",JSON.stringify({"frames":captures,"fps":VIDEO_FPS,"viewport":[BOARD.x,BOARD.y],
		"godot":Engine.get_version_info()["string"],"renderer":RenderingServer.get_current_rendering_method(),
		"adapter":RenderingServer.get_video_adapter_name(),"v2_sha256":V2_SHA,"r1_sha256":R1_SHA,
		"shots":SHOTS,"shared_sword":"hand_r scratch prop, slash only","hand_pose_sync":true}))
	quit()
