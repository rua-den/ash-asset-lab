"""R12 subtle cartilaginous rounding and cheek shape. Apply via live Blender MCP only."""
import bpy, numpy as np
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def _r12_form():
    sc=bpy.context.scene
    m=sc.objects['Superhero_Female'].data
    assert len(m.vertices)==5893 and len(m.polygons)==10470
    assert m.materials[0].name=='KGR_R10_Portrait'
    P=np.array([tuple(v.co*1000.) for v in m.vertices])
    def smooth(a,b,d):
        t=np.clip((d-a)/(b-a),0.,1.);return t*t*(3.-2.*t)
    def ga(t,w):return np.exp(-(t/w)**2)
    def sculpt(A):
        x,y,z=A.T;r=np.abs(x);side=np.tanh(x/5.)
        shell=smooth(1542.,1558.,z)*smooth(-57.,-87.,y)*smooth(1645.,1629.,z)
        # Soften the hard triangular sill while retaining the nose tip
        # and softly transitioning nostril to philtrum.
        tip=ga(r-1.,8.9)*ga(z-1624.7,8.9)*smooth(-87.,-104.,y)
        under=ga(r-7.7,5.5)*ga(z-1615.4,5.3)*smooth(-91.,-102.,y)
        alar=ga(r-12.4,6.3)*ga(z-1617.7,7.9)*smooth(-75.,-94.,y)
        inner=ga(r-5.8,4.1)*ga(z-1610.4,7.5)*smooth(-77.,-93.,y)
        cheeks=ga(r-33.5,24.)*ga(z-1624.,16.)*smooth(-52.,-78.,y)
        lip=ga(r-23.,13.3)*ga(z-1591.1,5.9)*smooth(-60.,-88.,y)
        dx=side*(-.49*alar+.34*under-.41*cheeks+.27*lip)
        dy=1.41*tip+.44*under-1.39*alar-1.22*inner+.20*cheeks+.65*lip
        dz=-.94*tip+.34*under+.35*alar+.20*inner-.23*cheeks-.22*lip
        return A+shell[:,None]*np.stack((dx,dy,dz),axis=1)
    Q=sculpt(P)
    assert np.array_equal(Q[P[:,2]<=1542],P[P[:,2]<=1542])
    f=np.array([p.vertices[:] for p in m.polygons]); A=P[f]; B=Q[f]
    N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])
    M=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0])
    assert np.all((N*M).sum(1)[np.linalg.norm(N,axis=1)>1e-9]>0)
    J=np.stack([(sculpt(P+v)-sculpt(P-v))/.04 for v in np.eye(3)*.02],axis=2)
    assert np.linalg.det(J).min()>.5
    C=np.array([tuple(n.vector) for n in m.corner_normals]);ids=np.array([l.vertex_index for l in m.loops])
    changed=(np.linalg.norm(Q-P,axis=1)>1e-7)
    ids2=changed[ids]
    c=np.einsum('nij,nj->ni',np.swapaxes(np.linalg.inv(J[ids[ids2]]),1,2),C[ids2])
    C[ids2]=c/np.linalg.norm(c,axis=1)[:,None]
    m.vertices.foreach_set('co',(Q/1000.).astype('f').ravel());m.update()
    m.normals_split_custom_set(C.tolist());m.update()
    bpy.context.view_layer.update()
    print('R12 nasal, cheek & lip plane rounded; no eyelid geometry changed',sum(changed),float(np.linalg.norm(Q-P,axis=1).max()),float(np.linalg.det(J).min()))
_r12_form()
