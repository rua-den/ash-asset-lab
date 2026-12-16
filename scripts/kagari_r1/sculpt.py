"""Editable additions for Kagari. Dimensions in metres; Blender Z up, front -Y.
Keep body, face topology, rig and motion library from the V2 source. Drapery
is rebuilt directly in the rest space; no pre-posed or unskinned pieces.
"""
from math import pi, tau, sin, cos, exp, sqrt, copysign, atan2
import bmesh
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
import kg_common as C
import kg_mantle, kg_hood, kg_cape
import cloth

ss=C.smoothstep
lerp=C.lerp
objs=bpy.data.objects

def slot(mesh,k):
    for f in mesh.faces:f.material_index=k
    return mesh

def meshpart(points,radius,mat=1,sides=4,closed=False):
    bm=C.tube(points,radius,sides,closed)
    C.box_uv(bm,4.)
    return slot(bm,mat)

def piece(name,parts,mats,rig,fn):
    old=objs.get(name)
    if old:
        data=old.data
        bpy.data.objects.remove(old,do_unlink=True)
        if data.users==0:bpy.data.meshes.remove(data)
    mesh=C.merge(parts)
    mesh.normal_update()
    ob=C.make_object(name,mesh)
    for m in mats: ob.data.materials.append(bpy.data.materials['K_'+m])
    C.rig_object(ob,rig)
    C.formula_weights(ob,fn)
    return ob

def patch(grid,island,flip=False,closed=False):
    return cloth.cut(C.loft(grid,closed=closed,flip=flip),island)

def sample(n):
    return [i/(n-1) for i in range(n)]

def pin(p,normal,r,brass=2,lining=1):
    """Turned, inset bronze rosette; dark recesses around a divided boss."""
    n=V(normal).normalized()
    x=n.cross(V((0,0,1))).normalized();y=n.cross(x)
    def row(k,h,star=False):
        return [p+n*h*r+(x*cos(i*tau/16)+y*sin(i*tau/16))*r*
              (k if not star or i%2==0 else .24) for i in range(16)]
    rings=[row(1.16,-.12),row(1.02,.035),row(.94,.16),row(.76,.17),
           row(.65,.09),row(.60,.105,True),row(.14,.25)]
    bm=C.loft(rings,closed=True,cap_last=True)
    bm.faces.index_update()
    for f in bm.faces:
        f.material_index=lining if f.index//16 in (0,3,4) else brass
    return bm

def hood_weight(p):
    return C.blend_chain(p.z,[(1.394,'spine_03'),(1.478,'neck_01'),(1.575,'Head')])

def hood(rig):
    # Cut over the head like a barrel, not a cone. Front is an open horseshoe.
    # Top edge projects beyond the swept locks, gathering into a roomy nape.
    def shape(u,t):
        a=(u-.5)*4.91
        s,c=sin(a),cos(a)
        limit=ss(.72,1.,t)
        band=exp(-((t-.036)/.025)**2)
        lower=ss(.73,-.42,c)
        fold=lower*(.006*cos(a*8+10*t)+.003*cos(a*15-9*t))*(.52+t)
        w=(.116+.010*sin(pi*t)+band*.0023+fold)*(1-.49*limit)
        zc=1.588-.032*t-.023*limit
        high=(.176+.039*sin(pi*t)+band*.002+fold)*(1-.8*limit)
        x=w*s+.003*sin(pi*t)
        yfront=.048-.167*ss(-.84,1.,c)+.008*s
        rear=.177+.016*c+.009*s-.012*limit
        y=lerp(yfront,rear,t)+.018*sin(pi*t)*(.3+.7*lower)
        z=zc+high*c-.010*lower*t+.008*s*sin(pi*t)
        y-=.039*ss(1.606,1.49,z)*ss(.61,.99,t)
        z+=.014*ss(1.60,1.49,z)*ss(.61,.99,t)
        y-=.015*ss(.85,1,c)*ss(.15,.0,t)
        z+=.006*ss(.94,1,c)*ss(.15,.0,t)
        return V((x,y,z))
    ts=[0,.032,.058,.115,.20,.30,.41,.52,.64,.74,.81,.865,.925,1.]
    rows=[[shape(u,t) for u in sample(33)] for t in ts]
    # The front opening is lined only where it can be seen. The side and rear
    # continue underneath the shoulder roll so the back cannot appear hollow.
    outer=patch(rows,'hood')
    inset=[]
    for row in rows[:5]:
        inset.append([p+V((-p.x*.037,.0015,(1.601-p.z)*.030)) for p in row])
    liner=slot(C.loft(inset,flip=True),1)
    rim=slot(C.loft([rows[0],inset[0]],flip=True),1)
    end=[p.lerp(V((0,.166,1.506)),.965) for p in rows[-1]]
    back=patch([rows[-1],end],'hood')
    seam=meshpart([r[16] for r in rows],.00112,1,4)
    piping=meshpart(rows[0],.00153,3,4)
    parts=[outer,liner,rim,back,seam,piping]
    for sign in (-1,1):
        p=shape(.5+sign*.244,.112)
        n=V((.97*sign,-.12,.27)).normalized()
        parts.append(pin(p+n*.0021,n,.0106))
    return piece('K_Hood',parts,['Wine','WineDark','Brass','Thread'],rig,hood_weight)

