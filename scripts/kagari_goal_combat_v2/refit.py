"""Second visual-only continuation of frozen F, Blender 5.0.1.

Make each subsystem a separate pluggable pass; existing material assignments,
mesh topology, UVs, weights and all action curves remain attached to F rig.
"""
from pathlib import Path
from math import exp, sin, pi
import argparse,hashlib,json,sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'kagari_goal_combat'),str(HERE.parent/'kagari'),
             str(HERE.parent),str(HERE)]
from author import native,stage

F='f793c3642d7256aa4ec8d68ad15c787c0685778c3fba3f5c029ed629d6e3882c'
MANTLE='K_Mantle'
LAP='K_MantleLap'
CL='K_Collar'
CAPE='K_Cape'

def step(a,b,x):
    t=max(0.,min(1.,(x-a)/(b-a)))
    return t*t*(3.-2.*t)
def band(a,b,c,d,x):
    return step(a,b,x)*step(d,c,x)
def near(x,centre,width):
    return exp(-((x-centre)/width)**2)

def sculpt(obj, one, masks=None, transfer=True):
    mesh=obj.data
    ks=mesh.shape_keys
    base=ks.key_blocks[0].data if ks else mesh.vertices
    stats=[]
    for i,e in enumerate(base):
        p=e.co.copy(); mark=masks[i] if masks else None
        target=one(p.copy(),mark,i)
        d=target-p
        stats.append(d.length)
        if ks and transfer:
            for k in ks.key_blocks:k.data[i].co+=d
            mesh.vertices[i].co+=d
        else:e.co=target
    mesh.update()
    return {'changed':sum(x>1e-6 for x in stats),'total':len(stats),'max_displacement':max(stats)}

def robe_run(obj, depth, curtain):
    """Only deepen the *middle* outer fold. Curled tail edge stays near F."""
    k=obj.data.shape_keys.key_blocks['V12_FastCurtain']
    assert len(k.data)==1548
    ds=[]
    for i,v in enumerate(k.data):
        r,x=divmod(i,43);t=min(r,30)/30;s=(x-21)/21
        lane=1. if r<31 else 0.95
        long=band(.22,.57,.78,1.09,t)
        belly=long*(.67+.33*(1-abs(s)**1.3))
        asym=1.+.10*s+.06*sin(4*pi*s)*long
        wave=long*sin(3.10*pi*(s+.09*t))*step(.42,.67,t)
        if curtain=='twist':
            f=band(.18,.47,.76,1.16,t)
            floor_lip=(.35+.65*step(-.48,.84,s))*f
            medial=near(s,.18,.64)*f
            disp=Vector((.036*s*belly*lane,
                .079*floor_lip+.031*belly+.018*wave,
                -depth*(.64*floor_lip+.19*medial)+.048*f*(1-floor_lip)*step(-.15,-.87,s)-.013*wave))
        else:
            disp=Vector((.018*s*belly*lane,
                         depth*.36*belly+.012*wave,
                         -depth*belly*asym-.013*wave))
        v.co+=disp;ds.append(disp.length)
    obj.data.update()
    return {'name':k.name,'depth_input':depth,'max_displacement':max(ds)}

def mantle_template(level):
    assert level in ('balanced','narrow','shell','notch','setback','cutaway')
    def contour(p,_,i):
        x,y,z=p
        side=-1 if x<0 else 1
        a=abs(x)
        sh=step(.093,.220,a)
        # Move the shoulder notch onto the red torso drape's bias rather than
        # flaring it with the sleeve. Left stays longer, right is cut steeper.
        arm_plane=near(y,.042,.111)
        front=step(.068,-.105,y)
        lower=step(1.492,1.339,z)
        arc=step(.04,.20,a)*front
        if level=='balanced':
            p.x-=side*sh*(.033+.013*arm_plane+(.005 if side<0 else 0))
            p.z+=sh*lower*(.041+.026*arm_plane+(.011 if side<0 else 0))
            p.y+=.010*sh*(1-front)-.012*arc
        elif level=='narrow':
            p.x-=side*sh*(.061+.012*arm_plane+(.006 if side<0 else 0))
            p.z+=sh*(.052+.027*arm_plane+(.014 if side<0 else 0))
            p.y+=.017*sh*(1-front)-.016*arc
        else:
            # Bias cut in shoulder plane, preserve cloth coverage in front/back.
            p.x-=side*sh*(.042+.027*arm_plane+(.010 if side<0 else 0))
            p.z+=sh*(.049+.052*arm_plane+(.010 if side<0 else 0))
            p.y+=.015*sh*(1-front)-.023*arc
        if level in ('notch','setback') and side<0:
            # Local notch backed clear of the old short mantle's right-arm
            # cross-sweep. Do not lift the left, back neck, or front clasp.
            notch=band(.111,.154,.235,.279,a)*near(y,-.030,.135)*lower
            if level=='notch':
                p.z+=.083*notch
                p.y+=.045*notch
                p.x+=.013*notch
            else:
                p.z+=.044*notch
                p.y+=.084*notch
                p.x+=.034*notch
        if level=='cutaway' and side<0:
            notch=band(.108,.171,.228,.272,a)*near(y,.024,.122)
            # Cut toward the neck/saddle, rather than leaving an inflated
            # edge far above the sleeve. Unchanged back cape seam.
            u=.89*notch
            p.x=p.x*(1-u)-.113*u
            p.z=p.z*(1-u)+(1.438+.016*near(y,.041,.077))*u
            p.y+=.022*notch
        # The long low diagonal chest point is a distinct front fold,
        # not a globally wider shoulder shell.
        p.z-=.021*front*lower*near(x,.075,.052)
        p.y-=.006*front*lower*near(x,.066,.082)
        return p
    return contour

