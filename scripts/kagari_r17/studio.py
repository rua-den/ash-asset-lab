"""Independent portrait proof. Stage only camera, lights and backdrop in a scratch scene."""
import bpy
from math import radians,cos,sin
from mathutils import Vector, Matrix
from pathlib import Path
assert not bpy.app.background and bpy.types.blendermcp_server.running
sc=bpy.context.scene
def studio(name,angle=0,z=1.60,y=0.,scale=.442,W=520,H=688,samples=9,drop=0.):
    cam_name='Proof_Camera'
    for o in list(sc.objects):
        if o.name.startswith('Proof_') and o.type in ('LIGHT','CAMERA'):
            bpy.data.objects.remove(o,do_unlink=True)
    def located(obj,pos,aim=(0.,-.03,1.618)):
        sc.collection.objects.link(obj);obj.location=pos
        obj.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    target=(0,y,z)
    c=bpy.data.cameras.new(cam_name);c.type='ORTHO';c.ortho_scale=scale
    cam=bpy.data.objects.new(cam_name,c)
    t=radians(angle)
    located(cam,(3.8*sin(t),y-3.8*cos(t),z-drop),target)
    sc.camera=cam
    def panel(label,pos,color,energy,size):
        nm='Proof_'+label
        d=bpy.data.lights.new(nm,'AREA')
        d.energy=energy;d.color=color;d.shape='DISK';d.size=size
        located(bpy.data.objects.new(nm,d),pos)
    panel('Softbox',(-.58,-.91,2.134),(1.,.863,.777),21,.64)
    panel('Window',(.64,-.92,1.814),(.76,.855,1.),9,.80)
    panel('Rim',(-.40,.680,1.82),(1.,.61,.435),15,.42)
    panel('Seam',(.41,.38,2.00),(1.,.80,.64),9,.32)
    panel('Bounce',(.05,-.58,1.36),(1.,.78,.67),1.35,.50)
    if not sc.world:sc.world=bpy.data.worlds.new('Proof_World')
    sc.world.use_nodes=True
    w=sc.world.node_tree.nodes.get('Background')
    w.inputs[0].default_value=(.051,.038,.035,1.)
    w.inputs[1].default_value=1.
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=samples
    sc.cycles.max_bounces=3
    sc.cycles.use_denoising=False
    sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=0.
    sc.render.film_transparent=False
    sc.render.use_compositing=False
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(Path.cwd()/'shots'/(name+'.png'))
    bpy.context.view_layer.update()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('STUDIO',name,angle,scale,W,H,samples,drop)


def inspection_pose():
    """Use on a fresh, neutral import with all animation tracks muted."""
    arm=bpy.data.objects["Armature"]
    for side,sign in (('l',1.),('r',-1.)):
        def twist(name,axis,angle):
            bone=arm.pose.bones[name+'_'+side]
            pivot=bone.matrix.translation
            bone.matrix=(Matrix.Translation(pivot) @ Matrix.Rotation(radians(angle),4,axis)
                         @ Matrix.Translation(-pivot) @ bone.matrix)
            bpy.context.view_layer.update()
        twist('clavicle','Y',sign*6.0)
        twist('upperarm','Y',sign*72.0)
        twist('lowerarm','Y',sign*5.0)
        twist('lowerarm','X',-6.)
        twist('hand','Z',sign*-13.)
        for bone in ('upperarm','hand','thigh','foot'):
            print(side,bone,arm.pose.bones[bone+'_'+side].head)
