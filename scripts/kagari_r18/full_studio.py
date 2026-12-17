"""R18 full-body Cycles inspection on the *actual* reimported runtime GLB.
Run with studio.py in a shared Blender MCP GUI namespace. No pose or
lighting is saved to the runtime asset. Both inputs use the same setup.
"""
import bpy
from math import radians,sin,cos,pi
from mathutils import Vector
from pathlib import Path

assert bpy.context.screen and not bpy.app.background and bpy.types.blendermcp_server.running


def full_studio(label,angle=0.,W=456,H=1110,samples=46):
    # On a clean, neutral import, call inspection_pose() first.
    sc=bpy.context.scene
    for obj in list(sc.objects):
        if obj.name.startswith('Study_'):
            bpy.data.objects.remove(obj,do_unlink=True)
    theta=radians(angle)

    def position(x,y,z):
        return Vector((cos(theta)*x-sin(theta)*y,sin(theta)*x+cos(theta)*y,z))

    def place(data,xyz,aim):
        obj=bpy.data.objects.new(data.name,data)
        sc.collection.objects.link(obj)
        obj.location=position(*xyz)
        obj.rotation_euler=(position(*aim)-obj.location).to_track_quat('-Z','Y').to_euler()
        return obj

    key=bpy.data.cameras.new('Study_Camera')
    key.type='ORTHO'
    key.ortho_scale=1.948
    sc.camera=place(key,(0,-5.8,1.16),(0,.02,.89))
    for name,xyz,look,energy,col,diam in (
        ('North',(-1.10,-1.28,2.32),(0.,-.075,1.24),66.,(1.,.871,.787),1.21),
        ('Bone',(1.08,-1.5,1.5),(0.,-.07,1.1),36.,(.74,.83,1.),1.55),
        ('Edge',(-.71,.55,1.73),(-.06,0,1.02),51.,(1.,.674,.51),.44),
        ('Trim',(.93,.64,2.05),(.05,-.04,1.2),77.,(1.,.76,.555),.65),
        ('Soles',(-.51,-.63,.54),(0.,-.08,.19),11.,(1.,.831,.665),.82),
        ('Face',(.025,-1.4,1.28),(0.,-.06,1.55),9.,(1.,.855,.789),.88)):
        data=bpy.data.lights.new('Study_'+name,'AREA')
        data.energy=energy
        data.color=col
        data.shape='DISK'
        data.size=diam
        place(data,xyz,look)
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    shoe=sc.objects['K_Boots'].evaluated_get(dg)
    z=min((shoe.matrix_world@v.co).z for v in shoe.data.vertices)-.0001
    profile=[(-7.,z),(1.,z)]
    for k in range(1,19):
        t=k*pi/36.
        profile.append((1.+1.2*sin(t),z+1.2*(1.-cos(t))))
    profile.append((2.2,7.))
    V=[position(x,y,h) for y,h in profile for x in (-9.,9.)]
    F=[(i,i+1,i+3,i+2) for i in range(0,len(V)-2,2)]
    data=bpy.data.meshes.new('Study_Floor')
    data.from_pydata(V,[],F)
    wall=bpy.data.objects.new('Study_Floor',data)
    sc.collection.objects.link(wall)
    for f in data.polygons:f.use_smooth=True
    mat=bpy.data.materials.new('Study_Earth')
    mat.use_nodes=True
    node=mat.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(.124,.101,.094,1.)
    node.inputs['Roughness'].default_value=.96
    wall.data.materials.append(mat)
    if not sc.world:
        sc.world=bpy.data.worlds.new('Study_World')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.085,.072,.066,1.)
    bg.inputs[1].default_value=.93
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=3
    sc.render.resolution_x=W
    sc.render.resolution_y=H
    sc.render.resolution_percentage=100
    sc.render.film_transparent=False
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=0.
    sc.render.use_compositing=False
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(Path.cwd()/'shots'/(label+'.png'))
    bpy.context.view_layer.update()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('FULL_STUDIO',label,angle,W,H,samples,round(z,6))
