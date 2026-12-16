extends RefCounted
## Verified Kagari viewport face review bytes, shared by the sandbox and motion studio.
const GLB_HASH:="5227dde4f8b1a1426c2f8ffcc7688b5e540fb389373da37cae7a9ead14c80b50"
const BASE_BIN_START:=2546160
const BASE_BIN_BYTES:=74897360
const REFINEMENT_HEADER_BYTES:=2578864
const REFINEMENT_TAIL_BYTES:=3977656
const PORTRAIT_SUFFIX_PART_BYTES:=5250000
const PORTRAIT_SUFFIX_BYTES:=7973652
const REFINEMENT_NAME:="KAGARI_VIEWPORT_FACE.glb"
const MOTION_CRLF_HASH:="6093598c87bbd0e9aa43f05b6eafbce74c3db369a24aa80818766010402b52bb"
const MOTION_HASH:="70e4527568ad01ec83bc32de65899f928bc7a88dac89e738a9d34fa7414d165b"
const BUNDLED_PATH:="input/kagari_d_preview"
const CACHE_PATH:="output/kagari_d_preview"
const PART_BYTES:=8280000
const PART_COUNT:=10
const GLB_BYTES:=77443520

static func bundled_dir()->String:
	return ProjectSettings.globalize_path("res://../"+BUNDLED_PATH).simplify_path()

static func matches_manifest(path:String)->bool:
	var hash:=FileAccess.get_sha256(path)
	# A pre-fix Windows checkout may still have Git's exact CRLF conversion.
	return hash==MOTION_HASH or hash==MOTION_CRLF_HASH

static func matches_glb(path:String)->bool:
	return FileAccess.file_exists(path) and FileAccess.get_sha256(path)==GLB_HASH

static func _stream_base_bin(asset_dir:String, dest:FileAccess)->bool:
	# Skip the archived D header. Only write bytes belonging to the review GLB.
	var remaining:=BASE_BIN_BYTES
	for i in PART_COUNT:
		var src:=FileAccess.open(asset_dir.path_join("KAGARI_SHOULDER_LEG.part%02d" % i),FileAccess.READ)
		var length:=mini(PART_BYTES,GLB_BYTES-i*PART_BYTES)
		if src==null or src.get_length()!=length:
			return false
		var offset:=BASE_BIN_START if i==0 else 0
		src.seek(offset)
		var count:=mini(length-offset,remaining)
		var ok:=_stream(src,dest,count)
		src.close()
		if not ok:
			return false
		remaining-=count
	return remaining==0

static func _stream(src:FileAccess, dest:FileAccess, length:int)->bool:
	while length>0:
		var count:=mini(length,1048576)
		var data:=src.get_buffer(count)
		if data.size()!=count or not dest.store_buffer(data):return false
		length-=count
	return true

static func _stream_portrait_suffix(asset_dir:String, dest:FileAccess)->bool:
	var remaining:=PORTRAIT_SUFFIX_BYTES
	var part:=0
	while remaining>0:
		var count:=mini(PORTRAIT_SUFFIX_PART_BYTES,remaining)
		var src:=FileAccess.open(asset_dir.path_join("kagari_portrait_suffix.part%02d" % part),FileAccess.READ)
		if src==null or src.get_length()!=count:return false
		var ok:=_stream(src,dest,count)
		src.close()
		if not ok:return false
		remaining-=count
		part+=1
	return true

static func resolve_bundled_glb(asset_dir:String)->String:
	var folder:=ProjectSettings.globalize_path("res://../"+CACHE_PATH).simplify_path()
	var target:=folder.path_join(REFINEMENT_NAME)
	if matches_glb(target):return target
	var head:=FileAccess.open(asset_dir.path_join("kagari_refinement_header.bin"),FileAccess.READ)
	var tail:=FileAccess.open(asset_dir.path_join("kagari_refinement_tail.bin"),FileAccess.READ)
	if head==null or tail==null or head.get_length()!=REFINEMENT_HEADER_BYTES or tail.get_length()!=REFINEMENT_TAIL_BYTES:
		return ""
	if DirAccess.make_dir_recursive_absolute(folder)!=OK:return ""
	var temp:=target+".%d.tmp" % OS.get_process_id()
	var dest:=FileAccess.open(temp,FileAccess.WRITE)
	if dest==null:return ""
	var ok:=_stream(head,dest,REFINEMENT_HEADER_BYTES) and _stream_base_bin(asset_dir,dest) and _stream(tail,dest,REFINEMENT_TAIL_BYTES) and _stream_portrait_suffix(asset_dir,dest)
	dest.close()
	if not ok or not matches_glb(temp):
		DirAccess.remove_absolute(temp)
		return ""
	if DirAccess.rename_absolute(temp,target)!=OK:
		DirAccess.remove_absolute(temp)
	return target if matches_glb(target) else ""
