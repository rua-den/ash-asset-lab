"""Artist's second pass on #9's rest pose, run *in a live GUI session*.

The head & ear side curves are in mm in the imported B coordinate system.
The artist's sight line is -Y, +Z up. No projected reference, gear changes,
modifiers, new armature or animation baking.
"""
import bpy
import bmesh
import math
import random

from mathutils import Vector
import numpy as np


def smooth(lo, hi, x):
    t = min(1., max(0., (x-lo)/(hi-lo)))
    return t*t*(3.-2.*t)


def pbr(mat):
    return next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def base(name):
    ob = bpy.data.objects[name]
    key = 'frame_source_' + name
    ns = bpy.app.driver_namespace
    if key not in ns:
        ns[key] = ob.data.copy()
    return ob, ns[key]


def restyle():
    hair, src = base('K_Hair')
    bm = bmesh.new()
    bm.from_mesh(src)
    # Keep the existing shaped crown; replace the front chop & side spikes.
    seen = set()
    old = []
    for v in bm.verts:
        if v in seen:
            continue
        todo = [v]
        seen.add(v)
        group = []
        while todo:
            p = todo.pop()
            group.append(p)
            for e in p.link_edges:
                q = e.other_vert(p)
                if q not in seen:
                    seen.add(q)
                    todo.append(q)
        if len(group) <= 30 and min(p.co.y for p in group) < .025:
            old.extend(group)
    bmesh.ops.delete(bm, geom=old, context='VERTS')
    # Explicitly keep each strand on the original head joint. Reuse stock
    # 5 x 9 grid UVs so a glTF skin/UV pair can be traced back to exact B.
    head = src.vertices[0].groups[0].group
    uv = bm.loops.layers.uv.active
    sk = bm.verts.layers.deform.verify()
    cuts = [0., .2, .5, .8, 1.]
    rnd = random.Random(315)

    def lock(guide, width, side, depth=2., trailing=1., twist=0.):
        def pt(t):
            a, b, c, d = (Vector(q) for q in guide)
            m = 1-t
            return a*m**3 + b*(3*t*m*m) + c*(3*t*t*m) + d*t**3
        rows = []
        for i in range(9):
            t = i/8.
            p = pt(t)
            tangent = (pt(t+.002) - pt(t-.002)).normalized()
            axis = Vector((side + twist*(t-.5), -1., .06)).normalized()
            span = tangent.cross(axis).normalized()
            normal = span.cross(tangent).normalized()
            factor = (.89+.11*math.sin(math.pi*t)) * (1-.986*t**trailing)
            row = []
            for j, u in enumerate(cuts):
                s = u*2-1
                pos = p + span * (s*width*.5*factor)
                pos += normal * ((1-s*s)*depth*factor)
                v = bm.verts.new(pos*.001)
                v[sk][head] = 1.
                row.append(v)
            rows.append(row)
        for i in range(8):
            for j in range(4):
                seq = [(i,j), (i,j+1), (i+1,j+1), (i+1,j)]
                f = bm.faces.new([rows[r][c] for r,c in seq])
                f.smooth = True
                for loop, (r, c) in zip(f.loops, seq):
                    loop[uv].uv = (cuts[c], 1.-r/8.)

    # Root, bend and tip in the front elevation. One longer asymmetric
    # forelock, lighter gaps above brows, inward wisps over the cheek.
    front = [
        (-41,-60,-67,-63,1636,22), (-36,-51,-54,-55,1654,19),
        (-33,-48,-50,-46,1673,20), (-29,-42,-38,-43,1676,20),
        (-22,-22,-28,-39,1671,16), (-17,-17,-19,-22,1682,17),
        (-14,-13,-12,-14,1676,19), (-8,-13,-7,-6,1665,13),
        (4,2,-2,1,1676,22), (8,19,16,-3,1654,26),
        (18,28,18,5,1669,21), (18,24,32,21,1679,18),
        (25,41,38,33,1676,20), (34,50,43,47,1677,19),
        (40,49,59,51,1664,21), (51,65,72,58,1644,21)]
    for j, (a,b,c,d,z,w) in enumerate(front):
        # Rounded trajectory avoids flattening the temples into a sheet.
        layer = (j%3)*2 + (5 if j == 9 else 0)
        curve = [(a,-60+.006*a*a,1760),
                 (b,-111+.006*b*b-layer,1736),
                 (c,-106+.006*c*c-layer,z+21),
                 (d,-95+.006*d*d-layer*.6,z)]
        lock(curve,w,d/110.,2.3,2.0,.14)
        shift = (-1 if d < 0 else 1)*w*.23
        fine = [(x+shift,y-2,z+rnd.uniform(-7,4)) for x,y,z in curve]
        lock(fine, w*.20,d/105.,.7,1.6)
    for sign in (-1,1):
        # Dense underlayer behind ear and neck, overlapping the contour of
        # the skull in plan. Top stays inside the hood even at 39 degrees.
        for i in range(10):
            q = i/9.
            guide = [(sign*(56+19*q),-32+95*q,1725),
                     (sign*(75+16*q),-58+114*q,1665),
                     (sign*(79-11*q),-51+103*q,1584),
                     (sign*(41+rnd.uniform(-7,10)),-5+78*q,1532+rnd.uniform(-5,11))]
            lock(guide,40,sign*(.5+1.7*q),2.6,2.1)
        # Distinct sweeping cheek, temple and tucked-back ear contours.
        guides = [
            ((40,-53,1748),(67,-86,1707),(66,-84,1650),(54,-73,1629),20),
            ((46,-53,1745),(69,-81,1694),(74,-72,1634),(61,-63,1615),23),
            ((53,-53,1736),(77,-71,1678),(84,-59,1629),(57,-57,1599),22),
            ((58,-49,1730),(79,-70,1674),(70,-54,1614),(91,-56,1602),23),
            ((53,-42,1725),(84,-60,1671),(87,-59,1618),(66,-58,1585),21),
            ((57,-42,1710),(83,-58,1662),(75,-51,1611),(58,-44,1573),23),
            ((60,-35,1713),(95,-52,1630),(72,-42,1620),(96,-39,1583),20),
            ((66,-28,1716),(87,-39,1638),(85,-43,1589),(61,-19,1562),25),
            ((64,-20,1707),(93,-41,1646),(83,-28,1607),(72,-17,1541),26),
            ((65,-15,1708),(94,-12,1648),(92,-16,1580),(86,4,1559),25)]
        for j, (*g,w) in enumerate(guides):
            curve=[(sign*x,y,z + rnd.uniform(-5,5)) for x,y,z in g]
            lock(curve,w,sign*(.24+j*.08),2.8,2.3,.3*sign)
            fine=[(x+sign*rnd.uniform(-2,4),y-2,z+rnd.uniform(-8,4)) for x,y,z in curve]
            lock(fine,w*.31,sign*(.66+j*.12),.81,1.5)
    # Keep the rear scalp strokes away from the shell at the temples.
    for v in bm.verts:
        x, y, z = v.co*1000
        q = smooth(16,56,y)*smooth(1640,1700,z)
        v.co.x *= (1-.078*q)
        v.co.y -= .004*q
    bm.normal_update()
    me = src.copy()
    me.name = 'Kagari_Swept_Bob'
    bm.to_mesh(me)
    bm.free()
    if 'custom_normal' in me.attributes:
        me.attributes.remove(me.attributes['custom_normal'])
    prev = hair.data
    hair.data = me
    if prev.users == 0:
        bpy.data.meshes.remove(prev)
    me.update()
    pbr(me.materials[0]).inputs['Roughness'].default_value = .57
    assert hair.vertex_groups['Head'].index == head
    assert all(len(v.groups)==1 and v.groups[0].group==head and v.groups[0].weight==1 for v in me.vertices)
    print('Swept hair',len(me.vertices),len(me.polygons))


