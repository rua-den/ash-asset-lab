"""Prove the R2 GLB preserves the canonical skeleton + all 8775 joint streams.
The original joint-only validator doesn't recognize morph channels. After
checking the new targets, write a temporary view stripped of ONLY those 11
channels for that validator (no mesh, joint, or sample-data modification).
"""
import hashlib
import json
from pathlib import Path
import struct
import sys

LOOPS={"Idle_Loop","Walk_Loop","Walk_Formal_Loop","Jog_Fwd_Loop","Sprint_Loop","Crouch_Idle_Loop","Crouch_Fwd_Loop"}
ONES={"Sword_Attack","Sword_Attack_RM","Jump_Start","Jump_Land"}
KEYS=["AirLoad","LongLagPos","LongLagNeg","CurlPos","CurlNeg","BrakeLift"]
R1_SHA="13da4c7b1bc19dd43f7951839823542c0da5591e367c05c3ab1971dd7eb52c45"

def load(path):
    raw=path.read_bytes()
    magic,version,size=struct.unpack_from('<4sII',raw,0)
    n,typ=struct.unpack_from('<II',raw,12)
    assert magic==b'glTF' and version==2 and size==len(raw) and typ==0x4e4f534a
    bn,bt=struct.unpack_from('<II',raw,20+n)
    assert bt==0x004e4942 and bn+n+28==len(raw)
    return json.loads(raw[20:20+n]),raw[28+n:],hashlib.sha256(raw).hexdigest()

def accessor(d,b,i):
    acc=d['accessors'][i]; view=d['bufferViews'][acc['bufferView']]
    assert acc['componentType']==5126 and 'sparse' not in acc
    row=4*{'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[acc['type']]
    stride=view.get('byteStride',row);offset=view.get('byteOffset',0)+acc.get('byteOffset',0)
    assert stride>=row
    values=b''.join(b[offset+j*stride:offset+j*stride+row] for j in range(acc['count']))
    assert len(values)==row*acc['count']
    return acc['type'],acc['count'],values

def values(d,b,i,width):
    code,n,raw=accessor(d,b,i)
    assert code=='SCALAR' and n%width==0
    return list(struct.iter_unpack('<'+'f'*width,raw))

def joints(d,buffer):
    s,=d['skins']; by_index={i:d['nodes'][i]['name'] for i in s['joints']}
    assert len(by_index)==len(set(by_index.values()))==65
    layout={}
    for index,name in by_index.items():
        desc=d['nodes'][index]
        layout[name]=(desc.get('translation'),desc.get('rotation'),desc.get('scale'),desc.get('matrix'),
            [by_index.get(child) for child in desc.get('children',[])])
    inv=accessor(d,buffer,s['inverseBindMatrices'])
    return layout,inv

def clips(d,b,changed):
    streams={}; morph={}; names=set()
    scene_cape=[node for node in d['nodes'] if node['name']=='K_Cape']
    cape,=scene_cape
    mesh=d['meshes'][cape['mesh']]
    if changed:
        assert mesh['extras']['targetNames']==KEYS
        assert mesh['weights']==[0]*6
        assert all(len(p['targets'])==6 for p in mesh['primitives'])
    for a in d['animations']:
        name=a['name'].split('_Armature')[0]
        assert name not in names
        names.add(name)
        joint_times=[]
        pending=[]
        for target in a['channels']:
            t=target['target']; node=d['nodes'][t['node']]['name']; path=t['path']
            s=a['samplers'][target['sampler']]
            k=name,node,path
            assert k not in streams
            interp=s.get('interpolation','LINEAR')
            if path=='weights':
                assert changed and node==cape['name'] and name not in morph and interp=='LINEAR'
                times=[t[0] for t in values(d,b,s['input'],1)]
                w=values(d,b,s['output'],6)
                assert len(times)==len(w)>=2
                assert all(a<b for a,b in zip(times,times[1:]))
                assert all(0.0<=x<=1.000001 for a in w for x in a)
                peak=max(max(x) for x in w)
                assert peak>0.02 if name in (LOOPS|ONES) else peak==0
                err=max(abs(a-b) for a,b in zip(w[0],w[-1]))
                if name in LOOPS:assert err<=1e-6, (name,err)
                derivative=max(abs((q-a)/(times[1]-times[0])-(b-r)/(times[-1]-times[-2]))
                               for a,q,r,b in zip(w[0],w[1],w[-2],w[-1]))
                pending.append((name,times,w,err,derivative,peak))
            else:
                assert path in ('rotation','translation','scale')
                streams[k]=(interp,accessor(d,b,s['input']),accessor(d,b,s['output']))
                ts=values(d,b,s['input'],1)
                joint_times.extend((ts[0][0],ts[-1][0]))
        for name,times,w,err,derivative,peak in pending:
            assert times[0]>=min(joint_times)-1e-6 and times[-1]<=max(joint_times)+1e-6
            morph[name]={'active': peak>0., 'first_s':times[0],'last_s':times[-1],'samples':len(times),
                'loop_weight_delta':err if name in LOOPS else None,'slope_delta_per_s':derivative if name in LOOPS else None}
    assert len(names)==45 and len(streams)==8775
    assert set(morph)==(names if changed else set()), set(names)-set(morph)
    return streams,morph

def main():
    p,q,out=map(Path,sys.argv[1:])
    d,buf,old=load(p);assert old==R1_SHA
    v,b,new=load(q)
    assert joints(d,buf)==joints(v,b),'hierarchy/rest transform/inverse bind drift'
    ref,_=clips(d,buf,False)
    candidate,morph=clips(v,b,True)
    assert candidate==ref,'one or more canonical samples changed'
    receipt={'r1_glb_sha256':old,'r2_glb_sha256':new,'joints':65,'clips':45,'unchanged_joint_streams':len(ref),
             'skin_hierarchy_rest_inverse_binds_identical':True,'cape_shape_keys':KEYS,'new_cape_weight_streams':morph}
    out.mkdir(exist_ok=True,parents=True)
    (out/'motion_streams.json').write_text(json.dumps(receipt,indent=2)+'\n')
    for a in v['animations']:
        a['channels']=[t for t in a['channels'] if t['target']['path']!='weights']
    payload=json.dumps(v,separators=(',',':')).encode()
    payload+=b' '*((-len(payload))%4)
    head=struct.pack('<4sIIII',b'glTF',2,len(payload)+len(b)+28,len(payload),0x4e4f534a)
    (out/'joint_view.glb').write_bytes(head+payload+struct.pack('<II',len(b),0x004e4942)+b)
    print('STREAMS_OK',len(ref),'original joint channels;',len(morph),'cape only channels')
if __name__=='__main__':
    main()
