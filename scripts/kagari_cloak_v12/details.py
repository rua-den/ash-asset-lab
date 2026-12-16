"""Real macro and technical renders for the formed cloth and its existing rig."""
import argparse,json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'kagari_cloak_v11')]
from turntable import stage,pose
from render import annotate_mesh

P=Vector
SHOTS={
 '01_shoulder_attachment':('rest',1,125,5,(-.055,.215,1.401),.55,None),
 '02_mantle_overlap':('rest',1,177,5,(.018,.16,1.402),.54,None),
 '03_primary_folds':('rest',1,155,7,(0.,.256,.83),1.05,None),
 '04_back_emblem':('rest',1,175,1,(0.,.235,1.104),.58,None),
 '05_fabric_surface':('rest',1,163,9,(.10,.23,.87),.26,None),
 '06_hem_thickness':('rest',1,145,-10,(.04,.335,.42),.46,None),
 '07_inner_cloak':('rest',1,28,-6,(.0,.35,.60),.80,None),
 '08_boot_clearance':('rest',1,137,3,(0.,.21,.365),.74,None),
 '09_heel_clearance_L':('Sprint_Loop',10,90,0,(.025,.66,.64),1.06,None),
 '10_heel_clearance_R':('Sprint_Loop',2.5,270,0,(.005,.67,.64),1.06,None),
 '11_wireframe':('rest',1,136,4,(0.,.20,.90),2.01,'wire'),
 '12_solid_clay':('rest',1,142,4,(0.,.20,.90),1.97,'clay'),
 '13_face_orientation':('rest',1,130,7,(0,.2,.85),1.80,'orientation'),
 '14_weight_paint':('rest',1,147,5,(0,.20,.9),1.98,'weight'),
 '15_cloak_rig':('rest',1,138,5,(0,.20,.9),1.98,'rig'),
 '16_inner_face_orientation':('rest',1,15,3,(0,.20,.63),1.20,'orientation'),
}

def tech(c,arm,mode):
    if mode in ('wire','weight','rig'):
        annotate_mesh(c,arm,mode)
        return
    if mode not in ('orientation','clay'):return
    m=bpy.data.materials.new('QA '+mode)
    m.use_nodes=True
    n=m.node_tree.nodes
    shader=n.get('Principled BSDF')
    if mode=='clay':
        shader.inputs['Base Color'].default_value=(.42,.39,.36,1.)
        bpy.context.view_layer.material_override=m
    elif mode=='orientation':
        select=n.new('ShaderNodeMixRGB')
        select.inputs[1].default_value=(.06,.21,.56,1.)
        select.inputs[2].default_value=(.56,.08,.11,1.)
        normal=n.new('ShaderNodeNewGeometry')
        m.node_tree.links.new(normal.outputs['Backfacing'],select.inputs[0])
        m.node_tree.links.new(select.outputs[0],shader.inputs['Base Color'])
        c.data.materials.clear();c.data.materials.append(m)
    shader.inputs['Roughness'].default_value=.90

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--blend',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--shots',default=','.join(SHOTS))
    p.add_argument('--samples',type=int,default=15)
    p.add_argument('--workbench',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    a.out.mkdir(exist_ok=True,parents=True)
    for shot in a.shots.split(','):
        bpy.ops.wm.open_mainfile(filepath=str(a.blend.resolve()))
        sc,cam=stage(1920,1080,a.samples)
        name,f,az,el,k,span,mode=SHOTS[shot]
        pose(name,f)
        if el<0:bpy.data.objects['Neutral QA ground'].hide_render=True
        cliff=k
        rot,pitch=map(math.radians,(az,el))
        cam.data.type='ORTHO';cam.data.ortho_scale=span*1920/1080
        cam.location=P(cliff)+P((math.sin(rot)*math.cos(pitch),-math.cos(rot)*math.cos(pitch),math.sin(pitch)))*4
        cam.rotation_euler=(P(cliff)-cam.location).to_track_quat('-Z','Y').to_euler()
        c=bpy.data.objects['K_Cape'];arm=c.parent
        tech(c,arm,mode)
        if a.workbench and mode not in ('orientation',) and shot not in ('05_fabric_surface','06_hem_thickness'):
            sc.render.engine='BLENDER_WORKBENCH'
            vp=sc.display.shading
            vp.light='STUDIO'
            vp.color_type={'clay':'SINGLE','weight':'VERTEX','wire':'MATERIAL','rig':'MATERIAL'}.get(mode,'TEXTURE')
            vp.single_color=(.52,.46,.42)
            vp.show_cavity=True
            vp.cavity_type='BOTH'
            vp.show_shadows=False
            vp.show_specular_highlight=False
            vp.background_type='WORLD'
            sc.world.color=(.145,.145,.145)
            sc.display.render_aa='FXAA'
        f=(a.out/(shot+'.png')).resolve()
        sc.render.filepath=str(f)
        assert bpy.ops.render.render(write_still=True)=={'FINISHED'} and f.stat().st_size>1024
        print('V12_CLOAK_MACRO',shot,flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(a.blend.resolve()))
    c=bpy.data.objects['K_Cape'];uv=c.data.uv_layers.active.uv
    pairs=[]
    for face in c.data.polygons:
        pts=[list(uv[i].vector)for i in face.loop_indices]
        pairs+=list(zip(pts,pts[1:]+pts[:1]))
    (a.out/'17_uv_edges.json').write_text(json.dumps(pairs)+'\n')

if __name__=='__main__':main()
