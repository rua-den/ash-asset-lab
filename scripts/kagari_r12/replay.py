"""A replay function for a clean, visible Blender 4.3.2 MCP work session.

This is authoring support, not a prerequisite for Godot F5. Use an empty
scene in a fresh process; never discard an artist's loaded file.
"""
from hashlib import sha256
from pathlib import Path
import bpy


def replay(source, folder, native):
    if not __debug__ or bpy.app.background or not bpy.context.screen:
        raise RuntimeError('Use an interactive Blender MCP GUI session')
    assert bpy.types.blendermcp_server.running
    assert not bpy.data.filepath and not bpy.context.scene.objects, 'Use a fresh, empty session'
    assert bpy.app.version[:3] == (4, 3, 2)
    source, folder, native = (Path(p).resolve() for p in (source, folder, native))
    assert not native.exists() and native.parent.is_dir() and native.suffix == '.glb'
    assert sha256(source.read_bytes()).hexdigest() == '5750b411f96544867e67dd8160956877ec57727d15d8491ee0237bcd9b071577'
    bpy.data.orphans_purge(do_recursive=True)
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    arm, = [o for o in scene.objects if o.type == 'ARMATURE']
    assert len(arm.data.bones) == 65 and len(arm.animation_data.nla_tracks) == 53
    for block in [arm] + [o.data.shape_keys for o in scene.objects if o.type == 'MESH' and o.data.shape_keys]:
        if block.animation_data:
            block.animation_data.action = None
            for tr in block.animation_data.nla_tracks:
                tr.mute = True
    bpy.ops.object.select_all(action='DESELECT')
    scene.frame_set(1)
    bpy.context.view_layer.update()
    for step in ('portrait.py', 'gaze.py', 'bridge.py', 'finish_skin.py', 'cordovan.py', 'finishing.py'):
        payload = (folder / step).read_text(encoding='utf-8')
        exec(compile(payload, step, 'exec'), {'__name__': 'kagari_revision'})
    for bone in arm.pose.bones:
        bone.matrix_basis.identity()
    for obj in scene.objects:
        if obj.type == 'MESH' and obj.data.shape_keys:
            for key in obj.data.shape_keys.key_blocks[1:]:
                key.value = 0
        obj.select_set(obj.type in ('ARMATURE', 'MESH') and obj.name != 'Icosphere')
    bpy.context.view_layer.objects.active = arm
    scene.frame_set(1)
    bpy.context.view_layer.update()
    result = bpy.ops.export_scene.gltf(filepath=str(native), export_format='GLB',
        export_skins=True, export_morph=True, export_animations=False,
        export_morph_normal=True, export_apply=False, use_selection=True)
    assert 'FINISHED' in result and native.is_file()
    bpy.ops.object.select_all(action='DESELECT')
    print('R12_NATIVE', sha256(native.read_bytes()).hexdigest())
