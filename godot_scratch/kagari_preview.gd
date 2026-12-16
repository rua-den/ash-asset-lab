extends Node
## Use the same runtime as the asset-proof CLI, in the active Godot scene.
const RUNTIME_PATH := "res://../scripts/kagari_d_preview/preview_runtime.gd"

func _ready():
	var script := load(ProjectSettings.globalize_path(RUNTIME_PATH).simplify_path()) as Script
	if script == null or not script.can_instantiate():
		push_error("Kagari preview runtime missing. Open this project from the complete Asset Lab checkout.")
		get_tree().quit(1)
		return
	add_child(script.new())
