"""Independent rig/skin validator for exported GLB (pure stdlib; no Blender).

    python -I scripts/validate_rig.py <exported.glb> --original <Superhero_Female_FullBody.gltf> [--json out.json]

Checks (all computed from the files, not from Blender's own report):
  1. Skeleton unchanged: every ORIGINAL joint exists in the export with the same parent and the
     same world-space position (tolerance --tol metres, default 1e-3); extra joints are reported.
  2. Skinning: for every skinned primitive, JOINTS_0 indices are inside the skin's joint list and
     WEIGHTS_0 sum to ~1 per vertex; counts unweighted vertices.
  3. Animations: every channel targets an existing node; counts clips and channels targeting
     joints that do not exist in the original skeleton.
"""
import json
import math
import struct
import sys

CT = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load(path):
    raw = open(path, "rb").read()
    if raw[:4] == b"glTF":
        off, j, binc = 12, None, b""
        while off + 8 <= len(raw):
            n, t = struct.unpack("<II", raw[off:off + 8])
            body = raw[off + 8:off + 8 + n]
            if t == 0x4E4F534A:
                j = json.loads(body)
            elif t == 0x004E4942:
                binc = body
            off += 8 + n
        return j, binc
    import os
    j = json.loads(raw)
    binc = b""
    for b in j.get("buffers", []):
        binc += open(os.path.join(os.path.dirname(path), b["uri"]), "rb").read()
    return j, binc


def read_acc(j, binc, idx):
    ac = j["accessors"][idx]
    bv = j["bufferViews"][ac["bufferView"]]
    fmt, sz = CT[ac["componentType"]]
    n = NC[ac["type"]]
    stride = bv.get("byteStride") or sz * n
    base = bv.get("byteOffset", 0) + ac.get("byteOffset", 0)
    norm = ac.get("normalized", False)
    div = {"B": 255.0, "H": 65535.0, "b": 127.0, "h": 32767.0}.get(fmt, 1.0) if norm else 1.0
    out = []
    for i in range(ac["count"]):
        row = struct.unpack_from("<" + fmt * n, binc, base + i * stride)
        out.append(tuple(v / div for v in row) if norm else row)
    return out


