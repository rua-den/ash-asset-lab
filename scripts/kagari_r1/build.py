"""Build an isolated variant from the locally reconstructed frozen V2 .blend."""
from pathlib import Path
import argparse,sys,json,hashlib
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari'),str(HERE.parent)]
import bpy
import kg_anim as A
import kg_common as C
import labcommon as L
import cloth

p=argparse.ArgumentParser()
p.add_argument('--v2',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--preview',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
out=args.out.resolve()
out.mkdir(exist_ok=True,parents=True)
path=out/'Kagari_R1'
assert not path.with_suffix('.blend')==args.v2.resolve()
bpy.ops.wm.open_mainfile(filepath=str(args.v2.resolve()))
import sculpt
bpy.context.preferences.filepaths.save_version=0
arm=bpy.data.objects['K_Hood'].parent
before=L.skeleton_fingerprint(arm)
A.pose(arm,None,1)
clips=[A.clip_name(t.name) for t in arm.animation_data.nla_tracks]
assert len(clips)==45 and len(arm.data.bones)==65
sculpt.model(arm)
counts={o.name:C.tri_count(o) for o in bpy.context.scene.objects if o.type=='MESH' and o.name not in ['_ProxyBody','Icosphere']}
print('TRIS',sum(counts.values()),counts,flush=True)
cloth.fabric(out/'textures')
metrics={"blender":bpy.app.version_string,"errors":[],"clips":clips,"triangles_costume":sum(n for k,n in counts.items() if k.startswith("K_")),
    "triangles_body_remaining":counts["Superhero_Female"],"triangles_eyes_brows":counts["Eyes"]+counts["Eyebrows"],
    "pieces":counts,"skeleton_unchanged_in_blender": L.skeleton_fingerprint(arm)==before,
    "source":"rua-den/ash-asset-lab@4351b13413cf8f832516e82579559c587f6430b8",
    "input_blend_sha256":hashlib.sha256(args.v2.read_bytes()).hexdigest()}
assert metrics["skeleton_unchanged_in_blender"]
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(path.with_suffix('.blend')),compress=not args.preview)
if not args.preview:
    A.unmute_all(arm)
    bpy.ops.export_scene.gltf(filepath=str(path.with_suffix('.glb')),export_format='GLB',
              export_apply=False,export_skins=True,export_animations=True,
              export_animation_mode='NLA_TRACKS',export_image_format='AUTO',
              use_visible=True,use_selection=False)
    metrics["glb_sha256"]=hashlib.sha256(path.with_suffix('.glb').read_bytes()).hexdigest()
(out/'Kagari_R1_build_metrics.json').write_text(json.dumps(metrics,indent=2))
print('SAVED',path)
