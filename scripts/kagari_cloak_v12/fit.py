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

def folds(c,clear):
    """Four uneven longitudinal drapes, with shoulder roots held in place."""
    ks=c.data.shape_keys
    rest=coords(ks.key_blocks[0])
    i=np.arange(len(rest))
    u=(i%43)/21.-1.
    t=(i//43)/30.
    gated=smooth(.225,.57,t)
    full=smooth(.32,.94,t)
    field=np.zeros(len(i))
    for center,drift,width,power in (
            (-.77,.118,.140,.041),
            (-.37,-.063,.121,-.027),
            (-.20,.031,.149,.053),
            (.08,.021,.135,-.027),
            (.31,-.036,.201,.048),
            (.56,-.026,.113,-.023),
            (.77,.038,.144,.032)):
        path=center+drift*t*t
        field+=power*np.exp(-((u-path)/width)**2)
    tucked=(.008+.019*np.exp(-((t-.34)/.22)**2))*gated
    dx=u*(.013*smooth(.33,.68,t)+.011*full) + u*.014*np.exp(-((t-.45)/.19)**2)*gated
    dy=(field-.013)*(.20+.80*t)*gated-tucked
    # Keep the folds wrapped away from the boot envelope near the existing
    # lower clearance limit; this is a meridian curvature offset, not a
    # shorter train or a whole-cloak/bone shift.
    dy+=clear*smooth(.52,.86,t)
    dz=(.008*np.exp(-((u+.70)/.23)**2)-.011*np.exp(-((u-.29)/.22)**2))*full
    change=np.column_stack((dx,dy,dz)).astype('f')
    for k in ks.key_blocks:
        k.data.foreach_set('co',(coords(k)+change).ravel())
    c.data.vertices.foreach_set('co',(rest+change).ravel())
    c.data.update()

def sprint_volume(c,depth):
    """Bend existing AirLoad meridian at fixed segment length; Sprint only."""
    k=c.data.shape_keys.key_blocks
    rest=coords(k[0])
    air=coords(k['AirLoad']).reshape(31,43,3).astype('d')
    desired=air.copy()
    us=np.linspace(-1.,1.,43)
    # Shift the deepest lobe off center; keep the furthest outer edges rebounding,
    # like a heavy open curtain attached at the shoulders, not a wider flag.
    bowl=.17+.53*np.exp(-((us+.31)/.55)**2)+.30*np.exp(-((us-.66)/.22)**2)
    for j in range(1,31):
        z=(j-.5)/30.
        diff=air[j]-air[j-1]
        theta=depth*bowl*float(smooth(.34,.89,z))
        h=np.cos(theta);m=np.sin(theta)
        bent=diff.copy()
        bent[:,1]=h*diff[:,1]+m*diff[:,2]
        bent[:,2]=-m*diff[:,1]+h*diff[:,2]
        assert np.max(np.abs(np.linalg.norm(diff,axis=1)-np.linalg.norm(bent,axis=1)))<1e-9
        desired[j]=desired[j-1]+bent
    correction=(desired-air).reshape(1333,3)
    target=shape(c,'V12_FastCurtain',rest+correction)
    coat_motion(c,[(target,{'Sprint_Loop':lambda t:.94})])

def main():
    p=ArgumentParser()
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--glb',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--stage',choices=('guard','form','final'),default='final'
                   )
    p.add_argument('--depth',type=float,default=.95)
    p.add_argument('--clear',type=float,default=.042)
    p.add_argument('--native-export',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert bpy.app.version[0]==5 and sha(a.baseline)==BLEND_LOCK and sha(a.glb)==GLB_LOCK
    a.out.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.open_mainfile(filepath=str(a.baseline.resolve()))
    c=bpy.data.objects['K_Cape']
    assert len(c.data.vertices)==43*31
    guard(c)
    if a.stage in ('form','final'):
        folds(c,a.clear); sprint_volume(c,a.depth)
    if a.stage=='final':
        from finish import roll,baked
        roll(c); baked(c,a.out/'packed')
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    dst=(a.out/'KAGARI_CLOAK_V1_2.blend').resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
    print('V12_FIT',a.stage,dst.name,sha(dst),flush=True)
    if a.native_export:
        for tracks in (c.parent.animation_data.nla_tracks,c.data.shape_keys.animation_data.nla_tracks):
            for t in tracks:t.mute=False;t.is_solo=False
        native=(a.out/'native_blender5.glb').resolve()
        bpy.ops.export_scene.gltf(filepath=str(native),export_format='GLB',
          export_apply=False,export_skins=True,export_animations=True,
          export_animation_mode='NLA_TRACKS',export_morph=True,export_morph_normal=True,
          export_image_format='AUTO',use_visible=True,use_selection=False)
        assert native.stat().st_size>1000000
        print('V12_NATIVE_EXPORT_OK',native.name,sha(native),flush=True)

if __name__=='__main__':main()
