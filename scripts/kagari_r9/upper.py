"""Kagari R9: fitted fingerless leather and cloth, interactive Blender MCP only."""
import bpy
from math import sin, cos, exp, pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
from collections import defaultdict


def fit():
    assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
    gloves=bpy.data.objects['K_Gloves']
    skin=bpy.data.objects['Superhero_Female']
    assert len(gloves.data.polygons)==770 and len(skin.data.polygons)==10470
    V=Vector
    def ease(a,b,v):
        q=min(1.,max(0.,(v-a)/(b-a)))
        return q*q*(3.-2.*q)
    def weights(ob,v):
        return {ob.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-6}
    def blend(rows,weights):
        result=defaultdict(float)
        for r,w in zip(rows,weights):
            for k,f in r.items():result[k]+=f*w
        pairs=sorted(result.items(),key=lambda pair:-pair[1])[:4]
        s=sum(w for k,w in pairs)
        return {k:w/s for k,w in pairs if w>1e-6}

    body=skin.data
    vertices=[v.co.copy() for v in body.vertices]
    triangles=[tuple(p.vertices) for p in body.polygons if abs(p.center.x)>.576]
    tree=BVHTree.FromPolygons(vertices,triangles,all_triangles=True)
    pos=[]; faces=[]; layers=[]; painted=[]; lookup={}
    normals=defaultdict(lambda:V((0.,0.,0.)))
    def key(c):return tuple(round(x,6) for x in c)
    for v in body.vertices:
        if abs(v.co.x)>.565:normals[key(v.co)]+=v.normal
    def add(p, w, shared=False):
        k=key(p)
        if shared and k in lookup:return lookup[k]
        i=len(pos)
        if shared:lookup[k]=i
        pos.append(p.copy());painted.append(w)
        return i
    def face(ids,mat):
        if len(set(ids))<3:return
        faces.append(tuple(ids));layers.append(mat)
    # One continuous, normal-offset riding glove, cut to the actual palm and
    # proximal phalanges. Reuse each skin sample's own sparse bone weights.
    def at(i):
        v=body.vertices[i]
        p=v.co.copy()
        x,y,z=p
        tip=ease(.69,.743,abs(x))+ease(.018,-.006,y)*ease(.658,.686,abs(x))
        h=.00164+.00032*ease(1.421,1.437,z)
        h-=min(1.,tip)*.0008
        h+=.00042*ease(.669,.607,abs(x))
        n=normals[key(p)].normalized()
        d=abs(x)-.590
        f=.744-.014*ease(.044,.088,y)-abs(x)
        t=1.392-z
        thumb=(.688-abs(x))+.51*(y-.011)+.27*(z-1.384)
        cut=min(f,thumb if y<.018 and z<1.406 else 1.)
        if abs(x)<.633:cut=1.
        return p+n*h, weights(skin,v), d, cut
    def trim(poly,k):
        result=[]
        for a,b in zip(poly[-1:]+poly[:-1],poly):
            if (a[k]>=0.) != (b[k]>=0.):
                q=a[k]/(a[k]-b[k])
                result.append((a[0].lerp(b[0],q),blend([a[1],b[1]],[1.-q,q]),
                               a[2]+q*(b[2]-a[2]),a[3]+q*(b[3]-a[3])))
            if b[k]>=0.:result.append(b)
        return result
    for tri in triangles:
        poly=trim(trim([at(i) for i in tri],2),3)
        if not poly:continue
        row=[add(p,w,True) for p,w,*_ in poly]
        row=list(dict.fromkeys(row))
        if len(row)>=3:face(row,0)
    assert len(faces)>200

    # Return the cut edge and add a narrow contrasting binding. No rigid
    # finger bones or new skin data, each vertex follows its adjacent palm.
    edges=defaultdict(list)
    for f in faces:
        for a,b in zip(f,f[1:]+f[:1]):
            edges[tuple(sorted((a,b)))].append((a,b))
    inner={}
    for e in edges.values():
        if len(e)!=1:continue
        a,b=e[0]
        if abs(pos[a].x)<.617:continue
        for i in (a,b):
            if i in inner:continue
            p,n,idx,d=tree.find_nearest(pos[i])
            inner[i]=add(pos[i].lerp(p,.84),painted[i])
        face([b,a,inner[a],inner[b]],2)

    def place(s,x,y,h):
        p,n,idx,dist=tree.ray_cast(V((s*x,y,1.485)),V((0,0,-1)),.086)
        if p is None:return None
        tri=triangles[idx]
        w=blend([weights(skin,body.vertices[i]) for i in tri],
                poly_3d_calc([vertices[i] for i in tri],p))
        return add(p+V((0,0,h)),w)
    for s in (-1.,1.):
        # Three narrow raised darts and one pressed brass cap on the back.
        for j in (-1,0,1):
            prev=None
            for i in range(15):
                u=i/14
                x=.644+.068*u
                y=.052+.022*j*(.61+.39*u)-.003*u
                width=.00042+.00125*sin(pi*u)
                row=[place(s,x,y+k*width,.00263+.00042*(1-abs(k))) for k in (-1,0,1)]
                if None in row:continue
                if prev:
                    for k in (0,1):
                        q=[prev[k],row[k],row[k+1],prev[k+1]]
                        face(q if s>0 else q[::-1],2)
                prev=row
        rim=[place(s,.667+.0021*cos(i*pi/5),.052+.0021*sin(i*pi/5),.0029) for i in range(10)]
        mid=place(s,.667,.052,.0036)
        for i in range(10):
            q=[rim[i-1],rim[i],mid]
            face(q if s>0 else q[::-1],1)

    # GAUNTLET
    # A two-piece leather gauntlet. The proximal binding follows the forearm
    # as the knuckle cover turns with the hand. Their rolled lips overlap at
    # the joint rather than pinching the entire cuff to a single blended ring.
    for s in (-1.,1.):
        side='l' if s>0 else 'r'
        for joint,sections in (
             ('lowerarm_',[(606,37,29,0),(611,42,34,0),(614,44,35,2),(618,43,34,0),
                           (629,42,33,0),(636,42,33,2),(638,42.7,33.8,0),(641,38,30,0)]),
             ('hand_',[(623,38,28,0),(630,41,31,0),(644,43,31,0),(652,42,27,0),(659,39,23,0)])):
            prev=None
            N=20
            for x,ry,rz,slot in sections:
                row=[]
                for j in range(N):
                    theta=2.*pi*j/N
                    y=51.+ry*cos(theta)
                    z=1417.3+rz*sin(theta)
                    dx=1.6*cos(theta)*sin(theta)
                    palm=ease(1421.,1398.,z)
                    if joint=='hand_':
                        dx+=palm*ease(636.,658.,x)*9.0
                        y+=palm*4.8
                        z-=palm*5.
                    else:
                        dx+=2.*ease(627.,639.,x)
                        z-=palm*1.6
                    row.append(add(V((s*(x+dx),y,z))*.001,{joint+side:1.}))
                if prev:
                    for j in range(N):
                        k=(j+1)%N
                        q=[prev[j],prev[k],row[k],row[j]]
                        face(q if s>0 else q[::-1],slot)
                prev=row
    mesh=bpy.data.meshes.new('KGR_R9_RidingGloves')
    mesh.from_pydata(pos,[],faces)
    for m in gloves.data.materials:mesh.materials.append(m)
    for f,mat in zip(mesh.polygons,layers):
        f.material_index=mat
        f.use_smooth=True
    mesh.update()
    gloves.data=mesh
    for group in skin.vertex_groups:
        if group.name not in gloves.vertex_groups:gloves.vertex_groups.new(name=group.name)
    for i,row in enumerate(painted):
        for bone,wt in row.items():
            gloves.vertex_groups[bone].add([i],wt,'REPLACE')
    uv=mesh.uv_layers.new(name='UVMap').data
    for p in mesh.polygons:
        n=p.normal
        j=1 if abs(n.z)>abs(n.y) else 2
        for k in p.loop_indices:
            v=mesh.vertices[mesh.loops[k].vertex_index].co
            uv[k].uv=(v.x/.106,v[j]/.106)
    mesh.update()
    bpy.context.view_layer.update()
    print('Fitted glove shell',len(mesh.vertices),len(mesh.polygons),sum(len(f)-2 for f in faces))