def tint(src, name, factor):
    mat = bpy.data.materials.get(name)
    if mat:
        mul = mat.node_tree.nodes['FrameTint']
    else:
        mat = src.copy()
        mat.name = name
        tree = mat.node_tree
        color = pbr(mat).inputs['Base Color']
        original = color.links[0].from_socket
        mul = tree.nodes.new('ShaderNodeMix')
        mul.name = 'FrameTint'
        mul.data_type = 'RGBA'
        mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = 1.
        tree.links.new(original,mul.inputs[6])
        tree.links.new(mul.outputs[2],color)
    mul.inputs[7].default_value = (*factor,1.)
    return mat


def arch():
    hood, src = base('K_Hood')
    # Retain all vertices and skinning. Pull the brow out forward, soften
    # its reverse kink at the temple and raise crown above the brow.
    zkeys = [1480,1517,1542,1567,1594,1621,1649,1676,1700,1720,1737,1751,1762,1771,1773]
    left = [34,18,2,-17,-38,-58,-60,-53,-63,-71,-76,-81,-92,-106,-109]
    right = [43,30,18,-1,-22,-42,-45,-39,-50,-60,-67,-74,-87,-104,-109]
    target = [35,-4,-30,-49,-60,-70,-82,-94,-105,-115,-124,-130,-134,-136,-137]
    for a, b in zip(src.vertices, hood.data.vertices):
        x,y,z = a.co*1000
        w = smooth(1495,1575,z)
        center = .5+.5*max(-1.,min(1.,x/45))
        edge = np.interp(z,zkeys,left)*(1-center)+np.interp(z,zkeys,right)*center
        f = w*(1-smooth(edge,80,y))
        arch = smooth(1670,1770,z)
        u = min(1.,max(0.,(y+112)/120))
        b.co = Vector((x*(1+w*(.047+.047*math.cos((z-1570)*.023))),
                       y+f*(np.interp(z,zkeys,target)-edge),
                       z+22*smooth(1690,1790,z)*u-18*arch*(1-u)))*.001
    hood.data.materials[0] = tint(src.materials[0],'KGR_Frame_Oxblood',(.59,.31,.25))
    hood.data.materials[1] = tint(src.materials[1],'KGR_Frame_Shade',(.105,.048,.031))
    hood.data.materials[3] = tint(src.materials[3],'KGR_Frame_Piping',(.65,.17,.13))
    seam = pbr(hood.data.materials[3])
    for index,v in [(1,0.),(2,.86)]:
        slot = seam.inputs[index]
        for link in list(slot.links):
            hood.data.materials[3].node_tree.links.remove(link)
        slot.default_value = v
    hood.data.update()