def shoulder(rig):
    def point(a,t,extra=0.):
        c,s=cos(a),sin(a); side=abs(s)
        back=ss(-.1,-.95,c)
        spread=(1-(1-t)**1.91)
        fold=(.008*cos(9*a-1.9*t)+.004*sin(15*a-.4*t)+.004*sin(6*a+1.6*t))*(.5+.5*t)
        w=.106+.133*spread+fold
        y=.031-c*(.110+(.064+.006*back)*t+fold+extra)
        z=(1.493-.090*t-.069*side**3.2*t-.014*back*t+
           .040*side**2*sin(pi*t)+.012*fold/.016*t)
        z+=.011*sin(4*a-.4)*t+.007*s*t
        return V((w*s-.002*t,y,z))
    rows=[]
    for t in [0.,.10,.24,.4,.55,.69,.82,.92,.97,1.]:
        cut=.14+.27*t
        rows.append([point(lerp(cut,tau-cut,u),t) for u in sample(49)])
    edge=[r[0] for r in rows]+rows[-1][1:]+[r[-1] for r in reversed(rows[:-1])]
    lip=[p+V((-.005*copysign(1,p.x),(.031-p.y)*.022,.0045)) for p in rows[-1]]
    parts=[patch(rows,'yoke',True),slot(C.loft([rows[-1],lip]),1),meshpart(edge,.00225,2,4)]
    piece('K_Mantle',parts,['Wine','WineDark','Brass'],rig,kg_mantle.weights)
    # Scalloped bias-cut bib crossing the two fronts. An overlap under the
    # clasps, not an oversized floating rectangular flap.
    rows=[]
    for j in sample(8):
        row=[]
        for u in sample(23):
            t=lerp(.01,.91+.14*sin(pi*u)-.29*u**2,j)
            a=lerp(-.77-.006*t,.60+.052*t,u)
            p=point(a,t,.008+.001*sin(pi*u))
            p.z+=.011*sin(2*pi*u+.32)*j+.006*(1-j)
            row.append(p)
        rows.append(row)
    edge=[r[0] for r in rows]+rows[-1][1:]+[r[-1] for r in reversed(rows[:-1])]
    parts=[patch(rows,'lap',True),meshpart(edge,.0023,2,4)]
    piece('K_MantleLap',parts,['Wine','WineDark','Brass'],rig,kg_mantle.weights)
    collar=[]
    for z,w,d in [(1.455,.088,.106),(1.49,.078,.097),(1.512,.074,.093),
                  (1.527,.077,.095),(1.536,.078,.095)]:
        collar.append([V((w*sin(a),.025-d*cos(a),z-.008*cos(a)+.006*sin(a+.35)))
                       for a in [t*tau for t in sample(29)]])
    parts=[slot(C.loft(collar),3),meshpart(collar[-1],.00205,4)]
    for h in (1,2):
        parts.append(meshpart(collar[h],.00125,5))
    # Stacked roll collar. Broad lip undercuts create a readable deep valley
    # even at the isometric scale. The fabric also covers the nape seam.
    profile=[(1.463,.124,.122),(1.475,.142,.144),(1.484,.147,.147),
             (1.492,.143,.137),(1.496,.133,.124),(1.503,.144,.137),
             (1.511,.149,.143),(1.522,.148,.135),(1.528,.135,.127),
             (1.517,.123,.114),(1.522,.120,.114),(1.536,.126,.119),
             (1.545,.119,.114),(1.536,.093,.089)]
    scarf=[]
    for j,(z,w,d) in enumerate(profile):
        row=[]
        for u in sample(35):
            a=u*tau-pi
            s,c=sin(a),cos(a)
            dip=.023*max(c,0)**2
            gather=.007*cos(a*6+j*.38)+.003*cos(a*10-j*.5)
            row.append(V(((w+gather)*s,.030-(d+gather+.012)*c,
                          z-dip+.011*sin(2*a+.25*j)+.006*s)))
        scarf.append(row)
    parts.append(patch(scarf,'fold'))
    for j in (2,6,12):
        parts.append(meshpart(scarf[j],.00175,1 if j!=12 else 6,4))
    # Each fastening is sampled against the actual curved cloth below it.
    # Using the same local weight formula keeps the pins seated during motion.
    front=C.Rig(rig.arm,objs['K_MantleLap'])
    rear=C.Rig(rig.arm,objs['K_Mantle'])
    def anchor(x,z):
        p,n=front.ray(V((x,-.4,z)),V((0,1,0)))
        return p
    spine=[]
    for i in range(-8,9):
        t=i/8.
        p=anchor(.060*t,1.441+.007*t*t+.002*t)
        spine.append(p+V((0,-.0065,0)))
    parts+=[meshpart(spine,.0048,4),meshpart([p+V((0,-.004,.001))for p in spine],.00135,2)]
    for sign in (-1,1):
        p=spine[-1 if sign>0 else 0]+V((0,-.0045,0))
        n=V((sign*.35,-.90,.39))
        parts.append(pin(p,n,.0157))
    parts.append(pin(spine[8]+V((0,-.005,0)),(0,-1,.30),.0098))
    p,n=rear.ray(V((.002,.5,1.432)),V((0,-1,0)))
    parts.append(pin(p+V((0,.0031,0)),n,.014))
    piece('K_Collar',parts,['Wine','WineDark','Brass','Ivory','Leather','LinenEdge','Thread'],rig,kg_mantle.weights)