def mat4(t, r, s):
    x, y, z, w = r
    R = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[R[i][0] * s[0], R[i][1] * s[1], R[i][2] * s[2], t[i]] for i in range(3)] + [[0, 0, 0, 1]]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def local(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    return mat4(n.get("translation", (0, 0, 0)), n.get("rotation", (0, 0, 0, 1)), n.get("scale", (1, 1, 1)))


def world_positions(j):
    nodes = j["nodes"]
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent[c] = i
    cache = {}

    def W(i):
        if i in cache:
            return cache[i]
        m = local(nodes[i])
        cache[i] = mul(W(parent[i]), m) if i in parent else m
        return cache[i]
    return parent, W


def joint_table(j):
    """name -> (parent_joint_name_or_None, world_pos). Y-up glTF space."""
    nodes = j["nodes"]
    parent, W = world_positions(j)
    jset = set()
    for s in j.get("skins", []):
        jset.update(s["joints"])
    tab = {}
    for i in jset:
        p = parent.get(i)
        while p is not None and p not in jset:
            p = parent.get(p)
        m = W(i)
        tab[nodes[i].get("name", f"n{i}")] = (nodes[p].get("name") if p is not None else None,
                                               (m[0][3], m[1][3], m[2][3]))
    return tab


def main():
    path = sys.argv[1]
    orig_path = sys.argv[sys.argv.index("--original") + 1]
    tol = float(sys.argv[sys.argv.index("--tol") + 1]) if "--tol" in sys.argv else 1e-3
    errors, rep = [], {}
    j, binc = load(path)
    oj, _ = load(orig_path)

    # 1. skeleton
    new, old = joint_table(j), joint_table(oj)
    missing = sorted(set(old) - set(new))
    extra = sorted(set(new) - set(old))
    bad_parent, drift = [], []
    worst = 0.0
    for name, (par, pos) in old.items():
        if name not in new:
            continue
        if new[name][0] != par:
            bad_parent.append((name, par, new[name][0]))
        d = math.dist(pos, new[name][1])
        worst = max(worst, d)
        if d > tol:
            drift.append((name, round(d, 6)))
    rep["skeleton"] = {"original_joints": len(old), "exported_joints": len(new), "missing": missing,
                       "extra": extra, "parent_mismatch": bad_parent, "position_drift_over_tol": drift,
                       "worst_position_error_m": round(worst, 7), "tolerance_m": tol}
    if missing or extra or bad_parent or drift:
        errors.append("skeleton differs from original")

    # 2. skinning
    skins = j.get("skins", [])
    prims = []
    nodes = j["nodes"]
    for ni, n in enumerate(nodes):
        if "mesh" in n:
            for pi, pr in enumerate(j["meshes"][n["mesh"]]["primitives"]):
                prims.append((n.get("name", f"n{ni}"), n.get("skin"), pr))
    sk = []
    for name, skin, pr in prims:
        a = pr["attributes"]
        row = {"node": name, "skinned": skin is not None, "vertices": j["accessors"][a["POSITION"]]["count"]}
        if skin is not None and "JOINTS_0" in a and "WEIGHTS_0" in a:
            nj = len(skins[skin]["joints"])
            J, Wt = read_acc(j, binc, a["JOINTS_0"]), read_acc(j, binc, a["WEIGHTS_0"])
            oor = sum(1 for r, w in zip(J, Wt) for jj, ww in zip(r, w) if ww > 1e-6 and jj >= nj)
            devs = [abs(sum(w) - 1.0) for w in Wt]
            row.update(max_joint_index=max(max(r) for r in J), joints_in_skin=nj, influences_out_of_range=oor,
                       unweighted=sum(1 for w in Wt if sum(w) < 1e-6),
                       worst_weight_sum_error=round(max(devs), 5),
                       verts_sum_off_by_over_0_01=sum(1 for d in devs if d > 0.01))
            if oor or row["unweighted"] or row["verts_sum_off_by_over_0_01"]:
                errors.append(f"skinning problem in {name}")
        elif skin is not None:
            errors.append(f"{name} has a skin but is missing JOINTS_0 or WEIGHTS_0")
        elif any(k.startswith("JOINTS") for k in a):
            errors.append(f"{name} has JOINTS but no skin")
        sk.append(row)
    rep["primitives"] = sk
    rep["skinned_primitives"] = sum(1 for r in sk if r["skinned"])
    rep["rigid_primitives"] = [r["node"] for r in sk if not r["skinned"]]

    # 3. animations
    anims = j.get("animations", [])
    bad_target, unknown_joint = 0, set()
    allow_morphs = "--allow-morph-weights" in sys.argv
    morph_channels = []
    for an in anims:
        for ch in an["channels"]:
            t = ch["target"].get("node")
            if type(t) is not int or not 0 <= t < len(nodes):
                bad_target += 1
            else:
                nm = nodes[t].get("name")
                if ch["target"].get("path") == "weights" and allow_morphs:
                    mesh_index = nodes[t].get("mesh")
                    primitives = j["meshes"][mesh_index]["primitives"] if mesh_index is not None else []
                    targets = {len(primitive.get("targets", ())) for primitive in primitives}
                    sampler = an["samplers"][ch["sampler"]]
                    key_count = j["accessors"][sampler["input"]]["count"]
                    output = j["accessors"][sampler["output"]]
                    stride = 3 if sampler.get("interpolation") == "CUBICSPLINE" else 1
                    if len(targets) != 1 or 0 in targets or output["type"] != "SCALAR" or (
                            output["count"] != key_count * stride * next(iter(targets))):
                        bad_target += 1
                    else:
                        morph_channels.append({"clip": an.get("name"), "mesh_node": nm,
                                               "key_count": key_count, "target_count": next(iter(targets))})
                elif nm not in old:
                    unknown_joint.add(nm)
    rep["animations"] = {"clips": len(anims), "channels": sum(len(a["channels"]) for a in anims),
                         "bad_targets": bad_target, "targets_not_in_original_skeleton": sorted(unknown_joint)[:10],
                         "clip_names_sample": [a.get("name") for a in anims[:6]]}
    if allow_morphs:
        rep["animations"]["validated_morph_channels"] = morph_channels
    if bad_target or unknown_joint:
        errors.append("animation channels with invalid or non-original joint targets")
    rep["materials"] = [m.get("name") for m in j.get("materials", [])]
    rep["valid"] = not errors
    rep["errors"] = errors
    if "--json" in sys.argv:
        json.dump(rep, open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8"), indent=2)
    print(json.dumps(rep, indent=1))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