fit()

def jacket():
    import numpy as np
    assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
    ox,thread,gold,linen,fold=('Oxide','Flame','Rivets','Linen','Fold')
    V=Vector
    def tone(name,col,rough=.75,metal=0.,cloth=False):
        m=bpy.data.materials.new('KGR_R9_'+name)
        m.use_nodes=True
        nodes=m.node_tree.nodes
        sh=next(t for t in nodes if t.type=='BSDF_PRINCIPLED')
        color=tuple(((k/255.+.055)/1.055)**2.4 for k in col)+(1.,)
        sh.inputs['Base Color'].default_value=color
        sh.inputs['Roughness'].default_value=rough
        sh.inputs['Metallic'].default_value=metal
        m.diffuse_color=color
        if cloth:
            n=192
            k,j=np.mgrid[0:n,0:n]*(2.*pi/n)
            weave=np.sin(59.*j+.41*np.sin(7.*k))*.07+np.cos(62.*k+1.7*np.sin(3.*j))*.05
            coarse=np.sin(4.*k+3.*j+.8*np.cos(2.*k-3.*j))*.08+.07*np.sin(7.*k-3.*j)
            shades=(.90+weave+coarse+.036*np.random.default_rng(419).standard_normal((n,n)))
            pixels=np.ones((n,n,4),dtype='f')
            pixels[:,:,:3]=np.clip(shades[:,:,None]*np.asarray(col)/255.,0,1.)
            im=bpy.data.images.new('KGR_R9_'+name+'_LinenTile',n,n,alpha=False)
            im.colorspace_settings.name='sRGB'
            im.pixels.foreach_set(pixels.ravel())
            im.update();im.pack()
            node=nodes.new('ShaderNodeTexImage')
            node.image=im
            m.node_tree.links.new(node.outputs[0],sh.inputs['Base Color'])
            nodes.active=node
        return m
    seam=tone(ox,(43,26,24))
    red=tone(thread,(93,43,34))
    pin=tone(gold,(149,104,66),.49,.39)
    def mesh(name):return bpy.data.objects['K_'+name].data
    line=mesh('Filigree')
    line.materials[0]=seam
    line.materials[1]=red
    line.materials[2]=pin
    tail=mesh('Tailoring')
    tail.materials[0]=seam
    tail.materials[1]=red
    mesh('Gloves').materials[1]=pin
    wrap=mesh('Wraps')
    wrap.materials[3]=tone(fold,(157,136,118),.91,cloth=True)
    wrap.materials[4]=tone(linen,(190,171,152),.89,cloth=True)
    # Bring the visible seam following the bias cut inwards, make the
    # asymmetric inset less diagrammatic. Keep the back of the garment intact.
    shell=bpy.data.objects['K_Outfit.001']
    surf=BVHTree.FromPolygons([v.co[:] for v in shell.data.vertices],
        [p.vertices[:] for p in shell.data.polygons],all_triangles=True)
    def front(x,z):
        return surf.ray_cast(V((x,-.25,z)),V((0,1,0)),.4)[0]
    for me in (line,tail):
        mids={i:p.material_index for p in me.polygons for i in p.vertices}
        for v in me.vertices:
            x,y,z=v.co
            u=abs(x)
            sign=1 if x>0 else -1
            at=front(x,z)
            if at is None:continue
            h=max(.001,min(.006,at.y-y))
            m=mids[v.index]
            if me==line:
                if m==2:
                    x*=.78;z=1.303+(z-1.303)*.87
                    h*=.84
                elif z>1.302 or (m==0 and z>1.288):
                    x*=.85
                    z+=.016+.39*u
                else:
                    x*=.91
                    z+=.016-.15*u
                h*=.8
            elif u>.035:
                x+=sign*(.0058*exp(-((z-1.332)/.086)**2)-.0043*exp(-((z-1.195)/.08)**2))
                h*=.79
            else:
                x*=.81
                h*=.76
            target=front(x,z)
            if target is not None:v.co=(x,target.y-h,z)
        if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
        me.update()
    # Compress the wrappings only to the body envelope. Crossed bias with
    # lower-profile folds at the wrist, same left/right bind and UV phase.
    for v in wrap.vertices:
        x,y,z=v.co
        if not .400<abs(x)<.607:continue
        p,n,i,d=surf.find_nearest(v.co)
        s=max(0.,min(1.,min((abs(x)-.400)/.019,(.607-abs(x))/.013)))
        if d>.0022:
            v.co=v.co.lerp(p,min(.44,(d-.0022)/d)*s)
    # Fold the final linen bias under the leather lip, even in hard flexion.
    for p in wrap.polygons:
        if p.material_index in (3,4) and abs(p.center.x)>.593:
            p.material_index=1
    wrap.update()
    bpy.context.view_layer.update()
jacket()