def cape(rig):
    # Raked silhouette, wide lower third, deep edge returns. The crest is
    # embroidered into the actual upper-back UVs so it follows every fold.
    def point(u,t):
        z=lerp(1.473,.352,t)
        half=.128+.218*t**.78
        taper=ss(0,.35,t)
        spread=u+.068*t*(1-u*u)
        fold=(.68*sin(4*pi*spread+.2)+.22*sin(7*pi*spread+1.8*t)+.20*sin(10*pi*spread))
        drift=-.032*t*t+.010*sin(1.65*pi*t)
        hem=ss(.5,1,t)
        y=.164+.170*t**1.02+(.024+.048*t)*fold-.085*u*u*taper+.026*sin(pi*t)
        y=lerp(.169-.024*u*u,y,ss(0.,.17,t))
        z+=hem*(.094*abs(u)**1.79+.025*fold-.024*u+.019*cos(6.2*u))
        return V((u*half*(1+.028*fold)+drift,y,z))
    rows=[[point(2*u-1,t) for u in sample(37)] for t in sample(22)]
    edge=[r[0]for r in rows]+rows[-1][1:]+[r[-1]for r in reversed(rows[:-1])]
    # Fine edge reveal; avoid duplicating the entire cape just to show a dark lining.
    parts=[patch(rows,'train'),meshpart(edge,.0020,1,3)]
    inner=[[p+V((-.005*p.x,-.003,.002)) for p in grid] for grid in rows]
    parts.append(slot(C.loft(inner,flip=True,uv_scale=(2.,3.)),1))
    chain=[(.98,'pelvis'),(1.10,'spine_01'),(1.22,'spine_02'),(1.36,'spine_03')]
    piece('K_Cape',parts,['Wine','WineDark'],rig,lambda p:C.blend_chain(p.z,chain))

