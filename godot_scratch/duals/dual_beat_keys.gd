extends RefCounted
## Original pose boards on model +Z forward, anatomical left +X.
## A row is [30fps frame, palm, tip direction, cutting-edge hint].
## Fingers are never rerigged. These keyframes describe the actual hilt
## path, not weapon offsets or a copy of the one-sword/punch library.
const FPS := 30.0
const END := 111
const CONTACTS := [17, 33, 50, 66, 86]
const LABELS := ["EMBER  /  Opening Diagonal", "RIME  /  Return", "EMBER  /  Downward Cut", "RIME  /  Low Sweep", "EMBER + RIME  /  Crossing Cut"]
const RIGHT := [
 [0, Vector3(-.43,1.14,.33), Vector3(-.38,.86,.32), Vector3(-1,0,.12)],
 [6, Vector3(-.48,1.20,.31), Vector3(-.36,.84,.39), Vector3(-1,0,.12)],
 [12,Vector3(-.50,1.50,.20),Vector3(-.54,.72,-.33),Vector3(.3,-.69,.7)],
 [17,Vector3(-.23,1.28,.58),Vector3(.19,-.24,.95),Vector3(.68,-.72,.06)],
 [22,Vector3(.16,1.03,.46),Vector3(.70,-.60,.39),Vector3(.60,-.73,-.3)],
 [27,Vector3(-.19,1.03,.44),Vector3(-.25,-.37,.89),Vector3(-1,-.15,.01)],
 [33,Vector3(-.43,1.10,.31),Vector3(-.68,.28,.70),Vector3(-1,0,-.5)],
 [39,Vector3(-.47,1.37,.38),Vector3(-.35,.87,.21),Vector3(-1,0,.2)],
 [45,Vector3(-.22,1.66,.22),Vector3(-.16,.77,-.62),Vector3(.29,-.45,.86)],
 [50,Vector3(-.23,1.31,.60),Vector3(.03,-.40,.92),Vector3(.18,-.77,-.23)],
 [55,Vector3(-.28,.97,.53),Vector3(.04,-.93,.37),Vector3(-.02,-.30,-1)],
 [61,Vector3(-.46,1.03,.33),Vector3(-.58,-.04,.81),Vector3(-1,.14,-.46)],
 [66,Vector3(-.50,1.17,.28),Vector3(-.46,.87,.20),Vector3(-.91,-.35,.31)],
 [74,Vector3(-.50,1.36,.26),Vector3(-.42,.85,.31),Vector3(-.87,-.33,.21)],
 [81,Vector3(-.47,1.57,.24),Vector3(-.60,.68,-.39),Vector3(.52,-.48,.71)],
 [86,Vector3(-.17,1.32,.60),Vector3(.39,-.35,.85),Vector3(.76,-.45,-.21)],
 [91,Vector3(.15,1.02,.57),Vector3(.81,-.57,.16),Vector3(.50,.79,-.22)],
 [95,Vector3(.08,1.00,.62),Vector3(.75,-.55,.35),Vector3(.52,.78,-.24)],
 [101,Vector3(-.25,1.05,.48),Vector3(.24,.18,.95),Vector3(-.81,.58,.10)],
 [107,Vector3(-.40,1.15,.36),Vector3(-.15,.83,.54),Vector3(-.97,.15,-.01)],
 [111,Vector3(-.43,1.14,.33),Vector3(-.38,.86,.32),Vector3(-1,0,.12)],
]
const LEFT := [
 [0, Vector3(.49,1.12,.35),Vector3(.54,.79,.29),Vector3(1,0,-.12)],
 [6, Vector3(.42,1.13,.39),Vector3(.40,.82,.39),Vector3(1,0,-.12)],
 [12,Vector3(.31,1.22,.49),Vector3(.38,.88,.27),Vector3(1,-.42,-.1)],
 [17,Vector3(.40,1.19,.35),Vector3(.54,.62,.56),Vector3(1,-.7,-.18)],
 [22,Vector3(.45,1.23,.29),Vector3(.51,.84,.02),Vector3(.89,-.48,.15)],
 [28,Vector3(.54,1.43,.22),Vector3(.71,.40,-.51),Vector3(-.65,.30,.70)],
 [33,Vector3(.16,1.37,.60),Vector3(-.23,.13,.96),Vector3(-.92,-.20,-.20)],
 [38,Vector3(-.17,1.25,.49),Vector3(-.88,-.02,.45),Vector3(-.42,-.18,-.90)],
 [43,Vector3(.28,1.19,.42),Vector3(.48,.70,.52),Vector3(1,0,-.65)],
 [50,Vector3(.42,1.20,.45),Vector3(.38,.83,.39),Vector3(1,-.30,-.22)],
 [55,Vector3(.46,1.14,.35),Vector3(.45,.73,.50),Vector3(.99,-.28,-.37)],
 [61,Vector3(.50,.96,.22),Vector3(.83,-.12,-.53),Vector3(-.46,.42,.76)],
 [66,Vector3(.13,1.02,.61),Vector3(-.52,.21,.83),Vector3(-.88,.16,-.32)],
 [71,Vector3(-.17,1.24,.52),Vector3(-.88,.35,.29),Vector3(-.36,-.91,-.07)],
 [76,Vector3(.30,1.13,.39),Vector3(.47,.76,.46),Vector3(.91,-.48,.1)],
 [81,Vector3(.49,1.33,.21),Vector3(.64,.48,-.60),Vector3(-.60,.32,.76)],
 [86,Vector3(.21,1.19,.47),Vector3(-.49,.16,.85),Vector3(-.82,.22,-.72)],
 [91,Vector3(-.15,1.35,.36),Vector3(-.82,.52,.25),Vector3(-.52,-.82,-.04)],
 [95,Vector3(-.05,1.41,.32),Vector3(-.74,.61,.28),Vector3(-.61,-.74,-.10)],
 [101,Vector3(.28,1.25,.44),Vector3(.36,.45,.82),Vector3(.89,-.45,-.28)],
 [107,Vector3(.46,1.12,.37),Vector3(.49,.80,.33),Vector3(.98,-.1,-.09)],
 [111,Vector3(.49,1.12,.35),Vector3(.54,.79,.29),Vector3(1,0,-.12)],
]
## Seamless 86..91 follow-through accents: run the same two wrists in
## staggered depths after the crossed contact. Each vector peaks at frame 88.5
## and fades to zero (including tangent) at the original endpoint keys.
const CROSS_PASS := Vector2(86.0, 91.0)
const CROSS_PASS_R := Vector3(0.0, -0.012, 0.045)
const CROSS_PASS_L := Vector3(0.0, 0.145, -0.080)

