extends RefCounted
## Manipulates the original skeleton using authored whole-hand keys. The blade
## is never spun independently, and the two bone lengths remain unchanged.
const Keys := preload("res://duals/dual_beat_keys.gd")
const Craft := preload("res://duals/dual_craft.gd")
# World-space animation pose accents from the reference silhouette. Values are
# shoulder-to-elbow, elbow-to-wrist directions, not independent prop rotations.
const LINE_POSES := {
	"r": [Vector3(46.0, 50.0, 55.0), Vector3(.466940,-.511449,.721379), Vector3(.605823,-.698802,.380333), Vector3(.789799,.585855,-.181635)],
	"l": [Vector3(61.0, 66.0, 71.0), Vector3(-.166324,-.552891,.816485), Vector3(-.437264,-.650832,.620660), Vector3(-.665671,.698273,.263243)],
}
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
# Kane's rigid toe cap projects beyond its anatomical ball. Measured in the
# JawPinned rest axes at ready, from the sole vertices supporting a pitched boot.
const TOE_BOX_FROM_BALL := {
	"r": Vector3(-.037669, -.025548, .094974),
	"l": Vector3(-.011535, -.024344, .118684),
}
var boot_pivots: Dictionary = {}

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
		boot_pivots[side] = rig.get_bone_global_pose(index["ball_"+side]).origin + TOE_BOX_FROM_BALL[side]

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
	var source := Craft.clock(frame)
	# Shoulder preparation leads the main accent; after it the torso settles
	# later than the hands. No sources or sockets outside this study are touched.
	var body_time := source + 1.55*Craft.bump(frame,38,45,49) - 1.45*Craft.bump(frame,50,54,60) + 1.1*Craft.bump(frame,60,64,66)
	var r := _segment(Keys.BODY,body_time)
	var bi := int(r.x)
	var ease := smoothstep(0,1,r.y)
	var shift: Vector3 = _position(Keys.BODY,1,bi,r.y)
	var yaw := lerpf(Keys.BODY[bi][2],Keys.BODY[bi+1][2],ease)
	var lean := lerpf(Keys.BODY[bi][3],Keys.BODY[bi+1][3],ease)
	var twist := lerpf(Keys.BODY[bi][4],Keys.BODY[bi+1][4],ease)
	var lift := Craft.bump(frame,38,45.6,50)
	var settle := Craft.bump(frame,48.8,54.5,60.3)
	var gather := Craft.bump(frame,55.8,61.5,67.2)
	var release := Craft.bump(frame,64.5,70.6,76)
	shift += Vector3(-.048,.055,-.015)*lift + Vector3(.031,-.061,.019)*settle + Vector3(.038,-.042,-.012)*gather + Vector3(-.040,.027,.012)*release
	lean += -7.0*lift + 9.0*settle - 3.0*release
	twist += 8.0*lift - 9.0*settle + 6.0*gather - 8.0*release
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
		# Keep one foot planted. Rotate the trailing boot around the measured
		# physical sole toe rather than translating the foot through the floor.
		var roll := (14.0*lift if side=="l" else 16.0*gather)
		if roll != 0.0:
			var pivot: Vector3 = boot_pivots[side]
			var rotate := Basis(Vector3.RIGHT,deg_to_rad(roll))
			foot.origin = pivot + rotate*(foot.origin-pivot)
			foot.basis = rotate*foot.basis
		_solve("thigh_"+side,"calf_"+side,"foot_"+side,foot,
			Vector3(.25 if side=="l" else -.25,.05,1))
	for side: String in ["r","l"]:
		var keys: Array = Keys.LEFT if side == "l" else Keys.RIGHT
		var pair := _segment(keys,source)
		var i := int(pair.x)
		var u: float = pair.y
		var palm: Vector3 = _position(keys,1,i,u)
		if frame > Keys.CROSS_PASS.x and frame < Keys.CROSS_PASS.y:
			var t := (frame - Keys.CROSS_PASS.x) / (Keys.CROSS_PASS.y - Keys.CROSS_PASS.x)
			var pass_offset: Vector3 = Keys.CROSS_PASS_L if side == "l" else Keys.CROSS_PASS_R
			palm += pass_offset * pow(sin(PI*t),2.0)
		var sword: Basis = Basis(_basis(keys[i]).get_rotation_quaternion().slerp(_basis(keys[i+1]).get_rotation_quaternion(),u))
		var mix := (Craft.blend_cards(source,38,41,55,60) if side == "r" else Craft.blend_cards(source,57,60.5,71.5,76))
		if mix > 0.0:
			var cards: Array = Craft.EMBER_ACCENT if side == "r" else Craft.RIME_ACCENT
			var read := _segment(cards,source)
			var k := int(read.x)
			var shaped := _position(cards,1,k,read.y)
			palm = palm.lerp(shaped,mix)
			var q := _basis(cards[k]).get_rotation_quaternion().slerp(_basis(cards[k+1]).get_rotation_quaternion(),read.y)
			sword = Basis(sword.get_rotation_quaternion().slerp(q,mix))
		var hand_basis: Basis = sword * (binds[side] as Basis).inverse()
		var target := Transform3D(hand_basis,palm - hand_basis * (anchors[side] as Vector3))
		_solve("upperarm_"+side,"lowerarm_"+side,"hand_"+side,target,
			Vector3(.8 if side=="l" else -.8,-.71,-.18))
		_line_pose(side, frame)
		if side == "r":
			_j3_followthrough(frame)
	rig.force_update_all_bone_transforms()

