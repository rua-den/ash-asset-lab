"""Work with the common Blender MCP viewport/pose helpers on a fresh exact import.
Inspect the same face/forearm angles on the affected animation samples.
"""
sc.display.render_aa='FXAA'
for action, frames in [('KGR_Slash_Rising_V1',[17,18,19,20]),('KGR_Slash_Diag_LR_V1',[8,9,10])]:
    strip=arm.animation_data.nla_tracks[action].strips[0]
    for frame in frames:
        assert strip.frame_start<=frame<=strip.frame_end
        pose(action,(frame-strip.frame_start)/(strip.frame_end-strip.frame_start))
        center=arm.matrix_world@arm.pose.bones['neck_01'].head
        for az in (-40,50):
            view(az,front=center.z+.08,scale=.55,y=center.y,x=center.x)
            print('WRAP_CHECK',action,frame,az)
            shot(prefix+'-contact-'+str(frame)+'-'+str(az))
pose()
