"""R13 cheek silhouette after curl A; exact inherited R12 portrait and jaw rig.
Anatomical lower-face plane smoothing via authenticated live Blender MCP only.
"""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.context.screen and bpy.types.blendermcp_server.running and not bpy.app.background
def R13_cheek_study():
    ob=bpy.context.scene.objects
    obj=ob['Superhero_Female'];m=obj.data
    assert (len(m.vertices),len(m.polygons))==(5893,10470)
    assert m.materials[0].name=='KGR_R12_PortraitC'
    def s(a,b,d):
        q=np.clip((d-a)/(b-a),0.,1.);return q*q*(3-2*q)
    def g(d,l):return np.exp(-(d/l)**2)
    def local(o):
        return np.array([tuple(v.co*1000.) for v in o.data.vertices])
    def faces(o):
        return [p.vertices[:] for p in o.data.polygons]
    def tree(pts,f):
        return BVHTree.FromPolygons([Vector(v) for v in pts],f,all_triangles=True)
    p=local(obj);F=faces(obj);f=np.array(F)
    adj=[tree(local(ob[n]),faces(ob[n])) for n in ('K_Collar','K_Hair','Eyes','Eyebrows')]
    before=tree(p,F);rest=[set(before.overlap(t)) for t in adj]
    # Preserve the existing visible contact line around the hair's root.
    # The true sculpt is only inward of the safely separated envelope.
    frozen=set(int(v) for pairs in rest for i,_ in pairs for v in F[i])

    # Protect the lower cheek vertices already participating in the real
    # moving bib overlap, not just collar at neutral rest.
    S=bpy.context.scene;arm=ob['Armature'];col=ob['K_Collar']
    graph=bpy.context.evaluated_depsgraph_get();hold=arm.hide_get();layers=[]
    oldframe=(S.frame_current,S.frame_subframe);oldpos=arm.data.pose_position
    for a in (arm,*(o.data.shape_keys for o in ob if o.type=='MESH' and o.data.shape_keys)):
        if a.animation_data:
            ad=a.animation_data
            layers.append((ad,ad.action,[t.mute for t in ad.nla_tracks]))
    old_bases={b.name:b.matrix_basis.copy() for b in arm.pose.bones}
    use=np.where((p[:,2]>1548.)&(p[:,2]<1640.)&(p[:,1]<-38.))[0]
    mindist=np.full(len(p),1000.)
    cf=[a.vertices[:] for a in col.data.polygons if a.material_index in (0,1)]
    try:
        arm.hide_set(False);arm.data.pose_position='POSE'
        for ad, action,mutes in layers:
            ad.action=None
            for t in ad.nla_tracks:t.mute=t.name!='Roll'
        for b in arm.pose.bones:b.matrix_basis.identity()
        for frame in np.linspace(8.,17.,19):
            S.frame_set(int(frame),subframe=float(frame-int(frame)));graph.update()
            fobj=obj.evaluated_get(graph);cobj=col.evaluated_get(graph)
            P=[(fobj.matrix_world@w.co)*1000. for w in fobj.data.vertices]
            C=[(cobj.matrix_world@w.co)*1000. for w in cobj.data.vertices]
            ct=BVHTree.FromPolygons(C,cf,all_triangles=True)
            ft=BVHTree.FromPolygons(P,F,all_triangles=True)
            for i,_ in ft.overlap(ct):frozen.update(F[i])
            for i in use:
                mindist[i]=min(mindist[i],ct.find_nearest(P[i])[3])
    finally:
        for ad,action,mutes in layers:
            for t,v in zip(ad.nla_tracks,mutes):t.mute=v
            ad.action=action
        for b in arm.pose.bones:b.matrix_basis=old_bases[b.name]
        arm.data.pose_position=oldpos;arm.hide_set(hold)
        S.frame_set(oldframe[0],subframe=oldframe[1]);graph.update()
    no_touch=s(2.4,7.0,mindist)

    no_touch[list(frozen)]=0.
    def clearance(q):
        result=np.ones(len(q))
        mask=np.where((q[:,2]>1548.)&(q[:,2]<1640.)&(q[:,1]<-38.))[0]
        for i in mask:
            a=min(T.find_nearest(Vector(q[i]))[3] for T in adj)
            result[i]=s(1.75,5.35,a)
        return result*no_touch
    def dissolve(q,k):
        x,y,z=q.T; r=abs(x);D=np.tanh(x/5.5)
        layer=s(1548.,1560.,z)*s(-38.,-66.,y)*s(1640.,1616.,z)
        jowl=g(r-44.,20.)*g(z-1580.3,18.7)*s(-49.,-66.,y)
        plane=g(r-39.1,24.8)*g(z-1618.,14.7)*s(-54.,-75.,y)
        tip=g(r-16.5,14.5)*g(z-1564.5,9.9)*s(-56.,-76.,y)
        crease=g(r-29.5,12.5)*g(z-1573.5,8.9)*s(-47.,-64.,y)
        lip=g(r-10.,17.)*g(z-1583.,6.9)*s(-78.,-96.,y)
        # Pull the outside jaw in slightly, fill beneath the lip instead
        # of inflating the cheek. Establish a gentler lower-jaw turn.
        dx=D*(-1.66*jowl-.47*plane+.51*tip-.36*crease)
        dy=-1.29*crease+.56*tip+.63*plane-.41*lip
        dz=.36*jowl-.63*tip+.95*crease+.36*lip-.13*plane
        return q+k*(layer*clearance(q))[:,None]*np.stack((dx,dy,dz),axis=1)
    for factor in (1.,.81,.61,.4,.2):
        q=dissolve(p,factor);T=tree(q,F);new=[set(T.overlap(t)) for t in adj]
        if all(x<=y for x,y in zip(new,rest)):
            break
    else:raise RuntimeError('jaw sculpts would introduce visible contact')
    assert np.array_equal(q[p[:,2]<=1548.],p[p[:,2]<=1548.])
    A=p[f];B=q[f]
    M=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);N=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0])
    assert np.all((M*N).sum(1)[np.linalg.norm(M,axis=1)>1e-9]>0)
    J=np.stack([(dissolve(p+ax,factor)-dissolve(p-ax,factor))/.04 for ax in np.eye(3)*.02],axis=2)
    assert np.linalg.det(J).min()>.68
    normals=np.array([tuple(n.vector) for n in m.corner_normals])
    ids=np.array([l.vertex_index for l in m.loops]);delta=np.linalg.norm(q-p,axis=1)
    mask=(delta[ids]>1e-7)
    n=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(J[ids[mask]]),1,2),normals[mask]);normals[mask]=n/np.linalg.norm(n,axis=1)[:,None]
    m.vertices.foreach_set('co',(q/1000.).astype('f').ravel());m.update()
    m.normals_split_custom_set(normals.tolist());m.update();bpy.context.view_layer.update()
    print('R13_CHEEK_B3',factor,'max_mm',round(float(delta.max()),4),'visible_verts',sum(delta>.10),'jac_min',round(float(np.linalg.det(J).min()),4),
          'rest collar,hair,eye,brows',list(map(len,rest)),list(map(len,new)))
R13_cheek_study()
