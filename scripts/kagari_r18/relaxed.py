"""Supplementary reference stance with relaxed hands in visible Blender MCP.
This is a rig readout for proportion comparison, not a replacement idle.
Only rotate existing bones on fresh imported copies; no animation export.
"""
from math import radians
from mathutils import Matrix, Vector
import bpy
assert bpy.context.screen and not bpy.app.background and bpy.types.blendermcp_server.running


def relaxed():
    arm=bpy.data.objects['Armature']
    assert len(arm.data.bones)==65
    assert not arm.animation_data.action and all(t.mute for t in arm.animation_data.nla_tracks)
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    bpy.context.view_layer.update()
    for side,sign in (('l',1.),('r',-1.)):
        def turn(name,axis,angle):
            b=arm.pose.bones[name+'_'+side]
            q=Matrix.Translation(b.matrix.translation)
            b.matrix=q @ Matrix.Rotation(radians(angle),4,axis) @ q.inverted() @ b.matrix
            bpy.context.view_layer.update()
        turn('clavicle','Y',sign*6.)
        turn('upperarm','Y',sign*71.8)
        turn('lowerarm','Y',sign*-3.5)
        turn('lowerarm','X',-10.)
        turn('lowerarm','Z',sign*-7.)
        turn('hand','Z',sign*-44.)
        turn('hand','Y',sign*7.)
        turn('hand','X',6.)
        turn('thumb_01','Y',sign*-9.)
        turn('thumb_02','Y',sign*-7.5)
        turn('thumb_03','Y',sign*1.)
        # Flex toward the palm, not toward the camera.
        for i,finger in enumerate(('index','middle','ring','pinky')):
            axis=Vector((.577,sign*.817,0.)).normalized()
            for k,theta in enumerate((7.+i,16.+i*2.,6.+i),1):
                turn(finger+'_0'+str(k),axis,theta)
        turn('thigh','Y',sign*.72)
        turn('foot','Z',sign*7.)
    bpy.context.view_layer.update()
