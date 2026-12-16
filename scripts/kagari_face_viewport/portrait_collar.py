"""Kagari R5 portrait framing. Invoke in the live Astra_v4 Blender scene via MCP."""
import bpy
import bmesh
import math
from pathlib import Path
import numpy as np
from mathutils import Vector

ns = bpy.app.driver_namespace
BASE_PATH = Path(bpy.data.filepath).parent

def smooth(a, b, v):
    x = max(0., min(1., (v-a)/(b-a)))
    return x*x*(3-2*x)

def surface(name, color, rough=.87, metal=0., image=None):
    mat=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=tuple(color)+(1.,)
    tree=mat.node_tree
    p=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=tuple(color)+(1.,)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if image is not None:
        node=tree.nodes.get('R5 weave') or tree.nodes.new('ShaderNodeTexImage')
        node.name='R5 weave'
        node.image=image
        tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
    return mat

def generated_texture(name, rgb):
    size=rgb.shape[0]
    assert rgb.shape==(size,size,3)
    im=bpy.data.images.get(name) or bpy.data.images.new(name,width=size,height=size,alpha=True)
    out=np.concatenate((np.clip(rgb,0,1),np.ones((size,size,1))),axis=-1).astype(np.float32)
    im.pixels.foreach_set(out[::-1].ravel())
    im.update()
    im.filepath_raw=str(BASE_PATH/(name+'.png'))
    im.file_format='PNG'
    im.save()
    im.pack()
    return im

def textiles():
    n=512
    yy,xx=np.mgrid[:n,:n]
    u=xx/n; v=yy/n
    rng=np.random.default_rng(1701)
    ysmall=np.sin(2*math.pi*(yy/4.18+.09*np.sin(xx*.022)))
    xsmall=np.sin(2*math.pi*(xx/3.4+.24*np.sin(yy*.014)))
    grain = (.10*xsmall + .088*ysmall + .068*np.sin((xx+yy)*1.039)
             + .055*rng.normal(size=yy.shape) + .028*np.sin(xx*.100+yy*.048))
    weave = 1 + grain
    zone = np.exp(-((u-.5)/.021)**2)
    seam = np.exp(-((u-.5)/.005)**2)
    stitch = (np.cos(yy*.54)>.12)*np.exp(-((np.abs(u-.5)-.009)/.0027)**2)
    rib = (.06*np.sin((v+.025*np.cos(10*math.pi*u))*2*math.pi*6.2)
           + .04*np.sin(2*math.pi*(v*10.3+u*3.61)))
    trim = np.exp(-((v-.061)/.012)**2)*.23+np.exp(-((v-.047)/.008)**2)*(-.26)
    lfold=.65+.42*np.sin(np.pi*(.21+.78*v)) + rib - .20*zone - .32*seam + .34*stitch + trim
    collar=generated_texture('Kagari_R5_CollarWoven',np.array([.40,.326,.27])*weave[...,None]*lfold[...,None])
    wine_rgb=np.array([.38,.101,.119]); wine_map=generated_texture('Kagari_R5_MantleWine',wine_rgb*(weave+.04*np.sin(54*u+42*v))[...,None])
    rim=generated_texture('Kagari_R5_Roll',wine_rgb*.82*(weave+.18*np.sin(2*np.pi*v))[...,None])
    leather = .9+.15*rng.normal(size=yy.shape)+.09*np.sin(62*u+8*v)
    leather += .26*(np.cos(2*math.pi*21*u)>.0)*(np.exp(-((v-.18)/.018)**2)+np.exp(-((v-.82)/.018)**2))
    leather*=1-.5*(np.exp(-((v-.025)/.030)**2)+np.exp(-((v-.975)/.030)**2))
    strap=generated_texture('Kagari_R5_ClaspLeather',np.array([.30,.199,.137])*leather[...,None])
    return [
      surface('KGR_R5_MantleWine',(.10,.012,.014),image=wine_map),
      surface('KGR_R5_MantleRoll',(.075,.009,.013),image=rim),
      surface('KGR_R5_TaupeLinen',(.12,.085,.065),.89,image=collar),
      surface('KGR_R5_ClaspLeather',(.08,.042,.025),.79,image=strap),
      surface('KGR_R5_Bronze',(.31,.157,.061),.48,.65),
      surface('KGR_R5_BronzeOxide',(.166,.081,.033),.66,.61),
      surface('KGR_R5_Etching',(.20,.109,.044),.59,.62)
    ]

