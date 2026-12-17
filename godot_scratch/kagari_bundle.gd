extends RefCounted
## The sandbox and Motion Studio share one checksum-pinned R31 review GLB.
const GLB_HASH:="8a33c8813ef0c7184da5f61983da4141376d7bcb67ddd04fc59f04e7c89eb0d4"
const MAP_HASH:="55468edfa127462ad5aa93ca085d607438e50032957221a1bc375e72b5fe9ab0"
const REFINEMENT_NAME:="KAGARI_VIEWPORT_FACE.glb"
const MOTION_CRLF_HASH:="6093598c87bbd0e9aa43f05b6eafbce74c3db369a24aa80818766010402b52bb"
const MOTION_HASH:="70e4527568ad01ec83bc32de65899f928bc7a88dac89e738a9d34fa7414d165b"
const BUNDLED_PATH:="input/kagari_d_preview"
const CACHE_PATH:="output/kagari_d_preview"

static func bundled_dir()->String:
	return ProjectSettings.globalize_path("res://../"+BUNDLED_PATH).simplify_path()

static func matches_manifest(path:String)->bool:
	var hash:=FileAccess.get_sha256(path)
	# A pre-fix Windows checkout may still have Git's exact CRLF conversion.
	return hash==MOTION_HASH or hash==MOTION_CRLF_HASH

static func matches_glb(path:String)->bool:
	return FileAccess.file_exists(path) and FileAccess.get_sha256(path)==GLB_HASH

static func _stream(src:FileAccess, dest:FileAccess, length:int)->bool:
	while length>0:
		var count:=mini(length,1048576)
		var data:=src.get_buffer(count)
		if data.size()!=count or not dest.store_buffer(data):return false
		length-=count
	return true

# Ordered ranges reuse the original input bytes after the R31 buffer compaction.
static func _assemble(asset_dir:String, dest:FileAccess)->bool:
	var recipe:=asset_dir.path_join("kagari_r31.map")
	if not FileAccess.file_exists(recipe) or FileAccess.get_sha256(recipe)!=MAP_HASH:
		return false
	var sources:Dictionary={}
	for row in FileAccess.get_file_as_string(recipe).split("\n",false):
		var fields:=row.split("\t")
		if fields.size()!=3 or fields[0]!=fields[0].get_file():
			return false
		var name:=fields[0]
		if not sources.has(name):
			sources[name]=FileAccess.open(asset_dir.path_join(name),FileAccess.READ)
		var src:FileAccess=sources[name]
		var offset:=fields[1].to_int()
		var length:=fields[2].to_int()
		if src==null or offset<0 or length<=0 or offset+length>src.get_length():
			return false
		src.seek(offset)
		if not _stream(src,dest,length):
			return false
	return true

static func resolve_bundled_glb(asset_dir:String)->String:
	var folder:=ProjectSettings.globalize_path("res://../"+CACHE_PATH).simplify_path()
	var target:=folder.path_join(REFINEMENT_NAME)
	if matches_glb(target):return target
	if DirAccess.make_dir_recursive_absolute(folder)!=OK:return ""
	var temp:=target+".%d.tmp" % OS.get_process_id()
	var dest:=FileAccess.open(temp,FileAccess.WRITE)
	if dest==null:return ""
	var ok:=_assemble(asset_dir,dest)
	dest.close()
	if not ok or not matches_glb(temp):
		DirAccess.remove_absolute(temp)
		return ""
	if DirAccess.rename_absolute(temp,target)!=OK:
		DirAccess.remove_absolute(temp)
	return target if matches_glb(target) else ""