def bob(rig):
    from kg_hair import cap
    parts=[cap(rig,cols=30,rows=9)]
    # Hand-placed cubic sections: thick root, curved central ridge and a
    # very fine tip. Normal changes as the side locks turn around the temple.
    def lock(ctrl,w,tilt,tip=.035,n=9,offset=0.):
        a,b,c,d=[V(p)*.001 for p in ctrl]
        def at(t):return (1-t)**3*a+3*t*(1-t)**2*b+3*(1-t)*t*t*c+t**3*d
        rows=[]
        for t in sample(n):
            p=at(t)
            axis=(at(t+.005)-at(t-.005)).normalized()
            normal=V((sin(tilt),-cos(tilt),.68*(1-t))).normalized()
            across=axis.cross(normal).normalized()
            width=.0005*w*(.86+.14*sin(t*pi))*(1-(1-tip)*t**1.92)
            p+=normal*offset
            rows.append([p-across*width,p+normal*(width*.34),p+across*width])
        parts.append(C.loft(rows))
    locks=[
       ([(-20,-37,1767),(-52,-75,1749),(-81,-79,1695),(-62,-74,1646)],36,-.76),
       ([(-12,-52,1769),(-53,-92,1740),(-60,-85,1699),(-45,-88,1667)],35,-.46),
       ([(-15,-50,1768),(-50,-95,1732),(-41,-96,1680),(-20,-94,1668)],33,-.25),
       ([(-7,-48,1772),(-25,-94,1734),(-21,-107,1702),(-4,-100,1677)],38,-.05),
       ([(1,-49,1771),(-6,-100,1735),(8,-109,1693),(15,-94,1668)],32,.10),
       ([(6,-46,1768),(38,-91,1735),(40,-97,1692),(33,-89,1672)],32,.35),
       ([(17,-42,1764),(57,-80,1731),(56,-94,1699),(48,-82,1668)],27,.42),
       ([(24,-39,1761),(73,-71,1732),(87,-74,1679),(64,-70,1632)],37,.83),
       ([(-3,-44,1773),(14,-96,1733),(20,-112,1711),(2,-104,1679)],17,.1),
       ([(-22,-46,1767),(-59,-80,1739),(-59,-84,1692),(-54,-86,1679)],16,-.58)]
    for j,(curve,w,a) in enumerate(locks):
        lock(curve,w,a)
        if j<8:
            after=[(x-2+j*.5,y-1,z+2-i*4)for i,(x,y,z)in enumerate(curve)]
            lock(after,8,a,offset=.003)
    for s in (-1,1):
        for j,(k,y,z) in enumerate([(68,-61,1608),(75,-53,1577),(67,-34,1546),
                         (83,-24,1562),(68,-1,1529),(93,12,1556),(77,29,1541)]):
            curve=[(39*s,-37+j*9,1754-j*4),
                   ((83+1*j)*s,-79+j*13,1713-j*3),
                   ((87+cos(j)*5)*s,-67+j*14,1617-j*9),
                   (k*s,y,z+s*(j%3)*4)]
            lock(curve,33+j*1.4,s*(.92+j*.16),.026,n=10)
            if j%2==1:lock([(x+4*s,yy-11,zz-4)for x,yy,zz in curve],11,s*1.18)
    piece('K_Hair',parts,['Hair'],rig,lambda p:{'Head':1.})

