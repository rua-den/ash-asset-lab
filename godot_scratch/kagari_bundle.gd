extends RefCounted
## Verified Kagari D release bytes, shared by the sandbox and motion studio.
const GLB_HASH:="adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d"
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

static func resolve_bundled_glb(asset_dir:String)->String:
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
