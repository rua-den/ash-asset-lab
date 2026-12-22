extends RefCounted
## Lab animation direction: a two-beat acting study, not simulation or hit-stop.
## The first two light moves and the crossing finish remain the published pilot.
## Playback frame, source pose frame, local slope. Fritsch-type monotone Hermite
## handles are explicit so contact marks 50 and 66 never move on the timeline.
const CLOCK := [
	Vector3(38,38,1), Vector3(42,42.8,.92), Vector3(46,45.1,.40),
	Vector3(47.8,46.4,1.08), Vector3(50,50,1.77),
	Vector3(52.4,53.2,.63), Vector3(56,55.5,.85), Vector3(60,60,1),
	Vector3(62,61.55,.68), Vector3(64.1,63.3,1.02), Vector3(66,66,1.50),
	Vector3(69.3,70.15,.80), Vector3(73,73.25,.85), Vector3(76,76,1),
]
## Art-directed screen shapes. Values are original Ash-space control poses;
## the render uses the baseline's measured, separately calibrated hand mounts.
const EMBER_ACCENT := [
	[38, Vector3(-.45,1.36,.38), Vector3(-.34,.84,.22), Vector3(-1,0,.2)],
	[42, Vector3(-.43,1.54,.23), Vector3(-.33,.92,-.13), Vector3(-.04,.2,.97)],
	[45, Vector3(-.40,1.65,.19), Vector3(-.40,.88,-.29), Vector3(.12,.35,.92)],
	[47, Vector3(-.35,1.58,.39), Vector3(-.28,.60,.75), Vector3(.18,-.74,.64)],
	[50, Vector3(-.28,1.29,.58), Vector3(-.12,-.79,.59), Vector3(.16,-.61,-.78)],
	[54, Vector3(-.32,.91,.51), Vector3(-.05,-.98,.15), Vector3(-.06,-.15,-.98)],
	[57, Vector3(-.36,1.00,.43), Vector3(-.28,-.53,.76), Vector3(-.87,-.36,-.36)],
	[60, Vector3(-.45,1.04,.34), Vector3(-.55,-.03,.78), Vector3(-1,.14,-.46)],
]
const RIME_ACCENT := [
	[57, Vector3(.47,1.08,.34), Vector3(.60,.55,.54), Vector3(.86,-.41,-.21)],
	[61, Vector3(.55,.92,.24), Vector3(.85,-.33,.41), Vector3(-.44,.20,.87)],
	[63, Vector3(.48,.93,.41), Vector3(.50,-.19,.85), Vector3(-.78,.37,.54)],
	[66, Vector3(.12,1.01,.60), Vector3(-.88,.23,.42), Vector3(-.45,.31,-.84)],
	[71, Vector3(-.17,1.25,.53), Vector3(-.86,.45,.24), Vector3(-.47,-.72,-.52)],
	[76, Vector3(.30,1.13,.39), Vector3(.47,.76,.46), Vector3(.91,-.48,.1)],
]
static func clock(t: float) -> float:
	if t <= 38.0 or t >= 76.0:
		return t
	for i in CLOCK.size()-1:
		var a: Vector3 = CLOCK[i]
		var b: Vector3 = CLOCK[i+1]
		if t <= b.x:
			var dt := b.x-a.x
			var u := (t-a.x)/dt
			var v := 1.0-u
			return (1+2*u)*v*v*a.y + u*v*v*dt*a.z + u*u*(3-2*u)*b.y - u*u*v*dt*b.z
	return t

static func bump(t: float, a: float, peak: float, b: float) -> float:
	if t <= a or t >= b: return 0.0
	if t <= peak: return smoothstep(a,peak,t)
	return 1.0-smoothstep(peak,b,t)

static func blend_cards(t: float, start: float, a: float, b: float, end: float) -> float:
	return smoothstep(start,a,t) * (1.0-smoothstep(b,end,t))