def face():
    body=objs['Superhero_Female']
    # Re-fair the faceted cheeks and alar bridge; protect eyelid and mouth seams.
    bm=bmesh.new();bm.from_mesh(body.data)
    def protect(v):
        x,y,z=v.co
        return (v.is_boundary or y>-.044 or z<1.535 or z>1.709 or abs(x)>.073 or
                (1.641<z<1.672 and abs(x)>.015) or (1.56<z<1.598 and abs(x)<.028))
    C.smooth_verts(bm,3,.35,protect)
    bm.to_mesh(body.data);bm.free()
    for v in body.data.vertices:
        p=v.co;x,y,z=abs(p.x),p.y,p.z
        if z<1.526 or y>-.020:continue
        fade=ss(-.020,-.055,y)
        def spot(cx,cz,rx,rz):
            return exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)*fade
        mouth=spot(.0,1.578,.026,.013)
        alar=spot(.008,1.613,.014,.012)
        nose=spot(.0,1.621,.017,.027)
        chin=spot(.0,1.55,.030,.019)
        cheek=spot(.044,1.612,.029,.026)
        p.y+=(.0069*nose+.0007*alar-.0046*mouth-.0019*chin-.0031*cheek)
        p.x*=1-.084*alar-.042*mouth-.05*spot(.047,1.570,.038,.027)
        p.z+=.0010*nose-.0021*spot(.024,1.581,.010,.009)
        p.z+=.0010*spot(.0,1.585,.017,.004)-.00075*spot(.0,1.574,.021,.004)
    body.data.update()
    with bpy.context.temp_override(object=body,active_object=body):
        if body.data.has_custom_normals:
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for f in body.data.polygons:f.use_smooth=True
    body.data.update()
    # Sculpt the upper edge to a relaxed asymmetric arch. The other islands
    # on this object are eyelashes and must keep their orbital profile.
    brow=objs['Eyebrows']
    for v in brow.data.vertices:
        p=v.co;x=abs(p.x)
        if p.z>1.6666:
            frame=1.673+.007*ss(.011,.045,x)-.006*ss(.044,.061,x)
            p.z=frame+(p.z-frame)*.58+.0026*ss(.038,.022,x)
            p.y-=.0009+.0014*ss(.047,.06,x)
    brow.data.update()

def fit():
    # Common deformations align all nested layers on the same axial sections;
    # skeleton, joint space and skinning of original surfaces stay untouched.
    for ob in list(bpy.context.scene.objects):
        if ob.type!='MESH' or ob.name in ('Icosphere','Eyes','K_Mantle','K_Cape','K_Hood',
                                          'K_MantleLap','K_Collar','K_Hair','Eyebrows'):continue
        for v in ob.data.vertices:
            p=v.co;x,y,z=abs(p.x),p.y,p.z
            sign=copysign(1,p.x)
            if 1.26<z<1.535 and x>.22:
                t=ss(.22,.38,x)*ss(.68,.58,x)
                k=(.115+.132*ss(.408,.595,x))*t
                cy=.0588-.0072*max(0,(x-.392)/.249)
                p.z-=(z-1.418)*k
                p.y-=(y-cy)*k
            if z<1.29:
                a=ss(.355,.51,z)*ss(1.10,.97,z)
                waist=ss(.93,1.115,z)*ss(1.31,1.16,z)
                thigh=ss(.40,.595,z)*ss(.975,.839,z)
                calf=ss(.01,.16,z)*ss(.57,.42,z)
                p.x*=(1-.058*a-.047*waist)
                p.x-=sign*(x-.1114)*(.153*thigh+.173*calf+.106*ss(.12,.052,z))
                p.y-=(y-.041)*(.061*a+.065*thigh+.124*calf)
            # Allow the fitted cuirass to continue into the belt with a small
            # taper. Remove the pointed side facets on the old breast panel.
            if 1.14<z<1.433 and x<.18:
                p.x*=(1-.055*ss(1.14,1.29,z)*ss(1.435,1.36,z))
                p.y+=.005*ss(-.06,-.12,y)*ss(1.23,1.33,z)*ss(1.427,1.372,z)
        ob.data.update()
    # Allow just one millimetre of ease on the moving front panel. A
    # larger static offset dug into the raised thigh in Crouch and Sit.
    # Retain the established tunic anchors and use a dark lower hem.
    for v in objs["K_TunicPanels"].data.vertices:
        p=v.co
        if p.y<0:
            p.y-=.001*ss(.0,-.05,p.y)*ss(1.127,1.049,p.z)
    objs["K_TunicPanels"].data.materials[1]=bpy.data.materials["K_Leather"]
    objs["K_TunicPanels"].data.update()
    # Remove side-only V2 buckle islands: the new front-turned buckles
    # below replace them instead of doubling the hardware.
    boots=objs["K_Boots"]
    bm=bmesh.new();bm.from_mesh(boots.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==2],context="FACES")
    bm.to_mesh(boots.data);bm.free();boots.data.update()
    # Hang the case on the thigh harness as in the model sheet, keeping the
    # upper suspension loops linked to the waist. Avoid rigid pelvis clipping.
    pouch=objs['K_Pouch']
    for v in pouch.data.vertices:
        v.co.x-=.009;v.co.y+=.004
        v.co.z-=.060*ss(1.087,1.015,v.co.z)
        # Sweep the bag just aft of the arm swing. Taper to the original
        # loop anchors at the belt; the free mass rides the upper thigh.
        v.co.y+=.047*ss(1.088,1.005,v.co.z)
    def suspend(p):
        k=ss(1.083,.967,p.z)
        return {'thigh_r':k*.91,'pelvis':1-k*.91}
    C.formula_weights(pouch,suspend)
    pouch.data.update()

