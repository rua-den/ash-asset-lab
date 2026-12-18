import sys,json,hashlib,zipfile
from pathlib import Path
from PIL import Image
R=Path(sys.argv[1]);W=R/'work';Y=W/'side-sweep-review';D=R/'delivery';can=R/'render/SideSweepArcCanon'
sx=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
b=D/'Kane-R4-GoalSideSweepArc.blend';pack=D/'Kane-R4-SideSweepArc-F5.zip'
stage=json.loads((W/'stage-GoalSideSweepArc.json').read_text());assert stage['blend_sha256']==sx(b)
E={'verified_blend':{'file':b.name,'sha256':sx(b)},'portable_zip':{'file':pack.name,'sha256':sx(pack),'bytes':pack.stat().st_size},'native_sculpt':stage,
 'fixed_goal_measurements':{},'original_animation_contact_tests':{},'headless_native_import':{},'captures':[],
 'NOT_RUN':['native Windows exe/editor','GPU/FPS measurement','interactive Godot framebuffer','ASH REQUIEM production game merge/import'],
 'not_a_global_similarity_score':True,'previous_hair':'CrownSweep on 6180fa5e3aac8010042a70b36248034cb8d03ea1'}
meta=json.loads((W/'side-sweep-runtime-scratch/side-sweep-byte-guard.json').read_text());E['runtime_exact_bit_scope']=meta
for tag in ('CrownSweep','SideSweepArc'):
 M=json.loads((W/f'metrics-{tag}.json').read_text())
 E['fixed_goal_measurements'][tag]={k:M[k]['registered_foreground_y_below_355'] for k in ('Front','Side')}
for key,n in [('quick',9),('full',135),('dense',99)]:
 p=W/f'hair-clearance-pair-SideSweepArc-old-{key}.json';q=W/f'hair-clearance-pair-SideSweepArc-new-{key}.json'
 j0,j1=(json.loads(x.read_text()) for x in (p,q))
 old,new=j0['series'],j1['series'];assert old.keys()==new.keys() and len(old)==n
 delta=[]
 for m in new:
  for who,v in new[m].items():
   pairs=set(map(tuple,v))-set(map(tuple,old[m].get(who,[])))
   if pairs:delta.append([m,who,sorted(pairs)])
 assert not delta
 E['original_animation_contact_tests'][key]={'samples':n,'new_contact_sets':delta,'compared_scoped_existing_face_ids':True,'scope':'original and changed hair triangles relative to unchanged upper torso, shoulders, scarf and sewn outer hem',
   'old_receipt':sx(p),'new_receipt':sx(q),'max_Head_only_transform_residual_m':j1['max_head_rig_prediction_difference_m']}
E['scalp_audit']=json.loads((W/'rear-rays-SideSweepArc.json').read_text())
assert E['scalp_audit']['skin_hits']==0 and E['scalp_audit']['surface_hits']==54
for lane in ('lab','portable','pristine'):
 pp=(W/'side-sweep-new') if lane!='pristine' else (W/'side-sweep-pristine')
 pre=lane+'-' if lane!='pristine' else ''
 tests={}
 for test in ('side_sweep_probe','crown_wisp_probe','sewn_fold_godot_probe','orbit_vertex_probe','test'):
  path=pp/(pre+test+'.log'); t=path.read_text()
  receipt=next((json.loads(l) for l in t.splitlines() if l.startswith('{')),None)
  assert 'PASS' in t
  tests[test]=receipt if receipt is not None else {'terminal':'PASS','rig_motion_summary':next(l for l in t.splitlines() if l.startswith('Rig '))}
 E['headless_native_import'][lane]=tests
paths=[can/'clean/Face-Side.png',can/'clean/Face-Front.png',can/'clean/Portrait.png',can/'wire/Face-Side.png',can/'clay/Face-Side.png']
for f in paths:
 z=Image.open(f);z.verify()
 size=Image.open(f).size
 E['captures'].append({'render':'Actual Blender Cycles CPU','camera_locked':True,'name':str(f.relative_to(can)),'sha256':sx(f),'width':size[0],'height':size[1]})
(Y/'side-sweep-proof.json').write_text(json.dumps(E,indent=2,ensure_ascii=False)+'\n')
with zipfile.ZipFile(D/'Kane-R4-SideSweepArc-RAW-QA.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as f:
 for j in paths:f.write(j,'Blender/'+str(j.relative_to(can)))
 for j in [Y/'side-sweep-proof.json',Y/'side-sweep-review.md',W/'SideSweepArc-godot-tests.log',W/'SideSweepArc-pristine-test.log',W/'native-SideSweepArc-full.log', R/'studio/side_sweep_arc.py',R/'studio/runtime_side_sweep.py']:
  f.write(j,'QA/'+j.name)
with zipfile.ZipFile(D/'Kane-R4-SideSweepArc-RAW-QA.zip','r') as f:assert f.testzip() is None
print(sx(D/'Kane-R4-SideSweepArc-RAW-QA.zip'))
