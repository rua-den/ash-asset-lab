"""Fresh-process check of the Kagari E GLB: import, count rig/clips, render face views.
blender -b --factory-startup --python-exit-code 12 -P reimport_check.py -- KAGARI_E_FACE.glb <sha256> <out_dir>
"""
import bpy, hashlib, json, math, sys
from pathlib import Path
from mathutils import Vector

glb, sha, out = sys.argv[sys.argv.index('--') + 1:]
glb, out = Path(glb).resolve(), Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
assert hashlib.sha256(glb.read_bytes()).hexdigest() == sha
bpy.ops.wm.read_factory_settings(use_empty=True)
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(glb))
sc = bpy.context.scene
arm, = [o for o in sc.objects if o.type == 'ARMATURE']
tracks = [t.name for t in arm.animation_data.nla_tracks] if arm.animation_data else []
assert len(arm.data.bones) == 65 and len(tracks) == 53, (len(arm.data.bones), len(tracks))
for t in arm.animation_data.nla_tracks: t.mute = True
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
hair = bpy.data.objects['K_Hair']
receipt = {'sha256': sha, 'blender': bpy.app.version_string, 'bones': len(arm.data.bones), 'clips': len(tracks),
           'k_hair_vertices': len(hair.data.vertices),
           'embedded_images': sum(bool(i.packed_file) for i in bpy.data.images)}

sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x = sc.render.resolution_y = 768
w = bpy.data.worlds.new('W'); sc.world = w; w.color = (0.03, 0.025, 0.025)
tgt = Vector((0, -0.06, 1.635))
for name, loc, e, col in (('Key', (-0.6, -1.2, 2.0), 16, (1, .86, .72)), ('Fill', (0.9, -1.0, 1.6), 4, (.8, .85, 1)),
                          ('Rim', (0.3, 0.9, 2.0), 10, (1, .8, .7))):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); sc.collection.objects.link(l)
    l.data.energy, l.data.size, l.data.color, l.location = e, 1.0, col, loc
    l.rotation_euler = (tgt - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam)
cam.data.lens = 85; sc.camera = cam
for view, ang in (('front', 0), ('tq', 35)):
    a = math.radians(ang)
    cam.location = tgt + Vector((-math.sin(a) * .62, -math.cos(a) * .62, .01))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = str(out / f'reimport_{view}.png')
    bpy.ops.render.render(write_still=True)
    assert (out / f'reimport_{view}.png').exists()
(out / 'reimport.json').write_text(json.dumps(receipt, indent=2) + '\n')
print('KAGARI_E_REIMPORT_OK', json.dumps(receipt))
