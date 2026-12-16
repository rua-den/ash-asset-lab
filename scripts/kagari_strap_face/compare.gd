extends SceneTree
## Optional CLI evidence runner; never the default F5 scene.
const Runtime=preload("compare_runtime.gd")
func _initialize():
	_mount.call_deferred()
func _mount():
	root.add_child(Runtime.new())
