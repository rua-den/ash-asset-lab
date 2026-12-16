"""Import exact candidate into Blender 5 factory state independently of source."""
import argparse
import bpy
import hashlib
import json
from pathlib import Path
import sys

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("glb",type=Path)
    ap.add_argument("sha256")
    ap.add_argument("report",type=Path)
    args=ap.parse_args(sys.argv[sys.argv.index("--")+1:])
    sha=hashlib.sha256(args.glb.read_bytes()).hexdigest()
    assert sha==args.sha256 and bpy.app.version[0]==5
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(args.glb.resolve()))=={"FINISHED"}
    arms=[ob for ob in bpy.context.scene.objects if ob.type=="ARMATURE"]
    assert len(arms)==1
    arm=arms[0]
    cape,=[ob for ob in bpy.context.scene.objects if ob.type=="MESH"
           and ob.data.shape_keys and 'AirLoad' in ob.data.shape_keys.key_blocks
           and 'BrakeLift' in ob.data.shape_keys.key_blocks]
    key_names=[x.name for x in cape.data.shape_keys.key_blocks]
    arm_track_names=[t.name for t in arm.animation_data.nla_tracks]
    cloak_track_names=[t.name for t in cape.data.shape_keys.animation_data.nla_tracks]
    packed=sorted(im.name for im in bpy.data.images if im.packed_file)
    expected={'Jog_Fwd_Loop','Sprint_Loop','Sword_Attack','Sword_Attack_RM'}
    print('CLEAN_IMPORT_COUNTS',len(arm.data.bones),key_names,len(arm_track_names),
          len(cloak_track_names),len(packed),flush=True)
    assert len(arm.data.bones)==65 and len(key_names)==7 and key_names[0]=='Basis'
    assert len(arm_track_names)==45 and len(cloak_track_names)==45
    assert expected.issubset(arm_track_names) and expected.issubset(cloak_track_names)
    assert len(packed)>=4
    assert any(m.type=='ARMATURE' and m.object==arm for m in cape.modifiers)
    args.report.write_text(json.dumps({"sha256":sha,"blender":bpy.app.version_string,
        "bones":len(arm.data.bones),"body_tracks":arm_track_names,"cape_tracks":cloak_track_names,
        "cape_shapes":key_names,"embedded_textures":packed,"cape_skin_armature_link":True},indent=2)+'\n')
    print('CLEAN_GLTF_IMPORT_OK',sha,flush=True)

if __name__=="__main__":
    main()