## [frame, small hip travel, body turn, dip, shoulder counter-twist].
const BODY := [
 [0, Vector3(0,-.04,0), -12., 4., 6.],
 [6, Vector3(.01,-.05,0), -14., 5., 6.],
 [12,Vector3(-.055,-.070,-.025), -27., -6., -9.],
 [17,Vector3(-.015,-.085,.045), 8., 12., 12.],
 [22,Vector3(.065,-.10,.06), 31., 14., 6.],
 [28,Vector3(.058,-.075,-.01), 27., -1., 8.],
 [33,Vector3(-.02,-.09,.04), -9., 8., -7.],
 [38,Vector3(-.065,-.12,.05), -29., 13., -8.],
 [45,Vector3(-.045,-.075,-.025), -16., -14., 1.],
 [50,Vector3(-.015,-.14,.07), 0., 15., 3.],
 [55,Vector3(-.027,-.17,.08), 6., 21., 4.],
 [61,Vector3(.057,-.15,-.025), 29., 7., 10.],
 [66,Vector3(.025,-.14,.06), 3., 12., 2.],
 [71,Vector3(-.055,-.13,.07), -26., 10., -13.],
 [76,Vector3(.01,-.10,.005), 5., 2., 3.],
 [81,Vector3(0,-.105,-.045), -8., -11., 2.],
 [86,Vector3(.0,-.135,.07), 5., 14., 1.],
 [91,Vector3(.0,-.16,.085), 12., 16., -2.],
 [95,Vector3(.0,-.15,.08), 11., 14., -2.],
 [101,Vector3(0,-.085,.032), -6., 6., 3.],
 [107,Vector3(0,-.048,.005), -12., 4., 6.],
 [111,Vector3(0,-.04,0), -12., 4., 6.],
]
