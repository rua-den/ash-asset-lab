"""R13 refined layered temple and jaw ribbons. Blender MCP GUI only.
Appends a handful of feathered shapes to K_Hair's existing single material primitive. R13 curl A required.
"""
import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def R13_test_feathers():
    O=bpy.context.scene.objects
    hair=O['K_Hair'];M=hair.data
    assert (len(M.vertices),len(M.polygons))==(7076,9466) and len(M.materials)==1
    assert M.shape_keys is None and len(M.uv_layers)==1
    def p(ob):
        return np.array([tuple(v.co*1000.) for v in ob.data.vertices])
    def f(ob):
        return [l.vertices[:] for l in ob.data.polygons]
    def bvh(verts,faces):
        return BVHTree.FromPolygons([Vector(v) for v in verts],faces,all_triangles=True)
    P=p(hair);F=f(hair);source=bvh(P,F)
    U=np.empty((len(P),2))
    for l in M.loops:U[l.vertex_index]=M.uv_layers.active.data[l.index].uv
    # Retain exact indices, UV and normals on every existing corner.
    C=np.array([tuple(q.vector) for q in M.corner_normals])
    rest=[bvh(p(O[n]),f(O[n])) for n in ('K_Hood','K_Collar','Eyes','Superhero_Female','Eyebrows')]
    # Sweep existing inner collar in actual Roll while projecting the
    # evaluated cage into the bind-space of 100%-Head hair.
    S=bpy.context.scene;arm=O['Armature'];collar=O['K_Collar']
    poses=[]; graph=bpy.context.evaluated_depsgraph_get();hide=arm.hide_get()
    states=[];oldframe=(S.frame_current,S.frame_subframe);oldpos=arm.data.pose_position
    for a in (arm,*(o.data.shape_keys for o in O if o.type=='MESH' and o.data.shape_keys)):
        if not a.animation_data:continue
        ad=a.animation_data
        states.append((a,ad,ad.action,tuple(t.mute for t in ad.nla_tracks)))
    CF=[t.vertices[:] for t in collar.data.polygons if t.material_index in (0,1)]
    bone=arm.pose.bones['Head'];old_bases={b.name:b.matrix_basis.copy() for b in arm.pose.bones}
    try:
        arm.hide_set(False);arm.data.pose_position='POSE'
        for a,ad,action,muted in states:
            ad.action=None
            for t in ad.nla_tracks:t.mute=t.name!='Roll'
        for b in arm.pose.bones:b.matrix_basis.identity()
        for frame in np.linspace(8.,17.,19):
            S.frame_set(int(frame),subframe=float(frame-int(frame)));graph.update()
            W=arm.matrix_world
            T=(W @ bone.matrix @ bone.bone.matrix_local.inverted() @ W.inverted() @ hair.matrix_world).inverted()
            hit=collar.evaluated_get(graph)
            V=tuple((T @ hit.matrix_world @ q.co)*1000. for q in hit.data.vertices)
            poses.append(BVHTree.FromPolygons(V,CF,all_triangles=True))
    finally:
        for a,ad,action,muted in states:
            for track,v in zip(ad.nla_tracks,muted):track.mute=v
            ad.action=action
        for b in arm.pose.bones:b.matrix_basis=old_bases[b.name]
        arm.data.pose_position=oldpos;arm.hide_set(hide);S.frame_set(oldframe[0],subframe=oldframe[1]);graph.update()
    assert len(poses)==19

    # Short s-curved support locks and fine sweep strands. Each ends
    # behind temple or above the jaw, never on the high collar lip.
    paths=[
       ((68,-64,1671),(80,-63,1658),(83,-39,1644),(83,-24,1627),5.9,.515),
       ((73,-64,1660),(86,-60,1645),(83,-36,1633),(89,-18,1615),4.0,.538),
       ((78,-53,1657),(87,-51,1644),(87,-29,1623),(84,-11,1605),7.2,.499),
       ((77,-48,1650),(84,-54,1635),(88,-25,1616),(86,-4,1596),5.0,.472),
       ((81,-39,1639),(84,-34,1630),(90,-18,1611),(83,-4,1585),7.35,.548),
       ((82,-35,1633),(87,-33,1619),(86,-20,1605),(83,3,1589),3.9,.572),
       ((82,-27,1622),(87,-24,1612),(85,-17,1597),(75,6,1580),6.1,.456),
       ((75,-34,1631),(79,-37,1620),(80,-23,1602),(79,-13,1582),3.8,.521)]
    specs=[]; best=[]
    def norm(x):return x/max(1e-10,np.linalg.norm(x))
    def smooth(t):return t*t*(3.-2.*t)
    def stroke(raw,side,i):
        S0,S1,S2,S3,nom,u=raw
        ctrl=np.array([S0,S1,S2,S3],float)*[side,1.,1.]
        if side>0:
            ctrl[:,1]+=[-.42,.71,2.05,1.7]
            ctrl[:,2]+=[.24,-1.10,-2.10,-.31]
        root,dN,_,dist=source.find_nearest(Vector(ctrl[0]))
        physical=norm(np.array((side*.91,-.414,.10)))
        if dist>7.9:return None
        delta=np.array(root)-ctrl[0]-.57*physical
        for aid, retreat in [(aa,bb) for bb in (0.,5.,9.,14.,20.,25.,31.) for aa in (1.,.70,.45)]:
            t0=np.linspace(0.,1.,10)
            path=np.zeros((len(t0),3));tang=np.zeros_like(path)
            c=ctrl.copy()
            c[0]+=delta
            c[1]+=.68*delta
            c[2]+=.12*delta
            c[2]=c[0]+(c[2]-c[0])*(.70+.30*aid)
            c[3]=c[0]+(c[3]-c[0])*(.76+.24*aid)
            # Retract only tails whose actual neck-sweep cage would collide.
            c[2,2]+=.42*retreat; c[3,2]+=retreat
            c[2,1]-=.065*retreat;c[3,1]-=.16*retreat
            q0,q1,q2,q3=c
            for j,t in enumerate(t0):
                x=1.-t
                path[j]=x*x*x*q0+3*x*x*t*q1+3*x*t*t*q2+t*t*t*q3
                tang[j]=norm(3*x*x*(q1-q0)+6*x*t*(q2-q1)+3*t*t*(q3-q2))
            rows=[];uv=[];nlist=[]
            for j,t in enumerate(t0):
                v=-tang[j];cr=norm(np.cross(v,physical))
                n=norm(np.cross(cr,v))
                if np.dot(n,physical)<0.:n=-n
                c0=path[j]+n*(.11+math.sin(math.pi*t)*.76*aid)
                half=(.19+nom*(.26*(1.-t)**1.3+.42*math.sin(math.pi*t)**.80))*aid
                crest=(.13+1.08*math.sin(math.pi*t))*aid
                for k,a in enumerate((-1.,-.32,.29,1.)):
                    rows.append(c0+a*half*cr+n*(1.-a*a)*crest)
                    uv.append((u+.088*a+.027*math.sin(3.*t+i*.24),1.-t))
                    nlist.append(norm(n+a*.45*cr+.045*v))
            faces=[]
            for j in range(9):
                for k in range(3):
                    a=4*j+k;b=a+1;c=a+4;d=c+1
                    faces.extend(((a,c,b),(b,c,d)))
            raw=np.array(rows);idx=np.asarray(faces);v0=raw[idx];nt=np.array(nlist)[idx].mean(1)
            orientation=np.cross(v0[:,1]-v0[:,0],v0[:,2]-v0[:,0])
            if float(np.sum(orientation*nt))<0.:faces=[tuple(reversed(a)) for a in faces]
            T=bvh(rows,faces)
            if any(T.overlap(x) for x in [*rest,*poses]):continue
            if raw[:,2].min()<1573.2:continue
            return np.asarray(rows), np.asarray(uv), np.asarray(nlist),faces, aid, retreat,dist
        return None
    for i,spec in enumerate(paths):
        for side in (-1.,1.):
            A=stroke(spec,side,i)
            if A is not None:best.append((side,i,A))
    assert len(best)>=4, 'Insufficient safe feather locks'
    PP=P.tolist();uu=U.tolist();FF=F[:];nn=C.tolist()
    for side,i,(verts,uv,normals,faces,aid,retreat,d) in best:
        off=len(PP)
        PP.extend(verts.tolist());uu.extend(uv.tolist())
        FF.extend(tuple(off+j for j in f) for f in faces)
        nn.extend(normals[i].tolist() for f in faces for i in f)
    cnt=len(FF)-len(F)
    assert 0<cnt<=1000
    # Blender Mesh node preserves original order and same draw primitive.
    # Every vertex has a hard Head weight, also the newly appended locks.
    D=bpy.data.meshes.new('K_Hair_R13_F')
    D.from_pydata((np.array(PP)/1000.).tolist(),[],FF)
    D.materials.append(M.materials[0])
    D.update()
    assert len(D.polygons)==len(FF) and len(D.vertices)==len(PP)
    assert all(q.vertices[:]==tuple(t) for q,t in zip(D.polygons,FF))
    T=D.uv_layers.new(name=M.uv_layers.active.name)
    for q in D.polygons:
        q.use_smooth=True
        for i in q.loop_indices:
            T.data[i].uv=uu[D.loops[i].vertex_index]
    D.normals_split_custom_set(nn)
    old_groups=tuple(g.name for g in hair.vertex_groups)
    assert 'Head' in old_groups
    hair.data=D
    assert not hair.vertex_groups
    for n in old_groups:hair.vertex_groups.new(name=n)
    hair.vertex_groups['Head'].add(list(range(len(PP))),1.,'REPLACE')
    assert all(len(v.groups)==1 and v.groups[0].weight==1.
        and v.groups[0].group==hair.vertex_groups['Head'].index for v in D.vertices)
    bpy.context.view_layer.update()
    print('R13_CURL_F',len(best),'true added triangles',cnt,
      'strokes',[(int(side),i,a[-3],a[-2],round(a[-1],2)) for side,i,a in best])
R13_test_feathers()
