"""Kagari E: densify the fringe. Run inside Blender on the imported B scene.
Duplicates each 27-vertex front fringe card twice (yaw +/-4 deg about the head
axis, pushed 1.2/2.4 mm behind, length x1.0/x0.9). Duplicates keep the card's
UVs and Head skin. The original mesh is kept as K_Hair_orig_backup (fake user).
"""
import bpy, bmesh, math
from mathutils import Matrix, Vector

LAYERS = ((+4.0, 0.0012, 1.0), (-4.0, 0.0024, 0.9))  # yaw deg, push behind (m), length scale
TOP = 1.776

def apply():
    h = bpy.data.objects["K_Hair"]; me = h.data
    bk = bpy.data.meshes.get("K_Hair_orig_backup")
    if not bk:
        bk = me.copy(); bk.name = "K_Hair_orig_backup"; bk.use_fake_user = True
    new = bk.copy(); h.data = new; bpy.data.meshes.remove(me); new.name = "K_Hair"; me = new
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = set(); fringe = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; cur = []; seen.add(v.index)
        while st:
            x = st.pop(); cur.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o.index not in seen: seen.add(o.index); st.append(o)
        if len(cur) == 27 and min(p.co.y for p in cur) < -0.07: fringe.append(cur)
    for verts in fringe:
        faces = list({f for v in verts for f in v.link_faces})
        for yaw, push, ls in LAYERS:
            dup = bmesh.ops.duplicate(bm, geom=faces)
            R = Matrix.Rotation(math.radians(yaw), 3, 'Z')
            for v in [g for g in dup["geom"] if isinstance(g, bmesh.types.BMVert)]:
                p = R @ v.co; p.z = TOP - (TOP - p.z) * ls
                p -= Vector((p.x, p.y, 0)).normalized() * push; v.co = p
    bm.to_mesh(me); bm.free(); me.update()
    return {"fringe_cards": len(fringe), "vertices": len(me.vertices)}
