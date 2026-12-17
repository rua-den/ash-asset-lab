"""Lower the two upper bib edges toward the hood roll, without shifting lower garment."""
from mathutils import Vector
import bpy, math
ns=bpy.app.driver_namespace
def smooth(a,b,v):
    t=max(0.,min(1.,(v-a)/(b-a)));return t*t*(3-2*t)

def blend_panels():
    for name in ('KGR_V4_Three_Panel_Mantle','K_MantleLap'):
        ob=bpy.data.objects[name]; key='r5-panel-'+name
        if key not in ns: ns[key]=ob.data.copy()
        src=ns[key]; me=ob.data
        tint=me.color_attributes.get('KagariFrameTint') or me.color_attributes.new(name='KagariFrameTint',type='FLOAT_COLOR',domain='POINT')
        for a,b in zip(src.vertices,me.vertices):
            x,y,z=tuple(c*1000 for c in a.co)
            region=(1-smooth(-37,10,y))*(1-smooth(110,190,abs(x)))*smooth(1416,1489,z)
            near=(1-smooth(86,172,abs(x)))*region
            if name=='K_MantleLap':
                dy=near*38
                dz=near*24
            else:
                dy=near*28
                dz=near*(32+8*math.cos(x*.041))
            b.co=Vector((x+math.copysign(7.5*near,x),y+dy,z-dz))*.001
            tint.data[a.index].color=(1-.27*region,1-.60*region,1-.52*region,1.)
        me.color_attributes.active_color=tint
        for i,base in enumerate(src.materials):
            name='KGR_R5_'+ob.name[2:]+'_'+str(i)
            m=bpy.data.materials.get(name)
            if m is None:
                m=base.copy();m.name=name
                n=m.node_tree
                p=next(a for a in n.nodes if a.type=='BSDF_PRINCIPLED')
                bc=p.inputs['Base Color']
                prev=bc.links[0].from_socket if bc.is_linked else None
                v=n.nodes.new('ShaderNodeVertexColor');v.layer_name=tint.name
                mul=n.nodes.new('ShaderNodeMix');mul.data_type='RGBA';mul.blend_type='MULTIPLY'
                mul.inputs[0].default_value=1.
                mul.inputs[6].default_value=bc.default_value
                if prev:n.links.new(prev,mul.inputs[6])
                n.links.new(v.outputs['Color'],mul.inputs[7])
                n.links.new(mul.outputs[2],bc)
            me.materials[i]=m
        me.update()

def relax_hood():
    ob=bpy.data.objects['K_Hood']
    mod=ob.modifiers.get('Portrait rounded hood') or ob.modifiers.new('Portrait rounded hood','SUBSURF')
    mod.levels=1; mod.render_levels=1; mod.boundary_smooth='PRESERVE_CORNERS'
    # Genuine local variant; no optical green sewing thread.
    pip=ob.data.materials[3]
    m=bpy.data.materials.get('KGR_R5_HoodThread')
    if m is None:
        m=pip.copy();m.name='KGR_R5_HoodThread'
        p=next(a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED')
        for k in ('Base Color','Normal','Metallic'):
            for a in list(p.inputs[k].links):m.node_tree.links.remove(a)
        p.inputs['Base Color'].default_value=(.047,.009,.011,1.)
        p.inputs['Roughness'].default_value=.9
        p.inputs['Metallic'].default_value=0.
    ob.data.materials[3]=m
    # Rounded hood folds darken the interior without strong green trim.
    bpy.context.view_layer.update()

blend_panels()
relax_hood()
