"""Finish a packed Blender studio file, retaining all original NLA actions."""
import sys,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari'),str(HERE.parent)]
import bpy
import kg_anim as A
from studio import studio,aim
from mathutils import Vector
p=argparse.ArgumentParser()
p.add_argument('--input',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert opt.input.resolve()!=opt.out.resolve()
bpy.ops.wm.open_mainfile(filepath=str(opt.input.resolve()))
bpy.context.preferences.filepaths.save_version=0
sc,arm,cam=studio(56)
start,end=A.clip_range(arm,'Idle_Loop')
A.pose(arm,'Idle_Loop',start)
sc.frame_start=start;sc.frame_end=end
aim(sc,cam,'hero',1440)
sc.name='Kagari • R1'
sc.render.filepath='//Kagari_R1_'
for o in bpy.context.scene.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active=bpy.data.objects['K_Hood']
for area in bpy.context.screen.areas:
    if area.type!='VIEW_3D':continue
    view=area.spaces.active
    view.overlay.show_overlays=False
    view.shading.type='MATERIAL'
    view.shading.use_scene_world=False
    view.shading.use_scene_lights=False
    view.shading.studiolight_background_alpha=0.0
    view.shading.studiolight_rotate_z=.45
    view.shading.studiolight_intensity=.88
    region=view.region_3d
    region.view_perspective='ORTHO'
    region.view_location=Vector((0,.018,.920))
    region.view_distance=2.03
    region.view_rotation=cam.rotation_euler.to_quaternion()
for image in list(bpy.data.images):
    if image.type!='IMAGE': continue
    if image.users==0:
        bpy.data.images.remove(image);continue
    if not image.packed_file or not all(image.size):
        raise RuntimeError('unpacked or missing: '+image.name)
    image.filepath_raw='//textures/'+bpy.path.clean_name(image.name)+'.png'
notes=bpy.data.texts.new('START HERE • KAGARI R1')
notes.write("""KAGARI / R1     —     exploratory art variant, not a replacement for the approved V2.
Open the Layout workspace. The studio camera is ready for F12; Space plays Idle_Loop.
Numpad 0 toggles the camera. Use the Overlays control to see the rig.
Use the NLA editor to mute Idle_Loop, unmute one desired track at a time, then
adjust the timeline to the active strip. The rig and all 45 actions are retained.
The separate GLB was exported with all tracks unmuted and the studio excluded.
Body and motions: Quaternius CC0; scan derivatives: ambientCG and Poly Haven CC0.
See the accompanying project notes, licenses, motion comparison and audit for limits.
""")
bpy.ops.file.pack_all()
opt.out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(opt.out.resolve()),compress=True)
print('STUDIO_READY',len(arm.data.bones),len(arm.animation_data.nla_tracks),opt.out.stat().st_size)
