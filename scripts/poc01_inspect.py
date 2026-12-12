"""POC-01 step 1: inspect Quaternius Female base + UAL (mesh, skeleton, weights, materials, anim compat).

blender -b --factory-startup -P scripts/poc01_inspect.py -- --female <gltf> --ual <glb> --out <json>
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import labcommon as L  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
p = argparse.ArgumentParser()
p.add_argument("--female", required=True)
p.add_argument("--ual", required=True)
p.add_argument("--out", required=True)
a = p.parse_args(argv)

res = {"blender": bpy.app.version_string}

# ---- female base
L.reset()
objs = L.import_gltf(a.female)
skip = L.helper_objects()
meshes = [o for o in objs if o.type == "MESH" and o not in skip]
arms = [o for o in objs if o.type == "ARMATURE"]
res["female"] = {
    "objects": [(o.name, o.type) for o in objs],
    "armatures": len(arms),
    "meshes": [dict(L.mesh_stats(o), **L.weight_audit(o)) for o in meshes],
    "skeleton": L.skeleton_fingerprint(arms[0]) if arms else None,
    "bone_names": sorted(b.name for b in arms[0].data.bones) if arms else [],
    "materials": L.material_audit(),
    "actions_in_file": len(bpy.data.actions),
}
mn, mx = L.world_bbox(meshes)
res["female"]["height_m"] = round(mx.z - mn.z, 3)
female_bones = set(res["female"]["bone_names"])

# ---- UAL
L.reset()
objs = L.import_gltf(a.ual)
arms = [o for o in objs if o.type == "ARMATURE"]
ual_bones = {b.name for b in arms[0].data.bones} if arms else set()
acts = sorted(bpy.data.actions, key=lambda x: x.name)
# which action fcurve bone targets are missing on the female skeleton?
missing = set()
fcurve_count = 0
for act in acts:
    for fc in L.action_fcurves(act):
        fcurve_count += 1
        if fc.data_path.startswith('pose.bones["'):
            bn = fc.data_path.split('"')[1]
            if bn not in female_bones:
                missing.add(bn)
res["ual"] = {
    "armatures": len(arms),
    "bones": len(ual_bones),
    "skeleton": L.skeleton_fingerprint(arms[0]) if arms else None,
    "actions": len(acts),
    "action_names": [x.name for x in acts],
    "bones_equal_to_female": ual_bones == female_bones,
    "ual_only_bones": sorted(ual_bones - female_bones),
    "female_only_bones": sorted(female_bones - ual_bones),
    "action_fcurves_checked": fcurve_count,
    "action_bones_missing_on_female": sorted(missing),
    "meshes_in_ual_file": [o.name for o in objs if o.type == "MESH"],
}
res["skeleton_fingerprints_equal"] = (res["female"]["skeleton"]["sha256"] == res["ual"]["skeleton"]["sha256"])

os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
json.dump(res, open(a.out, "w", encoding="utf-8"), indent=2)
print("INSPECT_OK", a.out)
