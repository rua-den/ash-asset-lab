"""Three rendered face trials using the audited hood opening."""
import math

import bmesh
import bpy
from mathutils import Vector

import kg_common as K
import kg_hair
import kg_materials as KM

from bind import smooth


def remove_faces(obj, predicate):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    discard = [f for f in bm.faces if predicate(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=discard, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def opening(p):
    x, y, z = p
    w = 0.065 + 0.024 * smooth(1.468, 1.552, z) - 0.036 * smooth(1.618, 1.682, z)
    return 1.461 < z < 1.669 and abs(x - 0.016) < w and y < -0.073


def transformed(point):
    x, y, z = point
    return Vector((0.016 + 0.91 * x, -0.080 + 0.88 * y, 1.600 + 0.86 * (z - 1.655)))


def head_objects(body, eyes, brows, hair, *, fresh=False):
    KM.retune_skin_and_brows()
    remove_faces(body, lambda p: p.z < 1.475)
    body.name = "Kagari fitted face and neck"
    eyes.name = "Kagari paired eyeballs"
    brows.name = "Kagari eyebrows"
    for obj in [body, eyes, brows, hair]:
        obj.parent = None
        obj.modifiers.clear()
        obj.vertex_groups.clear()
        for vertex in obj.data.vertices:
            p = vertex.co
            if obj == body or obj == eyes or obj == brows:
                # Keep the eyes and sockets in register while tapering the lower jaw.
                p.x *= 1 - 0.06 * (1 - smooth(1.555, 1.635, p.z))
                if obj == body and p.y < -0.07:
                    mouth = math.exp(-((p.z - 1.592) / 0.020) ** 2 - (p.x / 0.042) ** 2)
                    chin = math.exp(-((p.z - 1.553) / 0.017) ** 2 - (p.x / 0.040) ** 2)
                    p.y += 0.005 * mouth - 0.003 * chin
            if obj == brows:
                arch = 1.666 + 0.010 * math.exp(-((abs(p.x) - 0.040) / 0.019) ** 2)
                p.z = arch + (p.z - arch) * 0.46
                p.y += 0.001
            vertex.co = transformed(p)
        obj.data.update()
    if fresh:
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bmesh.ops.holes_fill(bm, edges=[edge for edge in bm.edges if edge.is_boundary], sides=0)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(body.data)
        bm.free()
        # An independent mesh generated from the conformed sculpt surface. This
        # trial deliberately tests whether losing the donor eyelid loops pays off.
        remesh = body.modifiers.new("Independent surface reconstruction", "REMESH")
        remesh.mode = "VOXEL"
        remesh.voxel_size = 0.0033
        remesh.use_smooth_shade = True
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=remesh.name)
        body.data.materials.clear()
        body.data.materials.append(KM.make_material("Trial C ungilded skin", "#BE9078", 0.65))
    return [body, eyes, brows, hair]


def build_hair(arm, body, directory):
    material = KM.make_material(
        "Kagari black swept hair", rough=0.67,
        color_img=KM.save_image("hair_strands", KM.hair_albedo("#211D24"), str(directory), "sRGB"),
    )
    rig = K.Rig(arm, body)
    meshes = [kg_hair.cap(rig, cols=28, rows=8)]
    # Sweep broad lock groups from a left part. A rounded transverse section
    # and collapsed tips keep them readable in profile and close-up.
    for az, end_az, final_el, width in (
        (-0.98, -1.15, -17, 0.032), (-0.74, -0.98, 13, 0.036),
        (-0.56, -0.30, 18, 0.040), (-0.41, 0.11, 20, 0.042),
        (-0.20, 0.48, 17, 0.044), (0.05, 0.76, 14, 0.045),
        (0.28, 1.03, 10, 0.039), (0.50, 1.24, -12, 0.034),
        (0.84, 1.43, -29, 0.035), (-1.3, -1.5, -28, 0.029),
    ):
        rows = []
        for i in range(11):
            t = i / 10
            a = az + (end_az - az) * t ** 1.16
            el = math.radians(52 * (1 - t) + final_el * t)
            point, normal = kg_hair.skull_point(rig, a, el, 0.011 + 0.004 * math.sin(t * math.pi))
            if point is None:
                break
            centerline, _ = kg_hair.skull_point(rig, a + 0.009, el - 0.012, 0.013)
            lateral = (centerline - point).cross(normal).normalized() if centerline else Vector((1, 0, 0))
            half_width = width * (0.38 + 0.62 * math.sin(math.pi * t)) * (1 - 0.98 * t ** 3) / 2
            rows.append([point + lateral * half_width * u
                         + normal * (1 - u * u) * 0.004 * math.sin(math.pi * t)
                         for u in (-1, -0.67, -0.33, 0, 0.33, 0.67, 1)])
        if len(rows) == 11:
            meshes.append(K.loft(rows))
    return K.make_object("Kagari swept bangs and jaw layers", K.merge(meshes), material)


def repair_existing(mesh, eyes, brows):
    material = KM.make_material("Trial A repaired skin", "#BF9484", 0.67)
    mesh.data.materials.append(material)
    index = len(mesh.data.materials) - 1
    for polygon in mesh.data.polygons:
        p = polygon.center
        if opening(p) and p.z < 1.668:
            polygon.material_index = index
    for vertex in mesh.data.vertices:
        p = vertex.co
        if not opening(p):
            continue
        x, z = p.x - 0.016, p.z
        nose = math.exp(-(x / 0.013) ** 2 - ((z - 1.573) / 0.034) ** 2)
        lips = math.exp(-(x / 0.028) ** 2 - ((z - 1.539) / 0.009) ** 2)
        p.y -= nose * 0.010 + lips * 0.003
    for obj in (eyes, brows):
        obj.parent = None
        obj.modifiers.clear()
        obj.vertex_groups.clear()
        for vertex in obj.data.vertices:
            vertex.co = transformed(vertex.co)
            vertex.co.y -= 0.012
    return [eyes, brows]

def build_neck_wrap():
    rows = []
    for z, rx, ry in ((1.429, 0.087, 0.076), (1.441, 0.078, 0.071),
                      (1.450, 0.071, 0.065), (1.463, 0.064, 0.061),
                      (1.470, 0.059, 0.057), (1.465, 0.055, 0.054)):
        rows.append([Vector((0.016 + rx * math.sin(angle), -0.075 - ry * math.cos(angle),
                             z - 0.012 * math.cos(angle)))
                     for angle in (2 * math.pi * i / 28 for i in range(28))])
    mat = KM.make_material("Kagari charcoal neck binding", "#302834", 0.91)
    return K.make_object("Kagari inner neck wrap", K.loft(rows, closed=True), mat)
