extends RefCounted
## Manipulates the original skeleton using authored whole-hand keys. The blade
## is never spun independently, and the two bone lengths remain unchanged.
const Keys := preload("res://duals/dual_beat_keys.gd")
# Owner-reviewed Lab static fit (JawPinned Outward V4 frame 10). V5/E
# preserves those two attachment matrices. These origins and proper bases
# were converted through the same Kane rest bones; they are not finger-root proxies.
const FIT := {
	"r": Transform3D(Basis(
		Vector3(0.92554956, 0.36027936, -0.11643366),
		Vector3(0.03362334, 0.22809171, 0.97305891),
		Vector3(0.37713004, -0.90452929, 0.19899671)),
		Vector3(-0.02971368, 0.08525001, -0.00000016)),
	"l": Transform3D(Basis(
		Vector3(-0.83634178, 0.52642902, -0.15298665),
		Vector3(-0.03038293, 0.23412752, 0.97173102),
		Vector3(0.54736588, 0.81734745, -0.17981584)),
		Vector3(0.02971393, 0.08525006, 0.00000010)),
}
var rig: Skeleton3D
var index: Dictionary = {}
var start: Array[Transform3D] = []
var anchors: Dictionary = {}
var binds: Dictionary = {}
var feet: Dictionary = {}

func setup(skel: Skeleton3D) -> void:
	rig = skel
	for i: int in rig.get_bone_count():
		index[rig.get_bone_name(i)] = i
		start.append(rig.get_bone_pose(i))
	for side: String in ["r","l"]:
		var fit: Transform3D = FIT[side]
		anchors[side] = fit.origin
		binds[side] = fit.basis.orthonormalized()
		var foot: int = index["foot_"+side]
		feet[side] = rig.get_bone_global_pose(foot)

func _segment(rows: Array, time: float) -> Vector2:
	for n: int in rows.size() - 1:
		var b: float = rows[n + 1][0]
		if time <= b:
			var a: float = rows[n][0]
			return Vector2(n, clampf((time-a)/(b-a),0.0,1.0))
	return Vector2(rows.size()-2,1)

func _position(rows: Array, col: int, i: int, u: float) -> Vector3:
	var a: Vector3 = rows[maxi(i-1,0)][col]
	var b: Vector3 = rows[i][col]
	var c: Vector3 = rows[i+1][col]
	var d: Vector3 = rows[mini(i+2,rows.size()-1)][col]
	return b.cubic_interpolate_in_time(c,a,d,u,1.0,-1.0,2.0)

func _basis(row: Array) -> Basis:
	var blade: Vector3 = (row[2] as Vector3).normalized()
	var edge: Vector3 = (row[3] as Vector3).slide(blade).normalized()
	return Basis(edge,blade,edge.cross(blade)).orthonormalized()

func pose(frame: float) -> void:
	for i: int in start.size():
		var t: Transform3D = start[i]
		rig.set_bone_pose_position(i,t.origin)
		rig.set_bone_pose_rotation(i,t.basis.get_rotation_quaternion())
		rig.set_bone_pose_scale(i,t.basis.get_scale())
	var r := _segment(Keys.BODY,frame)
	var bi := int(r.x)
	var ease := smoothstep(0,1,r.y)
	var shift: Vector3 = _position(Keys.BODY,1,bi,r.y)
	var yaw := lerpf(Keys.BODY[bi][2],Keys.BODY[bi+1][2],ease)
	var lean := lerpf(Keys.BODY[bi][3],Keys.BODY[bi+1][3],ease)
	var twist := lerpf(Keys.BODY[bi][4],Keys.BODY[bi+1][4],ease)
	var hip: int = index["pelvis"]
	var h := rig.get_bone_global_pose(hip)
	h.origin += shift
	h.basis = Basis(Vector3.UP,deg_to_rad(yaw*.38)) * h.basis
	rig.set_bone_global_pose(hip,h)
	var chest: int = index["spine_02"]
	var c: Transform3D = rig.get_bone_global_pose(chest)
	c.basis = Basis.from_euler(Vector3(deg_to_rad(lean),deg_to_rad(yaw*.62),deg_to_rad(twist*.30))) * c.basis
	rig.set_bone_global_pose(chest,c)
	for side: String in ["r","l"]:
		var foot: Transform3D = feet[side]
		_solve("thigh_"+side,"calf_"+side,"foot_"+side,foot,
			Vector3(.25 if side=="l" else -.25,.05,1))
	for side: String in ["r","l"]:
		var keys: Array = Keys.LEFT if side == "l" else Keys.RIGHT
		var pair := _segment(keys,frame)
		var i := int(pair.x)
		var u: float = pair.y
		var palm: Vector3 = _position(keys,1,i,u)
		if frame > Keys.CROSS_PASS.x and frame < Keys.CROSS_PASS.y:
			var t := (frame - Keys.CROSS_PASS.x) / (Keys.CROSS_PASS.y - Keys.CROSS_PASS.x)
			var pass_offset: Vector3 = Keys.CROSS_PASS_L if side == "l" else Keys.CROSS_PASS_R
			palm += pass_offset * pow(sin(PI*t),2.0)
		var sword: Basis = Basis(_basis(keys[i]).get_rotation_quaternion().slerp(_basis(keys[i+1]).get_rotation_quaternion(),u))
		var hand_basis: Basis = sword * (binds[side] as Basis).inverse()
		var target := Transform3D(hand_basis,palm - hand_basis * (anchors[side] as Vector3))
		_solve("upperarm_"+side,"lowerarm_"+side,"hand_"+side,target,
			Vector3(.8 if side=="l" else -.8,-.71,-.18))
	rig.force_update_all_bone_transforms()

func grip(side: String) -> Transform3D:
	var p := rig.get_bone_global_pose(index["hand_"+side])
	return Transform3D(p.basis.orthonormalized() * (binds[side] as Basis),p * (anchors[side] as Vector3))

func _solve(top_name: String, middle_name: String, end_name: String, desired: Transform3D, bend_hint: Vector3) -> void:
	var top: int = index[top_name]
	var middle: int = index[middle_name]
	var end: int = index[end_name]
	var a: Transform3D = rig.get_bone_global_pose(top)
	var b: Transform3D = rig.get_bone_global_pose(middle)
	var c: Transform3D = rig.get_bone_global_pose(end)
	var l1: float = b.origin.distance_to(a.origin)
	var l2: float = c.origin.distance_to(b.origin)
	var forward: Vector3 = (desired.origin-a.origin).normalized()
	var reach: float = clampf(desired.origin.distance_to(a.origin),absf(l1-l2)+.003,l1+l2-.008)
	var along: float = (l1*l1-l2*l2+reach*reach)/(2.0*reach)
	var up: float = sqrt(maxf(0.0000001,l1*l1-along*along))
	var pole: Vector3 = bend_hint.slide(forward).normalized()
	var elbow: Vector3 = a.origin + forward*along + pole*up
	var last: Vector3 = a.origin + forward*reach
	a.basis = Basis(Quaternion((b.origin-a.origin).normalized(),(elbow-a.origin).normalized())) * a.basis
	rig.set_bone_global_pose(top,a)
	b = rig.get_bone_global_pose(middle)
	c = rig.get_bone_global_pose(end)
	b.basis = Basis(Quaternion((c.origin-b.origin).normalized(),(last-b.origin).normalized())) * b.basis
	rig.set_bone_global_pose(middle,b)
	c = rig.get_bone_global_pose(end)
	c.basis = desired.basis
	rig.set_bone_global_pose(end,c)
