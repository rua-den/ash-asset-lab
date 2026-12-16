"""Fail closed if exported skeleton, motion, or studio re-export changed."""
from pathlib import Path
import json,sys,hashlib,struct
p=Path(sys.argv[1])
def read(name):return json.loads((p/name).read_text())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def glb(path):
    raw=path.read_bytes()
    assert raw[:4]==b'glTF'
    n=struct.unpack_from('<I',raw,12)[0]
    data=json.loads(raw[20:20+n])
    for scene in data['scenes']:scene.pop('name',None)
    return data,raw[28+n:]
model=p/'Kagari_R1.glb'
roundtrip=p/'roundtrip.glb'
gd=read('godot.json');control=read('godot_v2.json')
assert gd['glb_sha256']==digest(model) and gd['clips']==control['clips']
assert len(gd['clips'])==45 and gd['triangles']==39053 and len(gd['materials'])==18
static=sorted(k for k,v in gd['clips'].items() if v['motion_samples']==0)
assert static==['A_TPose','Pistol_Aim_Down','Pistol_Aim_Neutral','Pistol_Aim_Up']
motion=read('motion.json')
assert motion['added_channels']==motion['missing_channels']==motion['changed_channels']==0
assert motion['baseline_channels']==motion['v2_channels']==8775
assert read('quality.json')['technical_candidate_pass']
assert read('validate_glb.json')['valid'] and read('rig.json')['valid']
a=read('kagari_goal_v1_audit.json')
dense=a['dense_tunic_clipping_pct_by_frame']
assert len(dense)==11 and max(max(k.values()) for k in dense.values())<=5
x,y=glb(model),glb(roundtrip)
assert x==y, 'Roundtrip changed more than the presentation scene name'
report={'glb_sha256':digest(model),'studio_roundtrip_sha256':digest(roundtrip),
    'studio_scene_name_only_change':True,'identical_binary_chunk':True,
    'binary_chunk_sha256':hashlib.sha256(x[1]).hexdigest(),
    'headless_godot_motion_counts_equal_to_frozen_V2':True,
    'intentional_static_poses':static,'full_clip_samples':sum(a['clipping_sample_counts'].values()),
    'dense_tunic_samples':sum(len(k) for k in dense.values()),
    'dense_tunic_worst_pct':max(max(k.values()) for k in dense.values())}
(p/'checked_pair.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
