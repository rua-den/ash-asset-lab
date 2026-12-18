import sys,bpy,numpy as np,json
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:];root=Path(argv[0]);label=argv[1];sys.path.insert(0,str(Path(__file__).resolve().parent));from common import *
obs=sorted((o for o in bpy.context.scene.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)),key=lambda o:o.name)
kw={}
for o in obs:
 kw[o.name]=base(o)
 for key in ['RW.Front.w','RW.Side.w','RW.Hair.F','RW.Hair.S','RW.Hair.Back','RW.Temple.Clean','RW.Ear.Exclusive','RW.Hair.SideClean','RW.GoalSilver','RW.NapeLustre']:
  att=o.data.attributes.get(key)
  if att is not None:
   a=np.empty(len(att.data),dtype='f4');att.data.foreach_get('value',a);kw[o.name+'@'+key]=a
np.savez_compressed(root/'work'/('mesh-'+label+'.npz'),**kw)
arm=bpy.data.objects['Armature']; ndi={}
for a in bpy.data.actions:
 h=hashlib.sha256()
 for layer in a.layers:
  for st in layer.strips:
   for bag in st.channelbags:
    for fc in bag.fcurves:
     h.update(fc.data_path.encode()+fc.array_index.to_bytes(2,'little'))
     for kp in fc.keyframe_points:
      for v in (kp.co,kp.handle_left,kp.handle_right):h.update(np.asarray(v,dtype='<f4').tobytes())
      h.update(kp.interpolation.encode())
 ndi[a.name]=h.hexdigest()
(root/'work'/('keys-'+label+'.json')).write_text(json.dumps(ndi,indent=2))
print('Native meshes saved',len(obs),'key channel sets',len(ndi),'tracks',[(t.name,[(s.action.name,s.frame_start,s.frame_end) for s in t.strips]) for t in arm.animation_data.nla_tracks if t.name in ['Sword_Attack','Walk_Loop','Idle_Loop','Jump_Start']])
