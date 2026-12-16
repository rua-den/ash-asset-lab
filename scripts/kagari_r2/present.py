"""Make a self-contained R2 studio file without changing its model or keys."""
import sys
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_r1'),str(HERE.parent/'kagari'),str(HERE.parent)]
from studio import studio,aim
import kg_anim as A

def main():
    original,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    assert original.resolve()!=out.resolve() and not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(original.resolve()))
    bpy.context.preferences.filepaths.save_version=0
    sc,arm,cam=studio(48)
    sc.name='Kagari • R2'
    sc.render.filepath='//Kagari_R2_'
    cape=bpy.data.objects['K_Cape']
    tracks=cape.data.shape_keys.animation_data.nla_tracks
    assert len(tracks)==len(arm.animation_data.nla_tracks)==45
    start,end=A.clip_range(arm,'Idle_Loop')
    A.pose(arm,'Idle_Loop',start)
    for track in tracks:track.mute=track.name!='Idle_Loop'
    sc.frame_start=start;sc.frame_end=end
    sc.frame_set(start)
    aim(sc,cam,'rear3',1380)
    # Remove inherited R1 portrait notes. All material maps must be packed.
    for txt in list(bpy.data.texts):
        if 'KAGARI R1' in txt.name:bpy.data.texts.remove(txt)
    txt=bpy.data.texts.new('START HERE • KAGARI R2')
    txt.write("""KAGARI R2 — Lab outfit, not a production replacement.
F12 renders; Space previews Idle_Loop. Other clip: mute Idle_Loop and unmute
the same named strip on BOTH the Armature and K_Cape Shape Keys in the NLA.
All 65 original bones and 45 clips retained. Only cloth weights are new.
Use the separate GLB for actual Godot review. Do not load R2 in Open V2.
See the repo's scripts/kagari_r2/README.md for validation and provenance.
""")
    for area in bpy.context.screen.areas:
        if area.type!='VIEW_3D':continue
        area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        area.spaces.active.region_3d.view_distance=2.04
        area.spaces.active.overlay.show_overlays=False
    assert all(i.packed_file and all(i.size) for i in bpy.data.images if i.type=='IMAGE')
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    print('R2_STUDIO_OK',out.stat().st_size)
if __name__=='__main__':
    main()
