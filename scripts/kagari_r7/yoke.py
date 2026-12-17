"""R7 split cowl, tailored shoulder yoke and stitched hood, live Blender MCP only.

Start from a stock import of exact R6 with its 65-bone armature at rest. All
coordinates below are millimetres in that authored, metric model space.
"""
import bpy
import bmesh
import numpy as np
from math import sin,cos,pi,exp,copysign,sqrt
from mathutils import Vector
from pathlib import Path

def _kagari_yoke():
    assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running, 'Use MCP in the live Blender viewport'
    V=Vector
    def smooth(a,b,v):
        t=max(0.,min(1.,(v-a)/(b-a)))
        return t*t*(3.-2.*t)
    def mix(a,b,t):return a+(b-a)*t
    def soft(x):return exp(-x*x)
    R=Path(bpy.app.tempdir)
    def cloth(label,color,n=512,kind='felt',rough=.88,metal=0.):
        name='KGR_R7_'+label
        m=bpy.data.materials.new(name);m.use_nodes=True
        p=next(a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED')
        p.inputs['Metallic'].default_value=metal
        p.inputs['Roughness'].default_value=rough
        y,x=np.mgrid[:n,:n];u=(x+.5)/n;v=(y+.5)/n
        G=np.random.default_rng(1607).normal(0,1,(n,n))
        wave=np.sin(2*pi*((x+1.3*y)/4+.3*np.cos(14*pi*v)))
        rib=np.sin((x-y)*pi*.56)*np.cos((x+2*y)*pi*.48)
        wool=1.+.146*G+.155*wave+.146*rib+.012*np.sin(6*pi*u+8*pi*v)+.023*np.sin(38*pi*u+10*pi*v)
        rgb=wool[:,:,None]*np.array(color)
        def line(d,s,level):
            nonlocal rgb
            rgb*=1.+level*np.exp(-(d/s)**2)[:,:,None]
        def thread(a,b,count,bright=(.67,.42,.235),width=.0028):
            nonlocal rgb
            phase=(a*count)%1.-.5
            stitch=np.clip((.39-np.abs(phase))/.15,0,1)*np.exp(-((b+.0015*phase)/width)**2)
            rgb+=((np.array(bright)-rgb)*stitch[:,:,None])*.86
        if kind=='hood':
            line(u-.7795,.00085,-.63);line(np.abs(u-.7795)-.0023,.0012,.25)
            line(v-.277,.0048,-.44);line(v-.269,.0033,.30);line(v-.228,.0025,.16)
            thread(u,v-.276,104,width=.00265)
            line(v-.271,.012,-.13)
            folds=np.cos(u*35*pi+v*15*pi)
            rgb*=1.+(.076*folds)[:,:,None]
        elif kind=='yoke':
            line(v-.951,.01,-.42);line(v-.96,.009,.25)
            line(v-.981,.005,-.29);thread(u,v-.93,126,width=.0070)
            for e in (.243,.757):
                line(u-e,.0018,-.35);line(u-e-.0025,.0021,.19)
            rgb*= (.75+.25*np.clip((v-.05)*2.2,0.,1.))[:,:,None]
        elif kind=='lapel':
            line(v-.926,.008,-.38);line(v-.948,.012,.24);line(v-.982,.008,-.4)
            thread(u,v-.90,44,width=.0064)
            rgb*= (.72+.28*np.clip((v-.15)*2.3,0.,1.))[:,:,None]
        elif kind=='cowl':
            # Each valley between rolls falls in occlusion; the rounded ridges
            # pick up brighter flecks of warp. Cross-fall at the centre back.
            for e in (.05,.342,.642,.938):
                line(v-e,.032,-.52);line(v-e-.081,.039,.12)
            line(u-.5,.002,-.43);line(np.abs(u-.5)-.0033,.0023,.18)
        elif kind=='binding':
            line(v-.25,.10,.22);line(v-.65,.14,-.26)
        img=bpy.data.images.new(name,width=n,height=n,alpha=False)
        pix=np.empty((n,n,4),np.float32)
        pix[:,:,:3]=np.clip(rgb,0,1)
        pix[:,:,3]=1
        img.pixels.foreach_set(pix.ravel());img.update()
        img.filepath_raw=str(R/(name+'.png'));img.file_format='PNG';img.save();img.pack()
        node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=img
        m.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
        m.diffuse_color=tuple(float(a)**2.2 for a in color)+(1.,)
        return m
    wool=cloth('WineYoke',(.356,.082,.092),512,'yoke')
    lining=cloth('YokeShadow',(.205,.051,.063),96)
    binding=cloth('OchreBinding',(.596,.365,.184),96,'binding',.63,.16)
    rolled=cloth('GatheredCowl',(.344,.078,.091),512,'cowl')
    lapel=cloth('Overfold',(.350,.081,.091),512,'lapel')
    hood=cloth('CrownHerringbone',(.380,.090,.102),768,'hood')
    brass=cloth('Pin',(.51,.326,.19),96,'binding',.44,.53)
    tarnish=cloth('PinShadow',(.30,.162,.079),96,'binding',.59,.44)
    glint=cloth('PinIncision',(.746,.52,.32),64,'binding',.5,.42)
    # Crown: retain the hair opening, loosen the cloth behind the jaw and
    # compress at the nape to kill the long straight line into the mantle.
    ob=bpy.data.objects['K_Hood']
    me=ob.data
    me.materials[0]=hood
    me.materials[2]=brass
    medals={i for f in me.polygons if f.material_index==2 for i in f.vertices}
    for v in me.vertices:
        x,y,z=v.co*1000
        side=copysign(1,x)
        if v.index in medals:
            x+=side*2.35
            # Turn the temple pin slightly toward the opening.
            y=-47+(y+47)*1.53
            x+=side*(1.5+.29*(y+47.))
            y-=3.
            z=1656+(z-1656)*1.53
        else:
            g=smooth(1481,1541,z)*(1.-smooth(1580,1645,z))
            low=g*smooth(52,111,abs(x))*(1.-smooth(-15,110,y))
            # Tip of the side fold flows around the outer jaw, not into it.
            dx=6.*soft((z-1558-.14*y)/16.)+1.8*soft((z-1534-.14*y)/11.)
            x+=side*low*(dx+7.8)-side*8.*smooth(64,115,abs(x))*(1.-smooth(1490,1550,z))
            y-=low*29.*(1.-smooth(1532,1599,z))
            rear=smooth(86,157,y)*(1.-smooth(1623,1692,z))
            zf=z+.28*abs(x)
            # Ease tension at nape as it returns into the scarf.
            y-=rear*34.*(1.-smooth(1541.,1590.,z))
            y+=rear*(8.2*soft((zf-1585)/21.)-9.*soft((zf-1556)/12.)+6.4*soft((zf-1537)/11.))
            y+=smooth(1555,1637,z)*(1.-smooth(1650,1778,z))*smooth(71,152,y)*4.1*cos(x*.123+z*.009)
        v.co=(x*.001,y*.001,z*.001)
    me.update()
    # The three-panel yoke keeps its actual two lift morph deltas. The neckline
    # sits below the folded cowl, not as two high flat panels over the throat.
    ob=bpy.data.objects['KGR_V4_Three_Panel_Mantle'];me=ob.data
    for j,m in enumerate((wool,lining,binding)):me.materials[j]=m
    for layer in list(me.color_attributes):me.color_attributes.remove(layer)
    for loop in me.uv_layers.active.data:
        loop.uv=(.003+.994*loop.uv.x/2.4,.003+.994*loop.uv.y/1.2)
    keys=me.shape_keys.key_blocks
    assert len(keys)==3
    for v in me.vertices:
        x,y,z=v.co*1000
        front=(1-smooth(-77.,11.,y))*(1.-smooth(67,174,abs(x)))
        side=smooth(118,227,abs(x))*(1.-smooth(65.,148.,abs(y)))
        back=smooth(127,225,y)*(1.-smooth(89,194,abs(x)))
        q=smooth(1450,1519,z)
        dy=front*(11.5-15.*q)
        dz=front*((1420.+.442*(z-1395.))-z)
        dz-=7.5*smooth(1440.,1519.,z)*smooth(68,101,abs(x))*(1.-smooth(120,159,abs(x)))
        dz-=side*9.5
        dz+=back*(-5.*cos(x*.036)+3.*sin(x*.066)+7.*smooth(10.,70.,abs(x)))
        # Match the short shoulder silhouette while tucking the long front
        # skirt of the mantle into the floating upper folds at the sternum.
        dz-=side*10.*(1.-smooth(1396.,1507.,z))
        dy+=side*5.*sin(x*.089+z*.029)*smooth(24.,100.,abs(y))
        dy-=front*12.*smooth(1408.,1480.,z)
        mouth=(1.-smooth(46,110,abs(x)))*(1.-smooth(-54,-1,y))
        tip=mouth*smooth(1390,1510,z)
        dz-=31.*tip
        dy+=10.*mouth
        rim=1.-smooth(1395.,1500.,z)
        dy+=back*rim*(6.*cos(.086*x)+3.*sin(.056*x+.07*z))
        dz+=back*rim*(6.*sin(x*.064+.013*z)+5.*cos(x*.042))
        dx=side*(2.*cos(y*.079)+5.*sin(y*.14+x*.07+z*.007))*rim
        dx+=side*5.*smooth(1450.,1501.,z)
        dz+=side*5.*cos(y*.064+.023*z)*rim
        d=V((copysign(19.*tip,x)+copysign(1.,x)*dx,dy,dz))*.001
        for key in keys:key.data[v.index].co+=d
        v.co=keys[0].data[v.index].co
    me.update()
    # A real overlapping cloth piece instead of an embedded triangular bib.
    def obj_builder(o,materials,replace=False):
        bm=bmesh.new()
        if not replace:bm.from_mesh(o.data)
        uv=bm.loops.layers.uv.active or bm.loops.layers.uv.new('UVMap')
        deform=bm.verts.layers.deform.verify()
        g=o.vertex_groups
        names=[g.name for g in o.vertex_groups]
        def add(x,y,z,wn=0.,ws=0.):
            b=bm.verts.new((.001*x,.001*y,.001*z))
            w=b[deform]
            if wn>1e-5:w[g['neck_01'].index]=wn
            if ws>1e-5:w[g['clavicle_l' if x>0 else 'clavicle_r'].index]=ws
            w[g['spine_03'].index]=1-wn-ws
            return b
        def face(verts,tex,k):
            f=bm.faces.new(verts);f.smooth=True;f.material_index=k
            for l,t in zip(f.loops,tex):l[uv].uv=t
        def finish():
            if replace:o.data.clear_geometry()
            if replace:
                if not o.vertex_groups:
                    for name in names:o.vertex_groups.new(name=name)
                assert [g.name for g in o.vertex_groups]==names
            o.data.materials.clear()
            for a in materials:o.data.materials.append(a)
            bm.to_mesh(o.data);bm.free()
            if 'custom_normal' in o.data.attributes:o.data.attributes.remove(o.data.attributes['custom_normal'])
            o.data.update()
            assert all(len(v.groups) and abs(sum(a.weight for a in v.groups)-1)<1e-4 for v in o.data.vertices)
            assert all(a.group<len(o.vertex_groups) for v in o.data.vertices for a in v.groups)
        return bm,add,face,finish
    lap=bpy.data.objects['K_MantleLap']
    bm,add,face,finish=obj_builder(lap,[lapel,binding],True)
    N=32
    rows=[]
    for t in (0,.11,.29,.48,.67,.83,.96,1.,1.015):
        row=[]
        for i in range(N+1):
            u=i/N
            x=mix(-77.-78.*t,43.+28.*t,u)
            z=mix(1467.+9.*(u-.68)**2-21.*u**5,1391.+7.*(2*u-1)**2+46.*u**4,t)
            y=-126.-44.*t+.0023*x*x+1.55*sin(3.*pi*u+t)
            y+=4.*smooth(1.,1.015,t)
            y+=2.*(1.-smooth(0,.42,u))
            y-=6.*(1.-smooth(.0,.41,u))
            y+=23.*(1.-smooth(0,.19,u))*(1.-t)
            z+=8.*(1.-smooth(0,.31,u))*t
            y+=5.5*smooth(.9,1.,u)
            z-=8.*(1.-smooth(0.,.29,u))*(1.-t)
            z+=-1.*smooth(.77,1.,u)*(1.-t)
            row.append(add(x,y,z,.18*(1.-min(1.,t)),.12*smooth(74,140,abs(x))))
        rows.append((row,min(1.,t)))
    for j,((r,t),(r2,t2)) in enumerate(zip(rows,rows[1:])):
        for i in range(N):
            a=i/N;b=(i+1)/N
            face([r[i],r2[i],r2[i+1],r[i+1]],[(a,t),(a,t2),(b,t2),(b,t)],0 if j<6 else 1)
    finish()
    o=bpy.data.objects['K_Collar']
    mat=list(o.data.materials)
    mat[0]=rolled;mat[1]=binding;mat[4:7]=[brass,tarnish,glint]
    bm,add,face,finish=obj_builder(o,mat)
    # Keep the R6 linen, tab, engraved disks and rivets. Replace the hidden
    # collar bands with a continuous double return over the new neckline.
    rem={v for f in bm.faces if f.material_index in (0,1) for v in f.verts}
    bmesh.ops.delete(bm,geom=list(rem),context='VERTS')
    for vert in bm.verts:
        idx=vert.link_faces[0].material_index if vert.link_faces else -1
        x,y,z=vert.co*1000.
        if idx==2:
            y-=(1.-smooth(-14.,35.,y))*(40.-25.*smooth(1480.,1537.,z))
            x*=1.+.095*(1.-smooth(1488.,1535.,z))
            z-=19.*(1.-smooth(1458.,1476.,z))
            f=(1.-smooth(-27.,20.,y))*smooth(1458.,1492.,z)
            y-=f*(10.+2.6*cos(z*.238)+.9*cos(.15*x+z*.124))
            z+=f*(2.3*cos(x*.079+z*.14)-4.*soft(x/24.))
        elif idx in (3,4,5,6):
            if abs(x)>34:
                x=copysign(47.8+(abs(x)-51.)*1.236,x)
                z=1444.+(z-1444.)*1.23
            else:x*=.949
            y+=1.36
            z=1467.+(z-1444.)*1.08
            if idx==6:y-=.83
        vert.co=(x*.001,y*.001,z*.001)
    # Upper and lower turned edges roll back into the neck. At the front the
    # three main ridges converge at the leather clasp, at back they hang in a V.
    shape=[(0.,-12.,6.),(.02,-3.,0.),(.05,1.,.4),(.09,6.,2.),(.15,11.,5.),(.212,10.,9.),(.284,4.,13.),(.342,-6.,14.),(.375,3.,15.),(.435,9.,18.),(.496,11.,22.),(.55,7.,25.),(.6,1.,27.),(.642,-5.,27.),(.68,2.,28.),(.745,8.,31.),(.815,9.,35.),(.868,6.,38.),(.938,-1.,40.),(.98,-6.,39.),(1.,-13.,35.)]
    N=52;rows=[]
    for t,bump,h in shape:
        row=[]
        for i in range(N+1):
            u=i/N
            a=mix(.313+.234*t,2*pi-.313-.234*t,u)
            s,c=sin(a),cos(a);b=abs(s)
            front=smooth(.43,.95,c)
            rear=smooth(-.46,-1.,c)
            cradle=soft((u-.5)/.122)
            end=(1.-smooth(0.,.088,min(u,1-u)))
            wave=2.3*sin(5.*a+t*1.4)+1.4*cos(9.*a-2.5*t)
            rad=bump*(.74-.51*end)+wave-1.*cos(6.*a-2.*t)
            x=s*(142.-37.*t+rad)
            y=23.-c*(168.-46.*t+rad+rear*(29.-7.*t)-front*(2.+8.*t))
            z=1477.+h*1.87-35.*front-11.*rear-31.*cradle*(1.-t)
            z+=4.*sin(a*2.+t*6.)+1.8*sin(a*8.-t*3.)-4.*cos(a*3.-2.*t)
            z+=rear*(24.*smooth(.12,.91,t)-2.+5.*cos(6.2*a+t))
            # Back view: shift the roll ridges and tuck them in a shallow
            # chevron around the centre seam, rather than concentric rings.
            z+=rear*(11.-26.*soft((u-.498-.006*sin(t*7.))/.041))
            y+=rear*(5.*sin(8.*a+t*8.)+5.*cos(12.*a-5.*t))
            x+=rear*3.*sin(2.*a-4.*t)
            x+=rear*s*17.*(1.-t)
            z+=rear*(10.-6.*(1.-t)*soft((u-.5)/.07))
            z+=3.8*sin(5.*a+4.*t+2.)*b
            z=mix(z,1458.+49.*t,end*.82)
            x=mix(x,copysign(41.+17.*t,s),end*.84)
            y=mix(y,-132.+87.*t,end*.92)
            y-=7.*front*(1.-end)
            x-=copysign((2.+7.*t)*end,s)
            y+=9.*min(1.,(t+.31))*end**8
            y-=7.*soft((t-.14)/.12)*front*end
            z-=3.*soft((t-.25)/.22)*front
            z+=3.*end*cos(t*6.)
            z-=4.*front*(1.-t)
            row.append(add(x,y,z,.52*smooth(1463,1551,z),.12*b*b))
        rows.append((row,t))
    for j,((r,t),(r2,t2)) in enumerate(zip(rows,rows[1:])):
        for i in range(N):
            u=i/N;v=(i+1)/N
            face([r[i],r[i+1],r2[i+1],r2[i]],[(u,t),(v,t),(v,t2),(u,t2)],0)
    # Felt underfold, rolled over the junction of the yoke and cravat.
    # A folded return behind the pin anchors its flange in profile.
    rim=[]
    for t in (0.,.12,.42,.71,.87,1.):
        row=[]
        for i in range(39):
            u=i/38
            x=(u-.5)*(143.+89.*t)
            z=mix(1472.-10.*abs(u-.5)+27.*(2*u-1)**4,
                  1414.+8.*(2*u-1)**2+4.*sin(4.2*u),t)
            y=mix(-113.+.0025*x*x,-132.+.00225*x*x,t)
            y+=12.*(1.-smooth(.0,.12,t))+25.*smooth(.70,1.,t)
            y+=34.*smooth(.48,1.,abs(2*u-1))
            y-=4.*cos(u*14.+t*3.)
            row.append(add(x,y,z,.046*(1.-t),.08*smooth(77,127,abs(x))))
        rim.append((row,t))
    for (r,t),(r2,t2) in zip(rim,rim[1:]):
        for i in range(len(r)-1):
            u=i/(len(r)-1);v=(i+1)/(len(r)-1)
            face([r[i],r2[i],r2[i+1],r[i+1]],[(u,.2+t*.12),(u,.2+t2*.12),(v,.2+t2*.12),(v,.2+t*.12)],0)
    # Stout backing behind both oval pin flanges, and leather crossbar
    # below the front strap. These are attached to the same chest bone.
    back=[]
    for t in (0.,.16,.58,.82,1.):
        row=[]
        for i in range(23):
            u=i/22
            x=120.*(u-.5)
            y=-137.+.0036*x*x+24.*t
            z=1460.+5.*(2*u-1)**2-3.*t
            row.append(add(x,y,z))
        back.append(row)
    for j,(r,r2) in enumerate(zip(back,back[1:])):
        for i in range(22):
            face([r[i],r[i+1],r2[i+1],r2[i]],
                 [(i/22,j/4),((i+1)/22,j/4),((i+1)/22,(j+1)/4),(i/22,(j+1)/4)],3)
    for sign in (-1.,1.):
        wraps=[]
        for r,depth in ((15.3,0.),(14.8,1.8),(13.,5.),(10.,9.),(9.,16.)):
            circle=[]
            for i in range(22):
                c=cos(2*pi*i/22);t=sin(2*pi*i/22)
                x=sign*47.8+r*c
                y=-130.2+depth+.274*r*c*sign
                circle.append(add(x,y,1467.+r*t))
            wraps.append(circle)
        for j,(r,r2) in enumerate(zip(wraps,wraps[1:])):
            for i in range(22):
                k=(i+1)%22
                face([r[i],r2[i],r2[k],r[k]],[(0,0),(1,0),(1,1),(0,1)],5 if j==0 else 3)
    # A tab tucks under the lowest rear roll. Weight follows the thoracic
    # socket, with its lower holes fixed to the short saddle rather than cape.
    tab=[]
    for y,z in ((206.,1450.),(215.,1437.),(224.,1415.),(238.,1396.),(248.,1378.),(249.,1375.)):
        tab.append([add(x,y,z) for x in (-10.,10.)])
    for i,(r,r2) in enumerate(zip(tab,tab[1:])):
        face([r[0],r[1],r2[1],r2[0]],[(0.,i/5),(1.,i/5),(1.,(i+1)/5),(0.,(i+1)/5)],3)
    def brooch(y,z,r):
        hoops=[]
        for ra,d in ((.98,0.),(1.,2.4),(.88,3.0),(.72,2.3),(.13,4.2)):
            hoops.append([add(r*ra*cos(2*pi*i/24),y+d-.53*r*ra*sin(2*pi*i/24),z+r*ra*sin(2*pi*i/24)) for i in range(24)])
        for j,(rr,ss) in enumerate(zip(hoops,hoops[1:])):
            for i in range(24):
                k=(i+1)%24
                face([rr[i],ss[i],ss[k],rr[k]],[(0,0),(1,0),(1,1),(0,1)],4 if j<3 else 5)
        if r>4:
            for i in range(6):
                p=i*pi/3
                pts=[add(ra*cos(t),y+d-.53*ra*sin(t),z+ra*sin(t)) for ra,t,d in ((1.1,p-.26,4.8),(r*.68,p,3.4),(1.1,p+.26,4.8))]
                face(pts[::-1],[(0,0),(1,0),(1,1)],6)
    brooch(224.,1421.,15.);brooch(237.,1400.,3.);brooch(245.,1387.,3.)
    finish()
    # Shared integration pass: restore train fullness without touching any
    # keyed deltas. Each hem return follows the same displacement as its rim.
    cape=bpy.data.objects['K_Cape_R2_Seamed'].data
    keys=cape.shape_keys.key_blocks
    assert len(keys)==10 and len(cape.vertices)==1548
    for i,v in enumerate(cape.vertices):
        row,col=divmod(i,43); d=min(30,row)/30; u=(col-21)/21
        lower=smooth(.24,.82,d)
        fold=sin(2.72*pi*u+1.7*d-.31)
        width=4.*u*lower
        depth=lower*(17.*fold+8.*sin(5.6*pi*u-1.2*d)+34.)
        rise=smooth(.5,1.,d)*(10.*sin(2.6*pi*u+1.3*d)-3.*abs(u)+6.)
        delta=V((width,depth,rise))*.001
        rest=keys[0].data[i].co.copy()
        for k in keys:k.data[i].co+=delta
        v.co=rest+delta
    cape.update()
    bpy.context.view_layer.update()
    print('R7_YOKE' ,[(n,len(bpy.data.objects[n].data.vertices)) for n in ('K_Collar','K_Hood','KGR_V4_Three_Panel_Mantle','K_MantleLap')])
_kagari_yoke()