def profile():
    # Source B is retained in its own scene during review. Its coincident
    # UV seam pairs must share the deformation, not be smoothed separately.
    ref = next(o for o in bpy.data.scenes['B'].objects if o.name.startswith('Superhero_Female'))
    skin, src = base('Superhero_Female')
    assert len(ref.data.vertices) == len(src.vertices)
    assert max((a.co-b.co).length for a,b in zip(ref.data.vertices,src.vertices)) < .008
    seams = {}
    for name in ('Superhero_Female', 'Eyebrows', 'Eyes'):
        obj, old = base(name)
        for a, b in zip(old.vertices,obj.data.vertices):
            x,y,z = a.co*1000
            if z < 1501:
                continue
            r = abs(x)
            if name=='Superhero_Female':
                ref_v = ref.data.vertices[a.index]
                if 1.5 < ref_v.co.z < 1.62 and ref_v.co.y < 0:
                    seams.setdefault(tuple(round(n,5) for n in ref_v.co),[]).append(b)
                # Reduce the pursed mouth, keep the nose tip & cupids bow.
                lip = math.exp(-((z-1588)/15)**2-(r/21)**2)*smooth(-72,-91,y)
                x *= 1-.063*math.exp(-((z-1589)/15)**2)*smooth(-64,-79,y)*(1-smooth(19,36,r))
                y += .22*lip
                z += .14*lip
                x *= 1-.037*math.exp(-((z-1613)/14)**2)*smooth(-78,-98,y)
            if name=='Eyebrows' and z>1668:
                w = smooth(54,9,r)
                z -= 1.25*w
                z += min(1.,max(-1.,(z-1675)*.17))*.7*w
                if x<0:
                    z += 1.35*smooth(10,29,r)
            elif name!='Eyes':
                # Open the upper lid and the connected lash line together.
                k = math.exp(-((r-33)/19)**4)*smooth(1655,1660,z)*(1-smooth(1664,1672,z))
                z += .84*k*smooth(-48,-63,y)
            b.co = Vector((x,y,z))*.001
        obj.data.update()
    brow = bpy.data.materials['MI_Hair_2']
    brow.node_tree.nodes.get('Mix').inputs[7].default_value=(.012,.007,.006,1.)
    pbr(brow).inputs['Roughness'].default_value=.64
    count = 0
    for vs in seams.values():
        if len(vs)>1:
            avg = sum((v.co for v in vs),Vector())/len(vs)
            for v in vs:
                v.co = avg
            count += 1
    skin.data.update()
    print('B jaw duplicate groups synchronized:',count)


