"""R12-C/geometry: localized bridge and living inner lower eyelid after R12-B.
Must run via Blender MCP on live visible scene. Pupil shape and lash roots untouched.
"""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def _face_r12c_form():
    o=bpy.context.scene.objects
    face=o['Superhero_Female'];m=face.data
    assert m.materials[0].name=='KGR_R12_Portrait'
    assert (len(m.vertices),len(m.polygons))==(5893,10470)
    def g(t,w):return np.exp(-(t/w)**2)
    def s(a,b,d):
        t=np.clip((d-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)
    def points(mesh):return np.array([tuple(v.co*1000.) for v in mesh.vertices])
    P=points(m); f=np.array([t.vertices[:] for t in m.polygons]); cf=[t.vertices[:] for t in m.polygons]
    def bvh(p,t):return BVHTree.FromPolygons([Vector(v) for v in p],t,all_triangles=True)
    obs=[bvh(points(o[k].data),[p.vertices[:] for p in o[k].data.polygons]) for k in ('Eyes','Eyebrows','K_Hair')]
    before=bvh(P,cf)
    existing=[set(before.overlap(t)) for t in obs]
    def reshape(A,a):
        x,y,z=A.T;r=np.abs(x);side=np.tanh(x/3.6)
        fg=s(-64,-84.,y)*s(1550.,1588.,z)
        # Smooth the hard bridge flank into its nasal root. Shift the
        # overexposed nose tip aft rather than flatten its actual silhouette.
        bridge=g(r-6.8,6.1)*g(z-1640.3,12.8)*s(1656.7,1647.7,z)*fg
        spine=g(r,4.8)*g(z-1633.0,12.4)*fg
        nose_tip=g(r,7.3)*g(z-1622.6,8.9)*s(-91.,-104.,y)
        ala=g(r-12.3,6.9)*g(z-1616.2,8.4)*fg
        rim=g(r-7.7,3.5)*g(z-1614.3,5.8)*s(-84.,-96.,y)
        # Inner lower eyelid transitions into the nose root. Soft paired
        # root for caruncle and tear trough; don't move the actual eyeball.
        inner=a*g(r-11.4,4.6)*g(z-1651.3,3.5)*s(-70.4,-78.1,y)*s(15.9,12.8,r)
        trough=a*g(r-17.2,6.4)*g(z-1645.2,3.7)*s(-63.,-76.,y)*s(1650.,1648.,z)
        cut=s(1542.,1570.,z)
        dx=cut*side*(.57*bridge+.20*ala+.28*rim-.13*inner)
        dy=cut*(-1.39*bridge+.41*spine+.77*nose_tip-.73*ala-.31*rim-.57*inner+.19*trough)
        dz=cut*(-.36*bridge-.51*nose_tip+.23*rim+.14*inner-.24*trough)
        return A+np.column_stack((dx,dy,dz))
    factor=None
    for a in (1.,.75,.48,.22,0.):
        Q=reshape(P,a)
        BV=bvh(Q,cf)
        updated=[set(BV.overlap(t)) for t in obs]
        if all(aa<=bb for aa,bb in zip(updated,existing)):
            factor=a
            break
    else:raise AssertionError('C edit adds face to globe/brow/hair contact')
    assert np.array_equal(Q[P[:,2]<=1542.],P[P[:,2]<=1542.])
    A=P[f]; B=Q[f];N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);T=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0])
    assert np.all((N*T).sum(1)[np.linalg.norm(N,axis=1)>1e-9]>0)
    J=np.stack([(reshape(P+v,factor)-reshape(P-v,factor))/.04 for v in np.eye(3)*.02],axis=2)
    assert np.linalg.det(J).min()>.52
    ns=np.array([tuple(n.vector) for n in m.corner_normals]);ids=np.array([l.vertex_index for l in m.loops])
    delta=np.linalg.norm(Q-P,axis=1)
    a=delta[ids]>1e-7
    n=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(J[ids[a]]),1,2),ns[a])
    ns[a]=n/np.linalg.norm(n,axis=1)[:,None]
    m.vertices.foreach_set("co",(Q/1000.).astype('f').ravel());m.update()
    m.normals_split_custom_set(ns.tolist());m.update();bpy.context.view_layer.update()
    print('R12-C geometry max mm, tear factor, determinant and rest face data',round(float(delta.max()),5),factor,round(float(np.linalg.det(J).min()),5),list(map(len,existing)),list(map(len,updated)))
_face_r12c_form()
