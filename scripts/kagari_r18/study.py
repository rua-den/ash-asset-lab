"""Workbench diagnostics on re-imported GLBs. No data persisted to asset."""
sc.display.render_aa='FXAA'
goalpose()
for tag,angle,z,scale,x,y in [('crown',0,1.458,.524,.015,-.052),('arm',43,1.065,.424,.217,.031),('torso',-25,1.19,.442,.003,-.05)]:
    view(angle,front=z,scale=scale,y=y,x=x)
    shot(prefix+'-'+tag)
for tag,clip,frame,az in [('low','KGR_Slash_Rising_V1',23,26),('slash','KGR_Slash_Diag_RL_V1',8,-36),
                          ('fall','Jump_Land',5,-43),('sprint-hem','Sprint_Loop',16,-55),('punch','KGR_Punch_Lead_V1',6,36)]:
    strip=arm.animation_data.nla_tracks[clip].strips[0]
    assert strip.frame_start<=frame<=strip.frame_end
    pose(clip,(frame-strip.frame_start)/(strip.frame_end-strip.frame_start))
    center=arm.matrix_world@arm.pose.bones['neck_01'].head
    view(az,front=center.z+.078,scale=.45,y=center.y,x=center.x)
    print('POSE_CHECK',tag,clip,frame,az)
    shot(prefix+'-'+tag)
pose()
