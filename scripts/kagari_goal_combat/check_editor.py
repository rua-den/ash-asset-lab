"""Evaluate new actions in Blender at video and subframe phases, not just JSON."""
import hashlib,json,math,sys
from pathlib import Path

import bpy
from mathutils import Vector as V

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
import audit as QA
import author as A
from choreography import MOVES

def run(dest):
    scene=bpy.context.scene
    arm=bpy.data.objects['Armature']
    cape=bpy.data.objects['K_Cape']
    dims=['K_Outfit','K_Boots','K_Wraps','K_Gloves','K_Pouch','K_TunicPanels','Superhero_Female']
    assert len(arm.pose.bones)==65 and len(arm.animation_data.nla_tracks)==53
    assert len(cape.data.shape_keys.animation_data.nla_tracks)==53
    expect=json.loads((dest.parent/'motion.json').read_text())['sample_data']
    models={n:bpy.data.objects[n] for n in dims}
    boots=models['K_Boots']
    candidates={s:[] for s in ('l','r')}
    for v in boots.data.vertices:
        if v.co.z>.105:continue
        s='l' if v.co.x>0 else 'r';candidates[s].append(v.index)
    report={}
    # Garment-to-central body conflicts can intentionally occur at the waist
    # seam in both old/new clips; track long Cape as the primary dynamic audit.
    dg=bpy.context.evaluated_depsgraph_get()
    for n,sp in MOVES.items():
        contacts=[];samples=[];worst={"error_m":0.,"frame":0}
        for k in range(sp['end']*2+1):
            f=k/2.
            A.stage(arm,cape,n,1+.8*f)
            c=QA.surface(cape,dg)
            body={m:QA.surface(o,dg) for m,o in models.items()}
            rec={m:len(c.tree.overlap(s.tree)) for m,s in body.items()}
            self_hits=QA.self_hits(c)
            if any(rec.values()) or self_hits:contacts.append({'f':f,'parts':{k:v for k,v in rec.items() if v},'self_pairs':self_hits})
            bs=body['K_Boots']
            bmin={s:min(bs.coords[i].z for i in ids) for s,ids in candidates.items()}
            item={'frame':f,'cape_self_pairs':self_hits,'cape_body_overlap_counts':rec,
                  'sole_z_m':bmin}
            if k%2==0:
                E=expect[n][k//2]
                hands=('l','r')
                for s in hands:
                    bn=arm.pose.bones['hand_'+s]
                    if 'hand_'+s not in E:continue
                    d=(V(A.to_godot(bn.head))-V(E['hand_'+s])).length
                    if d>worst['error_m']:worst={'error_m':d,'frame':f,'hand':s}
                for s in ('l','r'):
                    bn=arm.pose.bones['foot_'+s]
                    d=(V(A.to_godot(bn.head))-V(E['foot_'+s])).length if 'foot_'+s in E else 0.
                    if d>worst['error_m']:worst={'error_m':d,'frame':f,'foot':s}
            samples.append(item)
        report[n]={'samples':len(samples),'contacts':contacts,'poses':samples,'staging_vs_editor_pose':worst}
        print('KGR_EDITOR_MOTION',n,len(samples),len(contacts),'worst stage pose',round(worst['error_m'],5),flush=True)
    dest.write_text(json.dumps({'blender':bpy.app.version_string,'candidate_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
          'scope':'Dense half-video phases incl all requested new animations. Counts evaluated overlaps not observed pixels.',
          'result':report},indent=2)+'\n')

if __name__=='__main__':run(Path(sys.argv[sys.argv.index('--')+1]))