def collar():
    ob=bpy.data.objects['K_Collar']
    if 'portrait_collar' not in ns:
        ns['portrait_collar']=ob.data.copy()
    src=ns['portrait_collar']
    me=src.copy()
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    mat=textiles()
    ids=[len(me.materials)+i for i in range(len(mat))]
    for m in mat: me.materials.append(m)
    uv=bm.loops.layers.uv.active
    weights=bm.verts.layers.deform.verify()
    g_neck=ob.vertex_groups['neck_01'].index; g_spine=ob.vertex_groups['spine_03'].index
    # Keep the original shoulder silhouette, two folded outer bands and skin field.
    # Remove only the old isolated fasteners and stiff pale tube.
    rem=[v for v in bm.verts if v.index>=941]
    bmesh.ops.delete(bm, geom=rem, context='VERTS')
    for face in bm.faces:
        face.material_index=ids[0 if face.material_index==0 else 1]
        face.smooth=True
    for b in bm.verts:
        x,y,z=tuple(a*1000 for a in b.co)
        front=1-smooth(-65,18,y)
        center=1-smooth(43,118,abs(x))
        # Break up the straight front edge and round the wide rows around neck.
        near=front*center*smooth(1440,1510,z)
        y+=near*(5.3*math.cos(z*.112+abs(x)*.046)-4.3)
        z-=near*(5.0+4.8*math.cos(x*.053))
        b.co=Vector((x,y,z))*.001
    def add(p, neck):
        v=bm.verts.new(tuple(c*.001 for c in p))
        neck=max(0.,min(.64,neck))
        v[weights][g_spine]=1-neck
        if neck>1e-5: v[weights][g_neck]=neck
        return v
    def face(points, uvlist, mat_i):
        f=bm.faces.new(points); f.smooth=True; f.material_index=ids[mat_i]
        for l, coords in zip(f.loops,uvlist): l[uv].uv=coords
    # High, narrow turtleneck with a rolled hem and irregular folds in 3-D.
    rr=[(0.,69.,74.,26.,1460),(0.20,65.,70.,25.,1479),
        (.37,64.,65.,25.,1492),(.54,60.,62.,28.,1501),
        (.70,58.,61.,29.,1514),(.84,57.,60.,29.,1525),
        (.94,57.,61.,29.,1533),(1.,58.,62.,29.,1536),
        (1.012,56.,61.,30.,1538), (1.008,54.,56.,31.,1536),
        (.985,54.,55.,31.,1531)]
    N=72
    rows=[]
    for t,r,q,center,z in rr:
        row=[]
        for i in range(N):
            ang=math.pi*(2*i/N-1.); c=math.cos(ang); s=math.sin(ang)
            wav=(.5*math.sin(8*ang+21*t)+.45*math.sin(3*ang+8*t))
            ring=smooth(.13,.84,t)*max(0.,math.sin(math.pi*.98*t))
            side=smooth(0.,1.,abs(s))
            x=(r+ring*wav*5.5)*s
            y=center-(q+ring*wav*6.5)*c
            z0=z+side*4.8*smooth(.5,1.,t)-1.8*c
            y-=.90*math.exp(-(ang/.047)**2)*smooth(.10,.48,t)
            row.append(add((x,y,z0),smooth(1455,1540,z0)*.64))
        rows.append(row)
    for j in range(len(rows)-1):
        for i in range(N):
            k=(i+1)%N
            v0,v1=map(lambda j: min(1.,.08+.88*rr[j][0]),(j,j+1))
            face([rows[j][i],rows[j][k],rows[j+1][k],rows[j+1][i]],
                 [(i/N,v0),((i+1)/N,v0),((i+1)/N,v1),(i/N,v1)],2)
    # The front clasp is a single curved leather tab, weighted to chest.
    strip=[]
    N=33
    for i in range(N):
        t=i/(N-1); x=118*(t-.5)
        z=1440+5.2*((t-.5)*2)**2
        y=-141+.0053*x*x
        row=[add((x,y+d,z+e),0.) for d,e in ((1.,-8.),(-1.85,-6.8),(-2.1,6.0),(1.6,7.7))]
        strip.append(row)
    for i in range(N-1):
        for j in range(4):
            k=(j+1)%4
            face([strip[i][j],strip[i+1][j],strip[i+1][k],strip[i][k]],
                 [(i/(N-1),j/4),((i+1)/(N-1),j/4),((i+1)/(N-1),(j+1)/4),(i/(N-1),(j+1)/4)],3)

    def hardware(cx,cy,cz,R, tilt, rivet=False):
        # Lathed bronze, raised rim, aged inner dish and radial relief.
        center=Vector((cx,cy,cz)); a=Vector((math.cos(tilt),math.sin(tilt),-.045))
        b=Vector((.021,0.,1.)); n=a.cross(b)
        layers=[(1.0,-.7),(1.04,.65),(1.,1.9),(.92,2.5),(.82,1.1),(.31,1.8),(.04,2.5)] if not rivet else [(1.,0),(1.,.8),(.78,1.2),(.06,1.6)]
        def coord(x,z,d):return center+a*x+b*z+n*d
        N=32
        hoops=[[add(coord(R*r*math.cos(2*math.pi*i/N),R*r*math.sin(2*math.pi*i/N),d),0.) for i in range(N)] for r,d in layers]
        for j in range(len(hoops)-1):
            for i in range(N):
                k=(i+1)%N
                face([hoops[j][i],hoops[j][k],hoops[j+1][k],hoops[j+1][i]],
                     [(0,0),(1,0),(1,1),(0,1)],4 if j<4 else 5)
        if rivet:return
        for i in range(8):
            q=math.pi*i/4+.12
            pts=[]
            for r,c,d in ((2.2,q-.19,2.43),(R*.76,q,1.45),(2.2,q+.19,2.43),(.9,q,2.81)):
                pts.append(add(coord(r*math.cos(c),r*math.sin(c),d),0.))
            face(pts,[(0,0),(0,1),(1,1),(1,0)],6)
    for s in (-1,1):
        hardware(s*51,-135,1444,13.,.26*s)
        hardware(s*24,-143,1441,2.6,.12*s,True)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me); bm.free()
    if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
    ob.data=me; ob.data.name='Kagari_R5_PortraitCollar'
    me.update()
    print('Kagari upper collar, leather closure and double brooch:',len(me.vertices),len(me.polygons))

