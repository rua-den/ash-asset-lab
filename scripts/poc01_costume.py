"""POC-01: Kagari test costume on the REAL Quaternius Female base mesh (ASH), skeleton untouched.

Costume pieces are *derived from the base body mesh* (face subsets pushed out along normals),
so they inherit the exact skin weights of the original rig. A back shroud is a cloth strip whose
weights are transferred from the body. No primitive stands in for the character.

blender -b --factory-startup -P scripts/poc01_costume.py -- --female <gltf> --ual <glb> --out-dir output/poc01 --name kagari_poc01
"""
import argparse
import json
import math
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import labcommon as L  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--female", required=True)
p.add_argument("--ual", required=True)
p.add_argument("--out-dir", required=True)
p.add_argument("--name", default="kagari_poc01")
p.add_argument("--res", type=int, default=1024)
p.add_argument("--samples", type=int, default=24)
p.add_argument("--no-animations", action="store_true")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
a.out_dir = os.path.abspath(a.out_dir)
os.makedirs(a.out_dir, exist_ok=True)
P = {k: os.path.join(a.out_dir, f"{a.name}{v}") for k, v in {
    "blend": ".blend", "glb": ".glb", "metrics": "_metrics.json"}.items()}

# Kagari palette from ASH data/kagari.tres (crimson, bone, gold) + dark leather
PAL = {
    "crimson": (0.66, 0.07, 0.10, 1.0),
    "crimson_dark": (0.38, 0.04, 0.07, 1.0),
    "bone": (0.88, 0.84, 0.76, 1.0),
    "gold": (0.90, 0.68, 0.22, 1.0),
    "leather": (0.20, 0.13, 0.10, 1.0),
}

metrics = {"blender": bpy.app.version_string, "steps": {}, "errors": [], "pieces": {}, "renders": []}


def step(name, fn):
    t0 = time.perf_counter()
    try:
        r = fn()
        metrics["steps"][name] = {"seconds": round(time.perf_counter() - t0, 3), "ok": True}
        return r
    except Exception as e:  # noqa: BLE001
        metrics["steps"][name] = {"seconds": round(time.perf_counter() - t0, 3), "ok": False}
        metrics["errors"].append({"step": name, "error": repr(e), "trace": traceback.format_exc()[-1500:]})
        return None


