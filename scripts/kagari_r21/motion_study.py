"""Take matched viewport witness frames; no model or clip changes."""
import math
from mathutils import Euler, Vector
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background
sc.display.render_aa='FXAA'
for action, rows, angles in [('KGR_Slash_Rising_V1',(16,17,18),(-40,50)),('Roll',(12,13,14),(-39,0))]:
    clip=arm.animation_data.nla_tracks[action].strips[0]
    for f in rows:
        assert clip.frame_start<=f<=clip.frame_end
        pose(action,(f-clip.frame_start)/(clip.frame_end-clip.frame_start))
        b=arm.pose.bones['Head']
        actual=arm.matrix_world@b.matrix
        rest=arm.matrix_world@b.bone.matrix_local
        d=actual.to_quaternion()@rest.to_quaternion().inverted()
        c=actual.translation+d@Vector((0.,-.035,.050))
        for az in angles:
            view(az,front=c.z,scale=.61,y=c.y,x=c.x)
            q=Euler((math.radians(90),0,math.radians(az)),'XYZ').to_quaternion()
            sp.region_3d.view_rotation=d@q
            area.tag_redraw()
            name=f'{prefix}-{action}-{f}-{az}'
            shot(name)
            print('R21_MOTION_STUDY',prefix,action,f,az)
pose()
