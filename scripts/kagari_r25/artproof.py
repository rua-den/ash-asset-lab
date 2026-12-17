"""Match appearance under two lighting directions, never edit the model."""
import bpy
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
assert 'variant' in globals()
def reverse_studio():
    # Reuse the identical camera, scene and material; mirror the softbox
    # arrangement only. There's no cast illumination written into an asset.
    from mathutils import Vector
    for o in bpy.context.scene.objects:
        if o.type=='LIGHT' and o.name.startswith('Proof_'):
            o.location.x=-o.location.x
            o.rotation_euler=(Vector((0.,-.03,1.618))-o.location).to_track_quat('-Z','Y').to_euler()
    s=bpy.context.scene
    s.render.filepath=str(Path.cwd()/'shots'/(variant+'-front-reversed.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('R25_REVERSE_FRONT',variant)
studio(variant+'-front',0,W=432,H=576,samples=65)
reverse_studio()
studio(variant+'-threeq',-39,W=432,H=576,samples=65)
