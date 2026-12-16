extends SceneTree
## Command-line compatibility entry point; the same runtime runs inside the editor project.
const Runtime = preload("motion_compare_runtime.gd")

func _initialize():
	_mount.call_deferred()

func _mount():
	root.add_child(Runtime.new())