func _line_pose(side: String, frame: float) -> void:
	var card: Array = LINE_POSES[side]
	var section: Vector3 = card[0]
	var weight := Craft.bump(frame,section.x,section.y,section.z)
	if weight <= 0.0:
		return
	var top: Vector3 = rig.get_bone_global_pose(index["upperarm_"+side]).origin
	var elbow: Vector3 = rig.get_bone_global_pose(index["lowerarm_"+side]).origin
	var wrist: Transform3D = rig.get_bone_global_pose(index["hand_"+side])
	var pose_elbow := top + (card[1] as Vector3)*top.distance_to(elbow)
	var pose_wrist := pose_elbow + (card[2] as Vector3)*elbow.distance_to(wrist.origin)
	var axis: Vector3 = (card[2] as Vector3).normalized()
	# This roll is authored on the entire wrist, not on the prop. It keeps
	# the fixed grip's depth offset behind the forearm's front-view line.
	var outward := (card[3] as Vector3).slide(axis).normalized()
	var target_hand := Basis(outward,axis,outward.cross(axis)) * (binds[side] as Basis).inverse()
	var eased_basis := Basis(wrist.basis.get_rotation_quaternion().slerp(target_hand.get_rotation_quaternion(),weight))
	var target := Transform3D(eased_basis,wrist.origin.lerp(pose_wrist,weight))
	var elbow_hint := (elbow-top).lerp(pose_elbow-top,weight)
	_solve("upperarm_"+side,"lowerarm_"+side,"hand_"+side,target,elbow_hint)

# A short edge-first dress of the whole arm after the exact contact pose.
# Source has no event/timing changes; this local blend fades back to the study.
func _j3_followthrough(frame: float) -> void:
	var weight := Craft.blend_cards(frame,50.0,51.65,52.05,54.5)
	if weight <= 0.0:
		return
	var shoulder: Vector3 = rig.get_bone_global_pose(index["upperarm_r"]).origin
	var elbow: Vector3 = rig.get_bone_global_pose(index["lowerarm_r"]).origin
	var hand: Transform3D = rig.get_bone_global_pose(index["hand_r"])
	var whole := hand.basis * (binds["r"] as Basis)
	var swing := Basis(whole.y.cross(whole.x).normalized(),deg_to_rad(27.0)*weight)
	var target := Transform3D(swing*hand.basis,hand.origin+Vector3(.037,-.034,.031)*weight)
	var pole := elbow-shoulder+Vector3(.022,-.025,.005)*weight
	_solve("upperarm_r","lowerarm_r","hand_r",target,pole)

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