def lap_contour(p,_,i):
    x,y,z=p
    bias=step(1.48,1.38,z)*near(x,.029,.076)*step(-.050,-.123,y)
    p.z-=.027*bias
    p.y-=.017*bias
    p.x+=.013*bias
    return p

def collar_basis(p,materials,i):
    if materials.intersection({'K_Brass','K_Leather','KGR_Look_OldLinen','KGR_Look_OldLinenEdge'}):
        return p
    x,y,z=p
    side=step(.061,.149,abs(x))
    fore=step(.051,-.125,y)
    rear=step(.075,.207,y)
    # Fold scarf towards the neck with non-uniform compression so the
    # ivory/high standing throat piece stays separate and hardware is fixed.
    p.x*=1.-.22*side
    p.y+=.022*fore-.035*rear
    p.z=1.469+(z-1.469)*(.62+.15*(1-fore))-.004*fore
    arc=band(1.446,1.457,1.490,1.517,z)*near(x,.045,.089)*fore
    p.y-=.012*arc
    p.z-=.006*x*fore
    return p

def clean_morphs(mantle,stage):
    sk=mantle.data.shape_keys
    base=sk.key_blocks['Basis'].data
    if stage=='balanced':mult=.56
    if stage=='narrow':mult=.47
    if stage in ('shell','notch','setback','cutaway'):mult=.51
    # A new swept static cut does most of the work. Reduce lifted fins.
    for h in ('KGR_ShoulderLift_L','KGR_ShoulderLift_R'):
        for v,b in zip(sk.key_blocks[h].data,base):
            m=.34 if stage=='cutaway' and h.endswith('_R') else mult
            v.co=b.co+m*(v.co-b.co)
    mantle.data.update()

def apply(args):
    sc=bpy.context.scene
    arm=bpy.data.objects['Armature']
    cape=bpy.data.objects[CAPE]
    receipt={}
    if args.mantle:
        ob=bpy.data.objects[MANTLE]
        if args.mantle=='adaptive':
            keys=ob.data.shape_keys.key_blocks
            f_coords=[v.co.copy() for v in keys['Basis'].data]
            shape_base=mantle_template('balanced')
            shape_open=mantle_template('notch')
            shape_inner=mantle_template('shell')
            def base_cut(p,_,i):
                # Keep the studied bias cut on idle; open only the active
                # side farther when the F shoulder weight asks for it.
                return shape_base(p.copy(),None,i).lerp(shape_inner(p.copy(),None,i),.63)
            receipt[MANTLE]=sculpt(ob,base_cut)
            clean_morphs(ob,'shell')
            for i,p in enumerate(f_coords):
                if abs(p.x)<.065:continue
                field='KGR_ShoulderLift_R' if p.x<0 else 'KGR_ShoulderLift_L'
                q=shape_open(p.copy(),None,i)
                b=base_cut(p.copy(),None,i)
                motion=q-b
                amp=1.62 if p.x<0 else 1.22
                keys[field].data[i].co+=amp*motion
            ob.data.update()
        else:
            receipt[MANTLE]=sculpt(ob,mantle_template(args.mantle))
            clean_morphs(ob,args.mantle)
        receipt[LAP]=sculpt(bpy.data.objects[LAP],lap_contour)
    if args.collar:
        ob=bpy.data.objects[CL]
        by_vertex={v.index:set() for v in ob.data.vertices}
        for face in ob.data.polygons:
            for i in face.vertices:
                by_vertex[i].add(ob.data.materials[face.material_index].name)
        receipt[CL]=sculpt(ob,collar_basis,by_vertex)
    if args.belly:
        receipt[CAPE]=robe_run(cape,args.belly,args.curtain)
    stage(arm,cape,'Idle_Loop',1.)
    txt=bpy.data.texts.new('KAGARI — SECOND VISUAL STUDY')
    txt.write('''Visual-only continuation of candidate F. Alternate cut, scarf
and Sprint cloth sculpt. Original tracks, materials, skin, and figure identity
remain intact. Animations are edited in the prior Asset Lab sources.''')
    bpy.context.preferences.filepaths.save_version=0
    out=args.out
    st=out/'KAGARI_GOAL_COMBAT_V2.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(st),compress=True)
    (out/'refit.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('KGR_V2_REFIT',json.dumps(receipt),flush=True)
    if args.native:native(arm,cape,out/'native.glb')
def main():
    a=argparse.ArgumentParser()
    a.add_argument('baseline',type=Path)
    a.add_argument('out',type=Path)
    a.add_argument('--mantle',choices=['balanced','narrow','shell','notch','setback','adaptive','cutaway'])
    a.add_argument('--collar',action='store_true')
    a.add_argument('--belly',type=float)
    a.add_argument('--curtain',choices=['drop','twist'],default='drop')
    a.add_argument('--native',action='store_true')
    args=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert bpy.app.version[:3]==(5,0,1) and hashlib.sha256(args.baseline.read_bytes()).hexdigest()==F
    args.out=args.out.resolve();args.out.mkdir(parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(args.baseline.resolve()))
    apply(args)

if __name__=='__main__':main()
