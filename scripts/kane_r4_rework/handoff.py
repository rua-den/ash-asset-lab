"""Add clearly-labelled NON-CANONICAL art aids and openable edit spaces; mesh/rig remain unchanged."""
import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);src=(root/'work/approved-inferred.json')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reference_lab import camname
scene=bpy.context.scene;armed=bpy.data.objects['Armature'];armed.data.pose_position='REST'
for c in scene.objects:
 if c.name.startswith('RW Goal | ') and c.type=='CAMERA': c['Source']='Owner-supplied canonical Goal / packed original'
F=root/'work'/'inferred';rep=[]
coll=bpy.data.collections.get('RW | Inferred angles (NOT OWNER GOAL)') or bpy.data.collections.new('RW | Inferred angles (NOT OWNER GOAL)');scene.collection.children.link(coll) if coll.name not in scene.collection.children else None
if src.is_file():
 for ent in json.loads(src.read_text()):
  f=F/ent['filename'];sha=hashlib.sha256(f.read_bytes()).hexdigest()
  if sha!=ent['sha256']:raise ValueError('Inferred source SHA mismatch')
  im=bpy.data.images.load(str(f));im.name='INFERRED | '+ent['title'];im.pack();im.filepath='//INFERRED/'+ent['filename'];im['Provenance']='AI inferred occluded view from known Kane art. Non-canonical. Never supersedes owner front/side or rear-body silhouette.'
  n='RW Inferred | '+ent['title'];cam=bpy.data.objects.new(n,bpy.data.cameras.new(n));coll.objects.link(cam);theta=math.radians(ent['angle'])
  # Each artistic plate is an optional local comparison, not a millimetric count. Independent canonical +90 controls nose/chin.
  target=Vector((.001,-.015,1.690 if abs(ent['angle'])==90 else 1.6984));direction=Vector((math.sin(theta),-math.cos(theta),0))
  cam.location=target+3.5*direction;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=.322
  cd=cam.data;cd.show_background_images=True;bg=cd.background_images.new();bg.image=im;bg.alpha=.28;bg.display_depth='FRONT';bg.frame_method='FIT'
  cam['Source']='INFERRED (AI). Optional only, no canonical approval.';cam['Angle']=float(ent['angle']);cam['Source SHA256']=sha
  rep.append({'camera':cam.name,'packed_image':im.name,'angle':ent['angle'],'source_sha256':sha,'opacity':.28})
# Physical Blender workspaces, front/profile camera views. The owner's canonical reference is active by default.
for w in bpy.data.workspaces:
 if w.name not in ('01 Portrait','02 Face','03 Profile','04 Compare'):continue
 for scr in w.screens:
  for ar in scr.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.use_local_camera=True;sp.camera=bpy.data.objects[camname('Face Side' if w.name=='03 Profile' else 'Face Front')]
    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=12;sp.overlay.show_overlays=True;sp.overlay.show_extras=False;sp.overlay.show_floor=False;sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False
   if ar.type=='IMAGE_EDITOR':ar.spaces.active.image=bpy.data.images['Kane-R3-Head-Front.png']
win=bpy.context.window
if win:win.workspace=bpy.data.workspaces['04 Compare']
scene.camera=bpy.data.objects[camname('Face Front')];scene.render.resolution_x=740;scene.render.resolution_y=740
scene['Rework milestone']='Final';scene['RW original artwork']='5 original registered cameras, 1 derived rear crop camera, 6 original packed drawings. Camera “RW Inferred” names are NOT owner references.'
t=bpy.data.texts.new('READ ME | Kane R4 rework');t.write("""ASH ASSET LAB: KANE / R4

Open workspace 04 Compare: original owner drawing at left or right, editable mesh in camera view with original reference at 38% opacity. 02 Face and 03 Profile have separate local cameras. To toggle reference use Camera Data > Background Images; edit mesh or enable wire overlay while comparing. The separate collection RW | Goal registration contains switchable aligned Image Empties; turn either the matching empty or the camera image on, not both. Model is saved in Rest to keep face/camera registration; set the Armature Pose Position to Pose for animation. Use the supplied separate Goal-Stance action for body orthos.
Five RW Goal cameras = owner original; Back from Body-Back = cropped detail of the owner rear drawing. RW Inferred cameras = optional AI-drawn occluded angles, never substitutes. The owner's original 3/4 illustration is packed, but not declared an exact orthographic camera. All 45 source animations remain untouched; baked display pose is separate. See Git report for triangle counts, actual engine tests and residual likeness differences.
""")
bpy.context.preferences.filepaths.save_version=0;p=root/'delivery/Kane-R4-62-Rework.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
(root/'work/final-handoff.json').write_text(json.dumps({'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'inferred':rep,'original_packed_cameras':5,'packed_images':sum(bool(im.packed_file) for im in bpy.data.images),'unpacked_external_images':[im.name for im in bpy.data.images if not im.packed_file and im.source=='FILE'],'blender':bpy.app.version_string},indent=2))