def hood_finish():
    ob=bpy.data.objects['K_Hood']
    if 'portrait_hood' not in ns: ns['portrait_hood']=ob.data.copy()
    src=ns['portrait_hood']
    for a,b in zip(src.vertices,ob.data.vertices):
        x,y,z=tuple(c*1000 for c in a.co); r=abs(x)
        f=smooth(1490,1540,z)*(1-smooth(1640,1680,z))
        # The cloth wraps IN below the cheek and folds BACK near neck.
        inward = f*smooth(44,115,r)*(.55+.45*(1-smooth(-50,50,y)))
        dy=f*(1-smooth(-76,-21,y))*(8.5+5.0*smooth(92,126,r))
        bump=math.exp(-((z-(1571+.13*y))/12.)**2)*smooth(58,108,r)*smooth(1541,1554,z)*(1-smooth(22,69,y))
        f *= smooth(1490,1508,z)
        b.co=Vector((x*(1-.113*inward)+math.copysign(3.8*bump,x),
                     y+dy,z+1.8*bump))* .001
    # Isolated hood material retains original weave and a lightly raised-looking
    # seam following the front roll's curved UV rows. The shared cape is untouched.
    outer=src.materials[0]
    original=next(n.image for n in outer.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.name.endswith('_Albedo'))
    w,h=original.size
    px=np.array(original.pixels[:],np.float32).reshape(h,w,4)[::-1,:,:3].copy()
    yy,xx=np.mgrid[:h,:w]
    u=xx/w; v=yy/h
    win=np.clip((u-.577)/.019,0,1)*np.clip((.986-u)/.019,0,1)
    win *= np.clip((v-.346)/.04,0,1)*np.clip((.786-v)/.014,0,1)
    edge=np.exp(-((v-.753)/.0052)**2)
    thread=np.exp(-((v-.737+np.sin(u*100)*.00045)/.00093)**2)*(np.cos((u-.571)*2*math.pi*114) > -.14)
    shadow=np.exp(-((v-.7357)/.00146)**2)
    comb=.055*np.sin((xx+yy)*1.44)+.066*np.sin(xx*1.30)+.072*np.sin(yy*1.17)
    f=1+win*(comb+.22*edge-.41*shadow)
    px *= np.array([.835,.63,.592])*f[...,None]
    px += (win*thread*.64)[...,None]*np.array([.48,.31,.19])
    variant=generated_texture('Kagari_R5_HoodWeave',px)
    mat=surface('KGR_R5_Oxblood',(.19,.034,.045),.91,image=variant)
    ob.data.materials[0]=mat
    ob.data.update()
    print('Kagari hood hem seated close to neck; isolated thread & weave map',variant.size[:])

collar()
hood_finish()
bpy.context.view_layer.update()
