"""Matched portrait and orthographic turntable cameras for V2 and R1."""
import sys,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari'),str(HERE.parent)]
import bpy
from mathutils import Vector as V,Quaternion,Matrix
import kg_reference_pose as R
import kg_anim as A

def studio(samples=28):
    sc=bpy.context.scene
    arm=next(o for o in sc.objects if o.type=='ARMATURE' and o.animation_data)
    for o in list(sc.objects):
        if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o,do_unlink=True)
        elif o.name.startswith(('_Proxy','Icosphere')):o.hide_render=True
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1
    sc.cycles.adaptive_threshold=.023
    sc.cycles.seed=437
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.film_transparent=False
    sc.view_settings.view_transform='Standard'
    sc.world=sc.world or bpy.data.worlds.new('Ash graphite')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background']
    bg.inputs[0].default_value=(.024,.023,.029,1.)
    bg.inputs[1].default_value=.89
    sc.view_settings.exposure=-.96
    group=bpy.data.collections.new('R1 • Studio  |  no export')
    sc.collection.children.link(group)
    def light(name,p,target,energy,size,tone):
        data=bpy.data.lights.new(name,'AREA')
        data.energy=energy;data.shape='DISK';data.size=size;data.color=tone
        ob=bpy.data.objects.new(name,data);group.objects.link(ob)
        ob.location=p;ob.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    light('01 • Silk softbox',(-2.3,-2.7,3.15),(0,0,1.19),230,2.45,(1,.87,.81))
    light('02 • Large bounce',(2,-2.6,1.86),(0,0,1.16),130,2.45,(.84,.89,1))
    light('03 • Amber rim',(1.1,1.47,2.54),(0,0,1.20),178,1.36,(1.,.61,.39))
    light('04 • Slate edge',(-1.6,1.5,2.28),(0,0,1.30),140,1.66,(.81,.84,1.))
    light('05 • Eye card',(-.12,-1.23,1.63),(0,0,1.62),8.,.82,(1.,.91,.80))
    data=bpy.data.cameras.new('Kagari portrait')
    cam=bpy.data.objects.new(data.name,data);group.objects.link(cam)
    sc.camera=cam
    return sc,arm,cam

def pose(arm,name):
    if name in ('attack','roll','jog','crouch','swim','cast'):
        clip,t={'attack':('Sword_Attack',.38),'roll':('Roll',.45),
                'jog':('Jog_Fwd_Loop',.35),'crouch':('Crouch_Fwd_Loop',.55),
                'swim':('Swim_Fwd_Loop',.875),'cast':('Spell_Simple_Shoot',.5)}[name]
        a,b=A.clip_range(arm,clip)
        A.pose(arm,clip,round(a+t*(b-a)))
    else:
        R.set_pose(arm,'Idle_Loop',stance=.156)
        # A presentation pose only; no keys are edited or exported.
        for side,s in [('l',1),('r',-1)]:
            upper=arm.pose.bones['upperarm_'+side]
            axis=upper.tail-upper.head
            turn=Matrix.Rotation(math.radians(2.1*s),4,'Y')
            target=turn@upper.matrix
            target.translation=upper.head
            upper.matrix=target
            bpy.context.view_layer.update()
        head=arm.pose.bones['Head']
        end=Matrix.Rotation(math.radians(-5.),4,'X')@head.matrix
        end.translation=head.head
        head.matrix=end
        bpy.context.view_layer.update()

def aim(sc,cam,name,h):
    views={
      'front':(0,0,.90,1.98,.52), 'threeq':(-34,0,.90,1.98,.52),
      'side':(90,0,.90,1.98,.52), 'rear3':(137,0,.90,1.98,.52),
      'back':(180,0,.90,1.98,.52),'hero':(-28,3,.94,2.06,.68),
      'face':(-32,-5,1.605,.506,.86),'frontface':(0,-2,1.611,.52,.86),
      'waist':(-32,4,1.132,.64,1.),'torso':(20,1,1.354,.681,1.),
      'iso':(43,38,.90,3.22,.86),'feet':(25,8,.27,.616,1.),
      'crest':(180,0,1.12,.753,.86),
      'attack':(-52,11,.89,2.01,1.),'roll':(42,8,.69,2.17,1.),
      'jog':(38,8,.90,1.93,1.),'crouch':(-37,9,.77,1.75,1.),
      'swim':(45,18,.70,2.28,1.),'cast':(32,8,.92,2.09,1.)}
    a,b,z,span,ratio=views[name]
    a,b=map(math.radians,(a,b))
    target=V((0,.018,z))
    if name in ('face','frontface'):target.y=-.007
    sc.render.resolution_y=h;sc.render.resolution_x=round(h*ratio)
    cam.data.type='ORTHO';cam.data.ortho_scale=span
    cam.location=target+V((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))*4
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--blend',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--views',default='front,threeq,side,rear3,back,face,frontface,waist,torso,feet,crest,attack,roll,iso')
    p.add_argument('--res',type=int,default=1152)
    p.add_argument('--samples',type=int,default=32)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()))
    args.out.mkdir(parents=True,exist_ok=True)
    sc,arm,cam=studio(args.samples)
    for name in args.views.split(','):
        pose(arm,name);aim(sc,cam,name,args.res)
        sc.render.filepath=str((args.out/(name+'.png')).resolve())
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        assert Path(sc.render.filepath).stat().st_size>1024
        print('STUDIO',name,flush=True)
