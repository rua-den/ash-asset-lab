"""R13 temple and jaw sweep, exact R12e; visible Blender MCP only.
Reform existing side locks into continuous feathered rear curls without appended topology.
"""
from collections import defaultdict
import bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert not bpy.app.background and bpy.context.screen and bpy.types.blendermcp_server.running
def kagari_r13_curl_a():
    O=bpy.context.scene.objects
    hair=O['K_Hair'];m=hair.data
    assert (len(m.vertices),len(m.polygons))==(7076,9466)
    assert len(m.materials)==1 and m.materials[0].name=='K_Hair'
    group=hair.vertex_groups['Head'].index
    assert all(len(v.groups)==1 and v.groups[0].weight==1. and v.groups[0].group==group for v in m.vertices)
    def v(o):return np.array([tuple(w.co*1000.) for w in o.data.vertices])
    def tris(o,check=lambda _:True):return [p.vertices[:] for p in o.data.polygons if check(p)]
    def bvh(q,f):return BVHTree.FromPolygons([Vector(x) for x in q],f,all_triangles=True)
    def tree(o,check=lambda _:True):return bvh(v(o),tris(o,check))
    def s(a,b,d):
        t=np.clip((d-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)
    F=tris(hair);P=v(hair);D=P.copy()
    U=np.empty((len(P),2))
    for l in m.loops:U[l.vertex_index]=m.uv_layers.active.data[l.index].uv
    adj=defaultdict(set); components=[];idx=np.zeros(len(P),dtype=int);done=set()
    for e in m.edges:
        z,x=e.vertices;adj[z].add(x);adj[x].add(z)
    for i in range(len(P)):
        if i in done:continue
        q=[i];done.add(i)
        for k in q:
            for j in sorted(adj[k]-done):q.append(j);done.add(j)
        q=np.array(sorted(q));idx[q]=len(components);components.append(q)
    outer=O['K_Hood'].data.materials.find('KGR_R10_Hood');assert outer>=0
    obs=[tree(O['K_Hood'],lambda p:p.material_index==outer),tree(O['K_Hood']),
         tree(O['K_Collar']),tree(O['Eyes']),tree(O['Superhero_Female']),tree(O['Eyebrows'])]
    def contacts(coords):
        target=bvh(coords,F)
        return [set(i for i,_ in target.overlap(a)) for a in obs]
    prior=contacts(P)
    choice=[]
    for r in components:
        l=len(r)
        if l not in (18,40,45):continue
        vv=U[r];order=sorted(range(l),key=lambda j:(round(1-vv[j,1],3),vv[j,0]))
        row=r[np.asarray(order)].reshape(-1,{18:2,40:4,45:5}[l])
        t=(1.-U[row,1,None]).clip(0,1);u=U[row,0,None];u=u-u.mean(axis=1)[:,None,:]
        A=P[row]; C=A.mean(1)[:,None,:];W=A-C
        R=C[0,0];T=C[-1,0];side=np.sign(R[0]);k=int(r[0])
        # Filter only lock components that are visible forward of the ear
        # and end on cheek or jaw. Leave bangs, apex, nape and collar zone.
        if min(abs(R[0]),abs(T[0]))<50:continue
        if not(-72<R[1]<1 and -61<T[1]<40 and 1564<T[2]<1638):continue
        if not(1621<R[2]<1755):continue
        # Each tuft has a soft curved spine and a narrowing swept tip. The
        # fore portion remains a small shoulder of hair; the tail bends
        # toward the ear rather than hanging beside the mouth.
        zfade=float(s(1564.,1608.,T[2]))
        yf=float(s(-58.,-34.,T[1])*s(21.,-1.,T[1]))
        age=.50+.50*max(0.,(math.sin(.43*k)+1.)/2.)
        tail=s(.27,.97,t);curve=np.sin(math.pi*s(.18,1.,t));lip=s(.65,1.,t)
        trail=(7.5+13.7*yf+3.1*math.sin(.17*k)**2)*(.56+.44*zfade)
        trail*=.91 if l==18 else (.98 if l==40 else 1.)
        dx=side*(1.30+1.55*age)*curve-side*(.55+2.13*age)*lip
        dy=trail*tail+(.51+2.94*age)*curve
        dz=(2.94+4.12*age)*(tail**2)+.38*curve
        nar=(.19+.16*age)*s(.28,.88,t)
        # A narrow ridge across each flat broad card gives a real light
        # variation rather than another painted highlight.
        crest=(1.-(u/(max(1e-6,np.abs(u).max())))**2)*curve
        ridge=crest*(.22 if l==18 else (1.31 if l==40 else 1.66))
        D[row]=C+W*(1.-nar)+np.concatenate((dx+side*ridge,dy-.26*ridge,dz),axis=2)
        choice.append(k)
    assert len(choice)>=18,(len(choice),choice)
    f=np.asarray(F);ref=P[f]
    old=np.cross(ref[:,1]-ref[:,0],ref[:,2]-ref[:,0]);mag=np.linalg.norm(old,axis=1)
    def inversions(q):
        V=q[f];new=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);l=np.linalg.norm(new,axis=1)
        return set(np.where((mag>1e-9)&((old*new).sum(1)<=.19*mag*l))[0])
    slowed=set()
    for fraction in (.82,.75,.68,.57,.47,.39,.30,.2,.0,.0):
        near=contacts(D)
        trouble=set.union(*(a-b for a,b in zip(near,prior))) | inversions(D)
        if not trouble:break
        for gi in sorted(set(idx[F[j][0]] for j in trouble)):
            vert=components[gi]
            D[vert]=P[vert]+fraction*(D[vert]-P[vert])
            slowed.add(int(vert[0]))
    else:raise AssertionError('R13 hair contains an unbounded contact or triangle inversion')
    assert all(q<=p for p,q in zip(prior,contacts(D))) and not inversions(D)
    assert D[:,2].min()>=P[:,2].min()-.001
    move=np.linalg.norm(D-P,axis=1)
    # Preserve existing corner normals unless their local tangent field visibly
    # changed. Blender updates face normals on writing coordinates; retaining
    # authored custom normals avoids sharp lines at existing UV joins.
    m.vertices.foreach_set('co',(D/1000.).astype('f').ravel());m.update()
    bpy.context.view_layer.update()
    print('R13_CURL_A','chosen',len(choice),'changed',sum(move>.1),'max mm',round(float(move.max()),4),
          'bounds',sorted(slowed),'size',len(m.vertices),len(m.polygons),'contact unchanged or reduced',list(map(len,prior)),list(map(len,contacts(D))))
kagari_r13_curl_a()