def detail(rig):
    # Hand-basted angular seam on the actual fitted bodice shell, brass studs,
    # and leather welt on both boot fronts. Transfer barycentric skin weights.
    shell=C.Rig(rig.arm,objs['K_Tailoring'])
    parts=[]
    def chest(x,z):
        p,n=shell.ray(V((x,-.5,z)),V((0,1,0)))
        if p is None:raise ValueError((x,z))
        return p+V((0,-.003,0))
    path=[]
    for sx,dx,z0,z1 in [(-.094,.09,1.391,1.235),(.0,.089,1.307,1.381)]:
        line=[chest(lerp(sx,dx,t),lerp(z0,z1,t)+.007*sin(t*pi)) for t in sample(19)]
        parts.append(meshpart(line,.00184,0,3))
    for s in (-1,1):
        line=[chest(s*(.066+.012*sin(7*t)),lerp(1.141,1.386,t)) for t in sample(19)]
        parts.append(meshpart(line,.00116,1,3))
    for z in (1.28,1.30,1.32,1.34,1.36):
        p=chest(0,z)
        stud=bmesh.new()
        bmesh.ops.create_cone(stud,cap_ends=True,segments=6,radius1=.0031,radius2=.0024,
                              depth=.0033,matrix=Matrix.Translation(p)@Matrix.Rotation(pi/2,4,'X'))
        parts.append(slot(stud,0))
    piece('K_Filigree',parts,['Brass','Leather'],rig,shell.surface_weights)
    boot=C.Rig(rig.arm,objs['K_Boots'])
    trim=[]
    for s in (-1,1):
        for fx in (-1,1):
            line=[]
            for t in sample(13):
                z=lerp(.165,.479,t)
                p,n=boot.ray(V((s*.1114+fx*(.020+.011*t),-.2,z)),V((0,1,0)))
                if p is not None:line.append(p+V((0,-.0021,0)))
            trim.append(meshpart(line,.0014,1,3))
        for z in (.180,.440):
            ring=[]
            for j in range(20):
                v=V((sin(j*tau/20),-cos(j*tau/20),0))
                p,n=boot.ray(V((s*.1114,.054,z))+v*.145,-v,.15)
                if p is not None:ring.append(p+.002*v)
            trim.append(meshpart(ring,.0020,1,3,True))
            p=ring[2 if s>0 else -2]
            n=V((s*.58,-.81,0));across=V((.81,s*.58,0))
            p+=n*.003+V((0,0,.009))
            edge=[p+across*x+V((0,0,h))for x,h in [(-.013,-.011),(.013,-.011),(.015,-.008),
                 (.015,.008),(.013,.011),(-.013,.011),(-.015,.008),(-.015,-.008)]]
            trim.append(meshpart(edge,.0022,0,4,True))
    piece('K_BootWelts',trim,['Brass','Leather'],rig,boot.surface_weights)

def model(arm):
    face();fit()
    proxy=objs['_ProxyBody']
    rig=C.Rig(arm,proxy)
    hood(rig);shoulder(rig);cape(rig);bob(rig);detail(rig)
    # Reallocate polygons from dense invisible trim undersides, avoiding
    # decimation of the face, moving tunic, hands and underlying body.
    ratios={'K_Cape':.745,'K_Boots':.84,'K_Collar':.715,'K_Wraps':.82,
            'K_Mantle':.83,'K_TrouserDetail':.88,'K_LeatherRig':.76,
            'K_Belt':.84,'K_BootWelts':.82,'K_Hood':.91}
    for name,ratio in ratios.items():
        ob=objs[name];C.decimate(ob,ratio)
        names={g.index:g.name for g in ob.vertex_groups}
        weights=[{names[g.group]:g.weight for g in v.groups} for v in ob.data.vertices]
        C.write_weights(ob,weights)
    bpy.context.view_layer.update()
