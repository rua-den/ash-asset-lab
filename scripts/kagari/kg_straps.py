"""One-sided thigh belts and a separately suspended hip pouch."""

import math

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import kg_common as C
import kg_outfit as O


def _box(bm, loc, rotation, size):
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(loc)
                          @ rotation.to_4x4() @ Matrix.Diagonal((*size, 1)))


def _ring(shell, hip, knee, z, extra, count=34):
    center = hip.lerp(knee, (z - hip.z) / (knee.z - hip.z))
    row = []
    for i in range(count):
        angle = 2 * math.pi * i / count
        normal = Vector((math.sin(angle), -math.cos(angle), 0))
        origin = center + normal * .22
        hit, _, _, _ = shell.ray_cast(origin, -normal, .235)
        if hit is None:
            raise ValueError(f"Thigh belt misses the trousers at z={z:.3f}, angle={angle:.2f}")
        row.append(hit + normal * extra)
    return row


def _pouch(rig, M):
    center_y, profile = rig.ring_profile(.98, bins=48)
    x, y, z = -profile[36][1] - .030, center_y - .034, .978
    rings = []
    for dz, width, depth in ((-.057,.016,.029),(-.046,.023,.039),(.019,.024,.041),(.044,.019,.038)):
        rings.append([Vector((x + width*sx, y + depth*sy, z + dz))
                      for sx,sy in ((.6,-1),(1,-.75),(1,.75),(.6,1),(-.6,1),(-1,.75),(-1,-.75),(-.6,-1))])
    body = C.loft(rings, closed=True, cap_first=True, cap_last=True, uv_scale=(1,.9))
    flap = []
    for dx,dz,width in ((.008,.049,.041),(-.014,.050,.043),(-.027,.040,.041),(-.032,.009,.033)):
        flap.append([Vector((x+dx, y + width*t, z+dz - .005*(1-t*t))) for t in (-1,-.5,0,.5,1)])
    cover = C.loft(flap, uv_scale=(.65,.5), flip=True)
    piping = C.tube(flap[-1], .00165, sides=5)
    C.box_uv(piping, 5)
    for face in piping.faces:
        face.material_index = 1
    loops = bmesh.new()
    for dy in (-.025,.023):
        _box(loops, Vector((x+.007,y+dy,z+.072)), Matrix.Identity(3), (.015,.014,.073))
    C.box_uv(loops, 5)
    lock = bmesh.new()
    rotation = Matrix.Rotation(math.pi/2, 4, 'Y')
    bmesh.ops.create_cone(lock, cap_ends=True, segments=12, radius1=.0055, radius2=.0044,
                         depth=.004, matrix=Matrix.Translation((x-.034,y,z+.012)) @ rotation)
    for f in lock.faces:
        f.material_index = 2
    kit = C.merge([body, cover, piping, loops, lock])
    center = Vector((x, y, z))
    twist = Matrix.Rotation(math.radians(26), 3, "Z")
    for v in kit.verts:
        v.co = center + twist @ (v.co - center)
    ob = C.make_object("K_Pouch", kit, M["leather"])
    ob.data.materials.append(M["bodice_side"])
    ob.data.materials.append(M["brass"])
    C.rig_object(ob, rig)
    C.formula_weights(ob, lambda co: C.blend_chain(co.z, [(.97,"pelvis"),(1.19,"spine_01")]))
    return ob


def build(rig, M, outfit):
    if outfit is None:
        mesh = O.body_shell(rig, O.TORSO_ARMS_LEGS, .0105, z=(.36,1.535), absx=.625)
    else:
        mesh = bmesh.new()
        mesh.from_mesh(outfit.data)
    bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if v.co.x > 0], context="VERTS")
    shell = BVHTree.FromBMesh(mesh)
    mesh.free()
    hip,knee = rig.bone("thigh_r")
    leather = []
    brass = bmesh.new()
    for height,width,slant in ((.826,.033,.008),(.707,.025,-.003)):
        lower, upper = [_ring(shell, hip, knee, height+dv, .006) for dv in (-width/2,width/2)]
        for lower_point,upper_point in zip(lower,upper):
            tilt = slant * (lower_point.x - hip.x) / .085
            lower_point.z += tilt
            upper_point.z += tilt
        leather.append(C.loft([lower,upper], closed=True, uv_scale=(1.7,.35)))
        for row in (lower, upper):
            finished = C.tube(row, .00155, sides=4, closed=True)
            C.box_uv(finished, 5)
            leather.append(finished)
        row = lower[len(lower) * 7 // 8].lerp(upper[len(upper) * 7 // 8], .5)
        face = Vector((-1,-1,0)).normalized()
        across = face.cross(Vector((0,0,1)))
        middle = row + face * .003
        corners = [middle + across*x + Vector((0,0,z)) for x,z in (
            (-.014,-.011),(.014,-.011),(.016,-.008),(.016,.008),
            (.014,.011),(-.014,.011),(-.016,.008),(-.016,-.008))]
        brass = C.merge([brass, C.tube(corners,.0021,sides=5,closed=True)])
    straps = C.make_object("K_LeatherRig", C.merge(leather), M["leather"])
    buckle = C.make_object("K_Hardware", brass, M["brass"])
    for ob in (straps, buckle):
        C.rig_object(ob, rig)
        C.transfer_weights(ob, rig)
    return [straps, buckle, _pouch(rig, M)]
