"""Retopologized short shoulder mantle: three sewn panel domains and bound edges."""
from math import sin,cos,pi,exp
import bpy
from mathutils import Vector as V
import kg_common as C

def curve(s):
    a=abs(s)
    edge=exp(-((a-1.68)/.69)**2)
    rear=C.smoothstep(1.28,2.58,a)
    left=s>0
    # Left long front panel, right narrow cutaway at the sleeve head, and
    # a rear saddle covering the unchanged long-cape stitch line.
    front=C.smoothstep(1.28,.14,a)
    span=.183+(.061 if left else .056)*edge+.026*rear
    depth=.196+.003*front+.027*rear
    z=1.381+.056*edge-.012*rear-.032*front*(1 if left else -.18)
    return span,depth,z,edge
def point(a,t,inside=False):
    span,depth,z,edge=curve(a)
    front=C.smoothstep(1.30,.25,abs(a))
    vert=C.lerp(1.519,z,t)
    vert+=.008*sin(pi*t)*cos(5*a+.8)
    vert+=.046*sin(pi*t)*edge
    # A narrow raised/turned seam changes the normal, not the cloth hue.
    for seam in (1.39,-1.36):
        ridge=.00115*exp(-((a-seam)/.041)**2)*sin(pi*t)
        vert+=ridge
    x=sin(a)*C.lerp(.098,span,t**.57)+.004*t
    y=.027-cos(a)*C.lerp(.108,depth,t)
    # Tiny cloth ridge phased along actual sewn panel bias.
    offs=.003*sin(pi*t)*sin(6*a+2.1*t)
    x+=offs*sin(a);y-=offs*cos(a)
    if inside:
        x-=.0018*sin(a);y+=.0018*cos(a)
        vert-=.001
    return V((x,y,vert))

def build(arm):
    old=bpy.data.objects['K_Mantle']
    materials=list(old.data.materials)
    assert len(materials)==3
    data=old.data.shape_keys.animation_data
    track=[]
    for t in data.nla_tracks:
        st,=t.strips
        track.append((t.name,st.action,st.action_slot,{k:getattr(st,k) for k in ('action_frame_start','action_frame_end','frame_start','frame_end','scale','blend_type','extrapolation')}))
    old.name='Unused_K_Mantle_K'
    # One continuous saddle/pattern, with explicit cuts at the two
    # raglan join lines. They share vertex rows rather than overlapping.
    theta=[]
    for a,b,n in ((.20,1.39,18),(1.39,2*pi-1.36,38),(2*pi-1.36,2*pi-.23,18)):
        theta += [a+(b-a)*i/n for i in range(n)]
    theta += [2*pi-.23]
    rows=[0.,.125,.254,.383,.512,.641,.770,.89,.987,1.]
    aa=[v if v<pi else v-2*pi for v in theta]
    n=len(aa);nrows=len(rows);m=n*nrows
    verts=[point(a,t,inside) for inside in (False,True) for t in rows for a in aa]
    faces=[];mats=[];uvs=[]
    def add(indices,mat):
        faces.append(indices);mats.append(mat)
        uvs.append([(j%n/(n-1)*2.4, rows[(j%m)//n]*1.2)for j in indices])
    for k in (0,1):
        for j in range(nrows-1):
            for i in range(n-1):
                a=m*k+j*n+i
                face=(a,a+n,a+n+1,a+1)
                mat=(2 if j==nrows-2 else 0) if not k else 1
                # No mustard-colored binding stripes across the shoulder; seam reads in relief.
                add(face if not k else face[::-1],mat)
    for j in range(nrows-1):
        l=j*n;r=j*n+n-1
        add((l,l+m,l+n+m,l+n),2);add((r,r+n,r+n+m,r+m),2)
    for i in range(n-1):
        top=i;bottom=(nrows-1)*n+i
        add((top,top+1,top+m+1,top+m),1)
        add((bottom,bottom+m,bottom+m+1,bottom+1),2)
    me=bpy.data.meshes.new('KGR_V4_Three_Panel_Mantle')
    me.from_pydata(verts,[],faces);me.update()
    me.validate()
    ob=bpy.data.objects.new('K_Mantle',me);bpy.context.collection.objects.link(ob)
    for mat in materials:me.materials.append(mat)
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        poly.material_index=mats[poly.index];poly.use_smooth=True
        for l,p in zip(poly.loop_indices,uvs[poly.index]):uv.uv[l].vector=p
    ob.parent=arm
    mod=ob.modifiers.new('Mantle skin','ARMATURE');mod.object=arm
    weights=[]
    for i,p in enumerate(verts):
        a=aa[i%n]
        t=rows[(i%m)//n]
        s='l' if p.x>0 else 'r'
        end=C.smoothstep(.20,.86,t)
        patch=exp(-((abs(a)-1.62)/.91)**2)
        arm_skin=.36*patch*end
        shoulder=.26*patch*C.smoothstep(.15,1.,t)
        neck=.62*C.smoothstep(1.44,1.52,p.z)*(1-shoulder-arm_skin)
        weights.append({'spine_03':1-shoulder-neck-arm_skin,'neck_01':neck,'clavicle_'+s:shoulder,'upperarm_'+s:arm_skin})
    bpy.context.view_layer.update()
    C.write_weights(ob,weights)
    ob.shape_key_add(name='Basis')
    for side,s in ((1,'L'),(-1,'R')):
        key=ob.shape_key_add(name='KGR_ShoulderLift_'+s)
        for i,v in enumerate(key.data):
            t=rows[(i%m)//n];a=aa[i%n]
            mask=C.smoothstep(.32,.96,t)*exp(-((a-side*1.37)/.44)**2)
            v.co.z+=.063*mask
            v.co.x+=side*.009*mask
            v.co.y+=.008*mask
    an=me.shape_keys.animation_data_create()
    for n,a,slot,fields in track:
        tr=an.nla_tracks.new();tr.name=n
        st=tr.strips.new(n,1,a);st.action_slot=slot
        for k,v in fields.items():setattr(st,k,v)
        tr.mute=True
    bpy.data.objects.remove(old,do_unlink=True)
    print('KGR_NEW_MANTLE',len(verts),len(faces),'3 sewn panels with bounded double-wall cloth',flush=True)
    return {'vertices':len(verts),'quads':len(faces),'panels':3,'shape_keys':2,
            'pattern':'asymmetric front leaves; stitched rear saddle; lined bound hem'}
