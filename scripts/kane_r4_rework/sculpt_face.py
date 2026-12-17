# Stage 1: R4 likeness sculpt. Inputs: real source mesh + its packed Goal images. All areas in metres.
import sys,bpy,numpy as np
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]; root=Path(argv[0]);sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
if hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()!='e202b3b161f0875e79e0f232455c8e96c3f03ebad4322e86d0ed4ecffe80f4e4':raise ValueError('Expected original, exact R4')
face=bpy.data.objects['16 • Kane face'];brows=bpy.data.objects['19 • Brow strands']
report={'source_commit':'f91a632e8779bdfe6067797a36416acbb8359e1e','stage':'Face','objects':{}}
def facefield(o):
    v=base(o);x,y,z=v.T;xc=x-.002; a=np.abs(xc);sg=np.sign(xc);d=np.zeros_like(v)
    ant=sm(.012,-.047,y)
    # Nasal envelope follows the reference bridge past the inner canthi without shifting the orbit.
    nose=g(xc,0,.016)*g(z,1.677,.014)*sm(-.084,-.110,y)
    d[:,2]-=.0094*nose;d[:,1]-=.0012*nose
    # Less spherical tip and a more defined alar transition.
    d[:,0]+=sg*.0015*g(a,.011,.006)*g(z,1.675,.007)*ant
    # Longer philtrum, relaxed oral line and forward lower vermilion, applied to lips/seam as a whole.
    lips=g(xc,0,.043)*g(z,1.645,.0175)*sm(-.064,-.096,y)
    d[:,2]-=.0087*lips;d[:,1]-=.0036*lips
    d[:,0]+=sg*.0016*g(a,.022,.007)*g(z,1.645,.007)*ant
    d[:,2]+=.0008*g(a,.024,.005)*g(z,1.646,.0035)*ant
    # Bring out mandibular angle laterally rather than enlarging the chin tip.
    jaw=g(a,.061,.018)*g(z,1.628,.027)*sm(.004,-.042,y)
    d[:,0]+=sg*.0052*jaw;d[:,2]-=.0024*jaw
    chin=g(xc,0,.039)*g(z,1.611,.014)*sm(-.039,-.097,y)
    d[:,1]+=.0044*chin;d[:,2]-=.0033*chin
    # Planar cheek and submalar transition. Give the midface a continuous turn under the eye.
    cheek=g(a,.045,.015)*g(z,1.674,.018)*ant
    d[:,1]+=.0023*cheek;d[:,0]+=sg*.0015*cheek
    # Orbital block, carried into lids and independent brow fibres.
    orbit=g(a,.034,.023)*g(z,1.708,.011)*sm(-.035,-.067,y)
    d[:,2]+=(.0008*(a-.03)/.025-.085*(z-1.7065))*orbit
    ridge=g(z,1.72,.0055)*sm(-.038,-.067,y)
    d[:,2]+=(.0014*g(a,.044,.012)-.0013*g(a,.014,.007))*ridge
    # Re-site and shape ears: high helix, rearward bowl, proud helix rim, recessed concha.
    ear=sm(.058,.078,a)*g(y,-.012,.021)*g(z,1.683,.030)
    d[:,0]+=sg*.0044*ear;d[:,1]+=.0068*ear;d[:,2]+=.0060*ear
    inner=g(y,-.011,.006)*g(z,1.681,.010)*sm(.072,.084,a)
    d[:,0]-=sg*.0022*inner
    return d
for o in [face,brows]:
    delta=facefield(o);apply(o,delta);report['objects'][o.name]=modstats(delta)
# New fixed 3D complexion glaze. The packed Goal supplies colour only: this is a skinned surface, not a plane.
# Reference coordinates are written to the mesh once in rest space and deform with it. Keep orbital/opening
# geometry and its original material where projection would create double lashes or paint hair onto the skin.
v=base(face);x,y,z=v.T;front=np.column_stack([.5+(x-.001)/.322,.5+(z-1.6984)/.322]);profile=np.column_stack([.5+(y+.015)/.322,.5+(z-1.690)/.322])
image_uv(face,'RW | frontal glaze',front);image_uv(face,'RW | lateral glaze',profile)
a=np.abs(x-.002);ant=sm(-.005,-.069,y);eye=1.-.97*g(a,.034,.021)*g(z,1.706,.011)
forehead=sm(1.751,1.726,z)
w=.76*sm(1.594,1.613,z)*forehead*eye*sm(.083,.065,a)*ant
# damp high-contrast glossy patches in original projection without painting solid lights or shadow cards
side=.67*sm(.026,.062,a)*sm(-.028,-.056,y)*sm(1.60,1.622,z)*sm(1.725,1.703,z)
attr(face,'RW.Front.w',w);attr(face,'RW.Side.w',side)
mat=bpy.data.materials['R4 • Complexion'];nt=mat.node_tree;bs=nt.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value=.60;bs.inputs['Specular IOR Level'].default_value=.13;nt.nodes['Bump'].inputs['Strength'].default_value=.13
def tex(uvname,image,loc):
    u=nt.nodes.new('ShaderNodeUVMap');u.uv_map=uvname;u.location=(loc[0]-200,loc[1]);t=nt.nodes.new('ShaderNodeTexImage');t.name=uvname;t.label=uvname;t.image=bpy.data.images[image];t.extension='EXTEND';t.location=loc;nt.links.new(u.outputs['UV'],t.inputs[0]);return t.outputs['Color']
def glaze(existing, val, weight, n,loc):
    fac=nt.nodes.new('ShaderNodeAttribute');fac.attribute_name=weight;fac.location=(loc[0]-190,loc[1]+100)
    m=nt.nodes.new('ShaderNodeMixRGB');m.name=n;m.label=n;m.location=loc;nt.links.new(fac.outputs['Fac'],m.inputs[0]);nt.links.new(existing,m.inputs[1]);nt.links.new(val,m.inputs[2]);return m.outputs[0]
orig=nt.nodes['Lateral transition'].outputs[0];fronttex=tex('RW | frontal glaze','Kane-R3-Head-Front.png',(-280,620));sidetex=tex('RW | lateral glaze','Kane-R3-Head-Side.png',(-280,980))
p=glaze(orig,fronttex,'RW.Front.w','RW • frontal cheek and bridge',(160,700))
p=glaze(p,sidetex,'RW.Side.w','RW • lateral jaw and cheek',(400,760))
nt.links.new(p,nt.nodes['Painted light'].inputs['Color'])
# Reduce residual glints from spherical eyes; painted eyes in the goal still have 1 readable catchlight.
iris=bpy.data.materials['R4 • Amber'].node_tree.nodes['Principled BSDF'];iris.inputs['Roughness'].default_value=.34;iris.inputs['Coat Weight'].default_value=.06
finish(root,'Face',report,'Kane-R3-Head-Front.png')
