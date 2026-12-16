"""Additional AirLoad clearance floors measured in legacy poses.

Only these existing cloak channels may change; no changes to animation times
or body keyframes. Fade into/out of known overlap windows where practical.
"""
AIR_WINDOWS={
    'Fixing_Kneeling':(.62,(1,7,107,116)),
    'Hit_Chest':(.23,(-2,1,5,9)),
    'Jump_Loop':(.32,None),
    'Jump_Start':(.93,(-3,3,33,38)),
    'PickUp_Table':(1.,(2,6,11,18)),
    'Punch_Cross':(.48,None),
    'Punch_Jab':(.48,None),
    'Roll':(.23,(18,24,25,31)),
    'Roll_RM':(.23,(18,24,25,31)),
    'Sword_Idle':(.20,None),
    'Walk_Formal_Loop':(.18,None),
}

def ease(a,b,x):
    t=max(0.,min(1.,(x-a)/(b-a)))
    return t*t*(3-2*t)

def floor_at(clip,frame):
    amp,w=AIR_WINDOWS[clip]
    if not w:return amp
    a,b,c,d=w
    return amp*ease(a,b,frame)*(1-ease(c,d,frame))
