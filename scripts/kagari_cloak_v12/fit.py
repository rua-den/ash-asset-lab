"""Kagari V1.2 edit passes; in-place data edits apply to K_Cape only."""
from argparse import ArgumentParser
import hashlib,math,sys
from pathlib import Path
import bpy,numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
from sweep import smooth,weights

BLEND_LOCK='d6720a53f0f3dde1e8063d139447fcb51a7b5f02f56547a414f226e95849ba21'
GLB_LOCK='678f5e4bd65c28c9bcd81bd91567a04a3d518d263421406946737888d66cb684'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def coords(key):
    a=np.empty((len(key.data),3),np.float32)
    key.data.foreach_get('co',a.ravel())
    return a

def shape(c,name,xyz):
    assert len(xyz)==len(c.data.vertices)
    s=c.shape_key_add(name=name,from_mix=False)
    assert s.name==name
    s.data.foreach_set('co',np.asarray(xyz,dtype=np.float32).ravel())
    s.value=0.
    return s

def coat_motion(c,entries):
    keys=c.data.shape_keys
    for track in keys.animation_data.nla_tracks:
        src,=track.strips
        channelbag=src.action.layers[0].strips[0].channelbag(src.action_slot,ensure=True)
        start=src.action_frame_start
        end=src.action_frame_end
        assert end>start
        for key,clips in entries:
            data_path=key.path_from_id('value')
            assert channelbag.fcurves.find(data_path) is None
            f=channelbag.fcurves.new(data_path)
            f.extrapolation='CONSTANT'
            src_shape=clips.get(track.name)
            t=sorted({start,end}|set(range(math.ceil(start),math.floor(end)+1)))
            for j in (t if src_shape else (start,end)):
                v=0. if src_shape is None else src_shape(j)
                k=f.keyframe_points.insert(j,v,options={'FAST'})
                k.interpolation='LINEAR'
            f.update()

def guard(c):
    rest=coords(c.data.shape_keys.key_blocks[0])
    # The UV/mesh contact witness is localized around the positive-upper tab
    # for falling/reload, and an opposite fabric patch for the reach. Use
    # bounded offsets, not a cloth-wide pin or any change to limb clips.
    r=weights('positive',fade=.23)[:,None]*np.asarray([-.04,.021,.025])
    l=weights('negative')[:,None]*np.asarray([0.,.021,0.])
    a=shape(c,'V12_UpperGuard',rest+r)
    b=shape(c,'V12_ReachingGuard',rest+l)
    def envelope(t,left,on,off,right):
        return float(smooth(left,on,t)*(1.-smooth(off,right,t)))
    coat_motion(c,[(a,{
        'Death01':lambda x:float(smooth(21.,26.,x)),
        'Pistol_Reload':lambda x:envelope(x,5.,8.,13.5,17.),
    }),(b,{'PickUp_Table':lambda x:envelope(x,4.,6.,8.,11.)})])

def main():
    p=ArgumentParser()
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--glb',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--stage',choices=('guard',),default='guard')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert bpy.app.version[0]==5 and sha(a.baseline)==BLEND_LOCK and sha(a.glb)==GLB_LOCK
    a.out.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(a.baseline.resolve()))
    c=bpy.data.objects['K_Cape']
    assert len(c.data.vertices)==43*31
    guard(c)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    dst=(a.out/'KAGARI_CLOAK_V1_2.blend').resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
    print('V12_FIT',a.stage,dst.name,sha(dst),flush=True)

if __name__=='__main__':main()
