extends RefCounted
## Stock KatanaRig.SPEC; no game logic.
const SPEC := {
	"mesh": "res://game/weapons/third_party/quaternius_medieval_weapons/Claymore.obj",
	# Mesh-Y of the middle of the wrapped handle (DarkBrown/Black bands span 0.26..1.44), so the palm and the
	# wrist-rotation pivot sit mid-grip instead of a hand-width toward the pommel.
	"grip_y": 0.85,
	"tip_y": 6.27,
	# grip-to-tip 0.95 m (about 1.15 m with the handle) so the blade stays in proportion with a ~1.7 m body.
	"length": 0.95,
	"roll": 90.0,
	"girth": 1.3,
	"kind_map": {"Red": &"steel", "LightRed": &"gem"},
	"gem_heat": 1.1,
	"offset": Vector3(0.08, 0.0, 0.0),
	"steel": Color(0.22, 0.24, 0.3),
	"rim": Color(1.0, 0.45, 0.12),
	"heat": Color(1.0, 0.3, 0.05),
	"heat_amount": 0.3,
	"rim_strength": 0.5,
	"accent": Color(0.34, 0.17, 0.07),
	"wood": Color(0.09, 0.05, 0.045),
}