def mat(name, key, rough=0.7, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    # PAL values are sRGB (as in ASH .tres files); Principled expects linear
    lin = [(c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in PAL[key][:3]]
    b.inputs["Base Color"].default_value = (*lin, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.use_backface_culling = False  # single-sided shells -> exported as doubleSided
    return m


# ---------------------------------------------------------------- piece builder
def make_piece(name, body, groups, zrange, offset, material, extra=None, smooth_iter=2, peak=None):
    """Copy of `body`, whole surface pushed out along welded normals, then cut to a region:
    clean z-plane bisects + smoothed bone-weight membership (sum of weights of `groups`).
    Weights are inherited from the base mesh (bisect interpolates them)."""
    me = body.data.copy()
    ob = body.copy()
    ob.data = me
    ob.name = me.name = name
    bpy.context.scene.collection.objects.link(ob)
    for uv in list(me.uv_layers):
        me.uv_layers.remove(uv)  # flat colours; no UV needed, lets us weld seams
    names = {vg.index: vg.name for vg in ob.vertex_groups}
    gidx = {i for i, n in names.items() if n in groups}
    bm = bmesh.new()
    bm.from_mesh(me)
    dl = bm.verts.layers.deform.active
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.normal_update()
    nrm = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts:
        v.co += nrm[v] * offset
    for _ in range(smooth_iter):  # light Laplacian relax to hide base-mesh detail
        newpos = {}
        for v in bm.verts:
            nb = [e.other_vert(v).co for e in v.link_edges]
            if nb:
                newpos[v] = v.co.lerp(sum(nb, Vector()) / len(nb), 0.5)
        for v, c in newpos.items():
            v.co = c
    if zrange:
        lo, hi = zrange
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, lo), plane_no=(0, 0, 1), clear_inner=True)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, hi), plane_no=(0, 0, 1), clear_outer=True)

    def memb(v):
        return sum(w for g, w in v[dl].items() if g in gidx)

    def keep(f):
        m = [memb(v) for v in f.verts]
        c = f.calc_center_median()
        return min(m) >= 0.12 and sum(m) / len(m) >= 0.5 and (extra(c) if extra else True)

    kill = [f for f in bm.faces if not keep(f)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    if peak:
        peak(bm)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(material)
    me.update()
    return ob


def head_stats(body):
    names = {vg.index: vg.name for vg in body.vertex_groups}
    pts = [v.co for v in body.data.vertices if v.groups and
           names[max(v.groups, key=lambda g: g.weight).group] == "Head"]
    return (min(c.x for c in pts), max(c.x for c in pts), min(c.y for c in pts), max(c.y for c in pts),
            min(c.z for c in pts), max(c.z for c in pts))


def build_cape(body, arm, material):
    """Back shroud: a cloth strip hung from the shoulders. Weights are transferred from the body
    (nearest vertex), then leg weights are folded into the pelvis so it does not tear when legs move."""
    cols, rows = 14, 18
    z_top, z_bot = 1.44, 0.50
    verts, faces = [], []
    for j in range(rows + 1):
        t = j / rows
        z = z_top + (z_bot - z_top) * t
        half = 0.17 + 0.20 * t
        for i in range(cols + 1):
            s = i / cols
            x = -half + 2 * half * s
            # back of body is +Y; hang away from the body progressively; curve in X
            y = 0.115 + 0.05 + 0.20 * t * t - 0.035 * (1 - (2 * s - 1) ** 2) * (1 - t)
            verts.append((x, y, z))
    for j in range(rows):
        for i in range(cols):
            k = j * (cols + 1) + i
            faces.append((k, k + 1, k + cols + 2, k + cols + 1))
    me = bpy.data.meshes.new("KagariShroud")
    me.from_pydata(verts, [], faces)
    me.update()
    for f in me.polygons:
        f.use_smooth = True
    ob = bpy.data.objects.new("KagariShroud", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = arm
    for vg in body.vertex_groups:
        ob.vertex_groups.new(name=vg.name)
    dt = ob.modifiers.new("wt", "DATA_TRANSFER")
    dt.object = body
    dt.use_vert_data = True
    dt.data_types_verts = {"VGROUP_WEIGHTS"}
    dt.vert_mapping = "NEAREST"
    dt.layers_vgroup_select_src = "ALL"
    dt.layers_vgroup_select_dst = "NAME"
    bpy.context.view_layer.objects.active = ob
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier="wt")
    # fold leg weights into pelvis, then normalise
    leg = {vg.index for vg in ob.vertex_groups if vg.name.startswith(("thigh", "calf", "foot", "ball"))}
    pel = ob.vertex_groups["pelvis"]
    for v in ob.data.vertices:
        add = 0.0
        for g in list(v.groups):
            if g.group in leg:
                add += g.weight
                ob.vertex_groups[g.group].remove([v.index])
        if add:
            pel.add([v.index], add, "ADD")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    me.materials.append(material)
    return ob


# ---------------------------------------------------------------- preview
def setup_scene():
    sc = bpy.context.scene
    engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = a.res
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = a.samples
    for h in L.helper_objects():
        h.hide_render = True
    sc.world = sc.world or bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.16, 0.16, 0.18, 1)
    bg.inputs[1].default_value = 0.7

    def light(kind, loc, energy, name, size=None):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        if size and kind == "AREA":
            d.size = size
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        direction = Vector((0, 0, 0.95)) - Vector(loc)
        o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    light("SUN", (-2, -3, 4), 2.6, "Key")
    light("AREA", (3, -2.5, 1.5), 260, "Fill", 3)
    light("SUN", (2, 3, 3), 1.8, "BackKey")
    light("AREA", (-3, 2.5, 2), 220, "BackFill", 3)
    cd = bpy.data.cameras.new("Cam")
    cd.lens = 70
    cam = bpy.data.objects.new("Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam


VIEWS = {  # direction the camera sits at (character faces -Y)
    "front": Vector((0, -1, 0.05)),
    "side": Vector((1, 0, 0.05)),
    "back": Vector((0, 1, 0.05)),
    "iso": Vector((-0.75, -0.8, 0.55)),
}


def render_view(tag, view, dist=4.3, target=Vector((0, 0.0, 0.93))):
    sc = bpy.context.scene
    cam = sc.camera
    cam.location = target + VIEWS[view].normalized() * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    path = os.path.join(a.out_dir, f"{a.name}_{tag}.png")
    sc.render.filepath = path
    t0 = time.perf_counter()
    res = bpy.ops.render.render(write_still=True)
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        raise RuntimeError(f"render produced no file: {path} (operator returned {res})")
    metrics["renders"].append({"file": os.path.basename(path), "seconds": round(time.perf_counter() - t0, 2)})
    return path


# ---------------------------------------------------------------- animation
def attach_ual_actions(arm, ual_path):
    """Import UAL, move its 45 actions onto the Female armature as NLA tracks (name-matched), drop UAL rig."""
    before_o = set(bpy.data.objects)
    before_a = set(bpy.data.actions)
    L.import_gltf(ual_path)
    new_objs = [o for o in bpy.data.objects if o not in before_o]
    acts = [x for x in bpy.data.actions if x not in before_a]
    arm.animation_data_create()
    ok = 0
    for act in sorted(acts, key=lambda x: x.name):
        act.use_fake_user = True
        tr = arm.animation_data.nla_tracks.new()
        tr.name = act.name
        st = tr.strips.new(act.name, 1, act)
        if hasattr(st, "action_slot") and act.slots:
            st.action_slot = act.slots[0]
        tr.mute = True  # static previews must show the rest pose; unmuted only for export
        ok += 1
    for o in new_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    return {"actions_attached": ok, "actions": [x.name for x in acts]}


def pose_with_action(arm, name, frame):
    for tr in arm.animation_data.nla_tracks:
        tr.mute = tr.name != name
    bpy.context.scene.frame_set(frame)


# ---------------------------------------------------------------- main
def main():
    L.reset()
    objs = L.import_gltf(a.female)
    arm = next(o for o in objs if o.type == "ARMATURE")
    body = next(o for o in objs if o.name == "Superhero_Female")
    fp_before = L.skeleton_fingerprint(arm)
    metrics["skeleton_before"] = fp_before
    metrics["base_mesh"] = dict(L.mesh_stats(body), name=body.name)

    step("setup_scene", setup_scene)
    # BEFORE render (base, front) for comparison
    step("render_base_front", lambda: render_view("base_front", "front"))

    hx0, hx1, hy0, hy1, hz0, hz1 = head_stats(body)
    metrics["head_bbox"] = [round(v, 3) for v in (hx0, hx1, hy0, hy1, hz0, hz1)]
    depth = hy1 - hy0
    hood_top = hz1

    m_cloth = mat("K_Crimson", "crimson", 0.75)
    m_cloth2 = mat("K_CrimsonDark", "crimson_dark", 0.8)
    m_leather = mat("K_Leather", "leather", 0.55)
    m_bone = mat("K_Bone", "bone", 0.85)
    m_gold = mat("K_Gold", "gold", 0.35, 0.9)

    TORSO = {"spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "pelvis"}
    pieces = {}
    yc = (hy0 + hy1) / 2

    def hood_peak(bm):  # pull the back of the hood down/back into a soft drape
        for v in bm.verts:
            if v.co.y > yc:
                t = min(1.0, (v.co.y - yc) / (depth / 2))
                v.co.y += 0.045 * t
                v.co.z -= 0.05 * t * t

    def face_opening(co):  # carve the face opening of the hood (front is -Y)
        in_open = (co.y < hy0 + 0.42 * depth and co.z < hood_top - 0.075 and abs(co.x) < 0.095)
        return not in_open

    pieces["hood"] = step("hood", lambda: make_piece("K_Hood", body, {"Head"}, (hz0 + 0.03, 9), 0.040, m_cloth,
                                                    extra=face_opening, peak=hood_peak))
    pieces["mantle"] = step("mantle", lambda: make_piece(
        "K_Mantle", body, {"clavicle_l", "clavicle_r", "neck_01", "spine_03", "spine_02"}, (1.30, 1.62), 0.034, m_cloth2))
    pieces["jerkin"] = step("jerkin", lambda: make_piece(
        "K_Jerkin", body, TORSO | {"spine_03"}, (1.06, 1.40), 0.014, m_leather))
    pieces["belt"] = step("belt", lambda: make_piece(
        "K_Belt", body, TORSO, (0.97, 1.06), 0.024, m_gold, smooth_iter=1))
    pieces["sleeves"] = step("sleeves", lambda: make_piece(
        "K_Sleeves", body, {"upperarm_l", "upperarm_r", "clavicle_l", "clavicle_r"}, None, 0.012, m_cloth,
        extra=lambda c: abs(c.x) > 0.10))
    pieces["wraps"] = step("wraps", lambda: make_piece(
        "K_ForearmWraps", body, {"lowerarm_l", "lowerarm_r"}, (-9, 9), 0.011, m_bone))
    pieces["trousers"] = step("trousers", lambda: make_piece(
        "K_Trousers", body, TORSO | {"thigh_l", "thigh_r", "calf_l", "calf_r"}, (0.28, 0.97), 0.010, m_leather))
    pieces["boots"] = step("boots", lambda: make_piece(
        "K_Boots", body, {"calf_l", "calf_r", "foot_l", "foot_r", "ball_l", "ball_r"}, (-9, 0.42), 0.016, m_leather))
    pieces["shroud"] = step("shroud", lambda: build_cape(body, arm, m_cloth))

    for k, ob in pieces.items():
        if ob is not None:
            metrics["pieces"][k] = dict(L.mesh_stats(ob), weight=L.weight_audit(ob))

    fp_after = L.skeleton_fingerprint(arm)
    metrics["skeleton_after"] = fp_after
    metrics["skeleton_unchanged_in_blender"] = fp_after == fp_before

    # UAL animation retarget (by bone name)
    if not a.no_animations:
        metrics["ual"] = step("attach_ual", lambda: attach_ual_actions(arm, a.ual))

    step("save_blend", lambda: bpy.ops.wm.save_as_mainfile(filepath=P["blend"]))
    for v in ("front", "side", "back", "iso"):
        step(f"render_{v}", lambda v=v: render_view(v, v))
    if not a.no_animations and metrics.get("ual"):
        for tag, clip, fr in (("pose_sword", "Sword_Attack", 14), ("pose_spell", "Spell_Simple_Shoot", 12)):
            def doit(tag=tag, clip=clip, fr=fr):
                pose_with_action(arm, clip, fr)
                return render_view(tag, "iso")
            step(f"render_{tag}", doit)
        for tr in arm.animation_data.nla_tracks:
            tr.mute = False

    def export():
        bpy.ops.export_scene.gltf(
            filepath=P["glb"], export_format="GLB", export_apply=False, export_skins=True,
            export_animations=not a.no_animations, export_animation_mode="NLA_TRACKS",
            export_image_format="AUTO", use_selection=False)
    step("export_glb", export)

    for k in ("blend", "glb"):
        metrics[f"{k}_bytes"] = os.path.getsize(P[k]) if os.path.exists(P[k]) else None
    json.dump(metrics, open(P["metrics"], "w", encoding="utf-8"), indent=2)
    print("POC01_RESULT", "OK" if not metrics["errors"] else "ERRORS", len(metrics["errors"]))


t_all = time.perf_counter()
main()
metrics["total_seconds"] = round(time.perf_counter() - t_all, 2)
json.dump(metrics, open(P["metrics"], "w", encoding="utf-8"), indent=2)
sys.exit(1 if metrics["errors"] else 0)
