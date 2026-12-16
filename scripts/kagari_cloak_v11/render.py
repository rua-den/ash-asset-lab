"""Cloak-only visual evidence from Blender. Fixed grey studio/ortho projection."""
from argparse import ArgumentParser
from math import radians,sin,cos
from pathlib import Path
import json,sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari'),str(HERE.parent)]
import kg_anim as A
import kg_reference_pose as R

V=Vector
SHOTS={
 '01_standing_front':('rest',0.,0.),
 '02_standing_side':('rest',85.,0.),
 '03_standing_rear_45':('rest',134.,0.),
 '04_standing_back':('rest',180.,0.),
 '05_running_side':('sprint',85.,0.),
 '06_running_rear_45':('sprint',133.,0.),
 '07_running_back':('sprint',180.,1.),
 '08_running_heel_clearance':('heel',-89.,0.),
 '09_cloak_wireframe':('wire',136.,1.),
 '10_cloak_weight_paint':('weight',151.,1.),
 '11_cloak_rig':('rig',138.,1.),
}

def look(sc,cam,az,el,z=.893,span=2.02):
    a,b=map(radians,(az,el))
    target=V((-.022,.132,z))
    cam.data.type='ORTHO'
    cam.data.ortho_scale=span*sc.render.resolution_x/sc.render.resolution_y
    cam.location=target+V((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))*4.
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()

def setup(width,height,samples):
    sc=bpy.context.scene
    for o in list(sc.objects):
        if o.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(o,do_unlink=True)
        elif o.name.startswith('_Proxy') or o.name=='Icosphere':o.hide_render=True
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=4
    sc.cycles.diffuse_bounces=2
    sc.cycles.adaptive_threshold=.06
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.resolution_percentage=100
    sc.render.film_transparent=False
    sc.render.use_motion_blur=False
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='Standard'
    sc.view_settings.exposure=-.57
    sc.world=bpy.data.worlds.new('Cloak QA : neutral gray');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.11,.11,.11,1.)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.75
    cam=bpy.data.objects.new('QA matched camera',bpy.data.cameras.new('Ortho reference'))
    cam.data.dof.use_dof=False
    sc.collection.objects.link(cam)
    sc.camera=cam
    def area(p,power,size):
        light=bpy.data.lights.new('Studio area','AREA')
        light.energy=power;light.shape='DISK';light.size=size
        o=bpy.data.objects.new('Studio area',light)
        sc.collection.objects.link(o)
        o.location=V(p)
        o.rotation_euler=(V((0,.10,1.05))-o.location).to_track_quat('-Z','Y').to_euler()
    area((-3,-1.5,3.7),320,2.8);area((-.6,3.1,3.5),360,3.4)
    area((3,-.5,2.1),180,2.6)
    return sc,cam

def annotate_mesh(cape, arm, mode):
    if mode not in ('wire','weight','rig'):return
    if mode=='wire':
        obj=cape.copy();obj.data=cape.data.copy()
        bpy.context.scene.collection.objects.link(obj)
        wire=bpy.data.materials.new('QA edge loops'); wire.diffuse_color=(0.88,.72,.46,1.)
        wire.use_nodes=True
        wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=wire.diffuse_color
        obj.data.materials.clear();obj.data.materials.append(wire)
        m=obj.modifiers.new('QA quad grid','WIREFRAME')
        m.thickness=.00085;m.offset=1.;m.use_boundary=True
    if mode=='weight':
        layer=cape.data.color_attributes.new(name='Cloak skeletal weights',type='FLOAT_COLOR',domain='POINT')
        colors={'spine_03':V((.33,.016,.018)), 'spine_02':V((.53,.25,.018)), 'spine_01':V((.018,.38,.145)), 'pelvis':V((.017,.18,.54))}
        names={g.index:g.name for g in cape.vertex_groups}
        for v in cape.data.vertices:
            color=sum((colors.get(names[x.group],V((0.,0.,0.)))*x.weight for x in v.groups),V())
            layer.data[v.index].color=(*color,1.)
        m=bpy.data.materials.new('QA bone weight colors');m.use_nodes=True
        color=m.node_tree.nodes.new('ShaderNodeVertexColor');color.layer_name=layer.name
        m.node_tree.links.new(color.outputs['Color'],m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
        cape.data.materials.clear();cape.data.materials.append(m)
    if mode=='rig':
        # X-ray evidence only. The four existing cloth influence joints are
        # drawn at their true x,z coordinates and moved aft for readability.
        for j,name in enumerate(['pelvis','spine_01','spine_02','spine_03']):
            bone=arm.pose.bones[name]
            points=[arm.matrix_world @ q for q in (bone.head,bone.tail)]
            curve=bpy.data.curves.new('QA '+name,'CURVE')
            curve.dimensions='3D';curve.bevel_depth=.008
            s=curve.splines.new('POLY');s.points.add(1)
            for i,p in enumerate(points):s.points[i].co=(p.x,max(.45,p.y),p.z,1)
            m=bpy.data.materials.new('QA '+name);m.diffuse_color=(.83,.30+.11*j,.06,1)
            m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=m.diffuse_color
            curve.materials.append(m)
            ob=bpy.data.objects.new('QA '+name,curve)
            bpy.context.scene.collection.objects.link(ob)

def main():
    p=ArgumentParser()
    p.add_argument('--blend',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--views',default=','.join(SHOTS))
    p.add_argument('--frames',type=float,nargs=2,default=[7.,12.],metavar=('SPRINT','HEEL'))
    p.add_argument('--w',type=int,default=1920)
    p.add_argument('--h',type=int,default=1080)
    p.add_argument('--samples',type=int,default=20)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.out.mkdir(parents=True,exist_ok=True)
    for view in args.views.split(','):
        bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()))
        sc,cam=setup(args.w,args.h,args.samples)
        cape=bpy.data.objects['K_Cape'];arm=cape.parent
        mode,az,el=SHOTS[view]
        for t in cape.data.shape_keys.animation_data.nla_tracks:t.mute=True
        for k in list(cape.data.shape_keys.key_blocks)[1:]:k.value=0.
        if mode in ('sprint','heel'):
            frame=args.frames[0 if mode=='sprint' else 1]
            A.pose(arm,'Sprint_Loop',int(frame))
            cape.data.shape_keys.animation_data.nla_tracks['Sprint_Loop'].mute=False
            sc.frame_set(int(frame),subframe=frame-int(frame))
            bpy.context.view_layer.update()
            assert max(k.value for k in list(cape.data.shape_keys.key_blocks)[1:])>.10
        else:
            R.set_pose(arm,'Idle_Loop',stance=.153)
        look(sc,cam,az,el,z=.64 if mode=='heel' else .90,span=1.58 if mode=='heel' else 2.04)
        annotate_mesh(cape,arm,mode)
        sc.render.filepath=str((args.out/(view+'.png')).resolve())
        assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
        assert Path(sc.render.filepath).stat().st_size>1024
        print('CLOAK_RENDER',view,flush=True)

if __name__=='__main__':main()

