extends RefCounted
## Verified Kagari D release bytes, shared by the sandbox and motion studio.
const BASE_GLB_HASH:="adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d"
const GLB_HASH:="02390cd3f06907a20a97243500e7b6e765580cf1cd71ec14a29e9275bb462730"
const BASE_BIN_START:=2546160
const BASE_BIN_BYTES:=74897360
const REFINEMENT_HEADER_BYTES:=2547988
const REFINEMENT_TAIL_BYTES:=1421896
const REFINEMENT_NAME:="KAGARI_D_REFINEMENT.glb"
const MOTION_CRLF_HASH:="6093598c87bbd0e9aa43f05b6eafbce74c3db369a24aa80818766010402b52bb"
const MOTION_HASH:="70e4527568ad01ec83bc32de65899f928bc7a88dac89e738a9d34fa7414d165b"
const BUNDLED_PATH:="input/kagari_d_preview"
const CACHE_PATH:="output/kagari_d_preview"
const GLB_NAME:="KAGARI_SHOULDER_LEG.glb"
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

static func matches_base_glb(path:String)->bool:
	return FileAccess.file_exists(path) and FileAccess.get_sha256(path)==BASE_GLB_HASH

static func _resolve_original(asset_dir:String)->String:
	var folder:=ProjectSettings.globalize_path("res://../"+CACHE_PATH).simplify_path()
	var cached:=folder.path_join(GLB_NAME)
	if matches_base_glb(cached):return cached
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
	if not matches_base_glb(tmp):
		DirAccess.remove_absolute(tmp)
		return ""
	if DirAccess.rename_absolute(tmp,cached)!=OK:
		DirAccess.remove_absolute(tmp)
	if not matches_base_glb(cached):return ""
	return cached

static func _stream(src:FileAccess, dest:FileAccess, length:int)->bool:
	while length>0:
		var count:=mini(length,1048576)
		var data:=src.get_buffer(count)
		if data.size()!=count or not dest.store_buffer(data):return false
		length-=count
	return true

static func resolve_bundled_glb(asset_dir:String)->String:
	var folder:=ProjectSettings.globalize_path("res://../"+CACHE_PATH).simplify_path()
	var target:=folder.path_join(REFINEMENT_NAME)
	if matches_glb(target):return target
	var head:=FileAccess.open(asset_dir.path_join("kagari_refinement_header.bin"),FileAccess.READ)
	var tail:=FileAccess.open(asset_dir.path_join("kagari_refinement_tail.bin"),FileAccess.READ)
	if head==null or tail==null or head.get_length()!=REFINEMENT_HEADER_BYTES or tail.get_length()!=REFINEMENT_TAIL_BYTES:
		return ""
	var base:=_resolve_original(asset_dir)
	if base.is_empty():return ""
	var source:=FileAccess.open(base,FileAccess.READ)
	if source==null:return ""
	var temp:=target+".%d.tmp" % OS.get_process_id()
	var dest:=FileAccess.open(temp,FileAccess.WRITE)
	if dest==null:return ""
	source.seek(BASE_BIN_START)
	var ok:=_stream(head,dest,REFINEMENT_HEADER_BYTES) and _stream(source,dest,BASE_BIN_BYTES) and _stream(tail,dest,REFINEMENT_TAIL_BYTES)
	dest.close()
	if not ok or not matches_glb(temp):
		DirAccess.remove_absolute(temp)
		return ""
	if DirAccess.rename_absolute(temp,target)!=OK:
		DirAccess.remove_absolute(temp)
	return target if matches_glb(target) else ""