def paint():
    # Local albedo of the model only, not a correction on evidence frames.
    ns = bpy.app.driver_namespace
    def pixels(name):
        im = bpy.data.images[name]
        w,h = im.size
        key = 'frame_' + name
        if key not in ns:
            ns[key] = np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1].copy()
        return im,ns[key].copy()
    skin, data = pixels('Kagari_DF_FacialAlbedo')
    patch = data[100:720,:760,:3]
    y,x = np.mgrid[100:720,:760]
    def g(x0,y0,rx,ry):
        return np.exp(-(((x-x0)/rx)**2+((y-y0)/ry)**2))[...,None]
    mask = (np.clip((y-100)/32,0,1)*np.clip((720-y)/55,0,1)*np.clip((760-x)/65,0,1))[...,None]
    shade = g(376,230,276,119)*.34 + g(376,413,271,245)*.13
    for s in [-1,1]:
        shade += g(376+s*103,358,62,30)*.12
        shade += g(376+s*150,358,28,19)*.12
        shade += g(376+s*197,414,53,88)*.27
        shade += g(376+s*25,468,11,8)*.44
        shade += g(376+s*60,544,14,10)*.32
    work = patch*(1-shade.clip(0,.83)*np.array([.89,1.17,1.22]))
    lip = np.clip(g(376,536,59,21)*1.57,0,1)
    work *= 1-lip*np.array([.25,.48,.47])
    work *= 1-g(376,537,55,4)*np.array([.62,.76,.74])
    # Fine variations in rough skin tone break up the flat cheek.
    grain = np.random.default_rng(42).normal(0,.027,y.shape)[...,None]
    work *= 1+grain*g(376,436,231,172)
    patch += (work-patch)*mask
    skin.pixels.foreach_set(data[::-1].ravel())
    skin.update()
    eyes, eye = pixels('Kagari_DF_BrownEye')
    ey,ex=np.mgrid[:256,:256]
    rho=np.hypot(ex-126.6,ey-127.7)
    iris=np.clip((29-rho)/3,0,1)[...,None]
    ep=eye[...,:3]
    ep *= 1-iris*np.array([.31,.44,.49])
    ep *= 1-(1-iris)*.17
    ep *= 1-np.exp(-((rho-25)/2.2)**2)[...,None]*.51
    small = np.exp(-(((ex-132)/2.6)**2+((ey-121)/2.4)**2))[...,None]
    ep += (1-ep)*small*.8
    eyes.pixels.foreach_set(eye[::-1].ravel())
    eyes.update()


def apply():
    profile()
    paint()
    restyle()
    arch()
    bpy.context.view_layer.update()


apply()
