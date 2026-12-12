"""Independent GLB validator (pure stdlib, no Blender needed).

    python -I scripts/validate_glb.py output/kagari_test/kagari_test.glb [--json out.json]

Checks: header/magic/version/length, chunk layout, JSON parse, buffer length,
bufferView/accessor bounds, triangle count, texture sizes (PNG/JPEG headers),
skins, animations. Exit code 1 on any error.
"""
import json
import struct
import sys

COMP = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


def image_size(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":  # JPEG: scan for SOF marker
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            m = data[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def validate(path):
    errors, info = [], {}
    raw = open(path, "rb").read()
    info["bytes"] = len(raw)
    if len(raw) < 20:
        return ["file too small"], info
    magic, ver, length = struct.unpack("<4sII", raw[:12])
    if magic != b"glTF":
        errors.append(f"bad magic {magic!r}")
    if ver != 2:
        errors.append(f"unexpected version {ver}")
    if length != len(raw):
        errors.append(f"header length {length} != file size {len(raw)}")
    off, j, binchunk = 12, None, b""
    while off + 8 <= len(raw):
        clen, ctype = struct.unpack("<II", raw[off:off + 8])
        body = raw[off + 8:off + 8 + clen]
        if len(body) != clen:
            errors.append("truncated chunk")
        if ctype == 0x4E4F534A:
            j = json.loads(body)
        elif ctype == 0x004E4942:
            binchunk = body
        off += 8 + clen + (0)
    if j is None:
        return errors + ["no JSON chunk"], info

    bvs, accs = j.get("bufferViews", []), j.get("accessors", [])
    if j.get("buffers") and j["buffers"][0].get("byteLength", 0) > len(binchunk):
        errors.append("buffer byteLength exceeds BIN chunk")
    for i, bv in enumerate(bvs):
        if bv.get("byteOffset", 0) + bv["byteLength"] > len(binchunk):
            errors.append(f"bufferView {i} out of range")
    for i, ac in enumerate(accs):
        if "bufferView" not in ac:
            continue
        bv = bvs[ac["bufferView"]]
        stride = bv.get("byteStride") or COMP[ac["componentType"]] * NCOMP[ac["type"]]
        need = ac.get("byteOffset", 0) + stride * (ac["count"] - 1) + COMP[ac["componentType"]] * NCOMP[ac["type"]]
        if ac["count"] and need > bv["byteLength"]:
            errors.append(f"accessor {i} exceeds bufferView")

    tris = verts = prims = 0
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            prims += 1
            mode = p.get("mode", 4)
            verts += accs[p["attributes"]["POSITION"]]["count"]
            n = accs[p["indices"]]["count"] if "indices" in p else accs[p["attributes"]["POSITION"]]["count"]
            if mode == 4:
                tris += n // 3
    info.update(meshes=len(j.get("meshes", [])), primitives=prims, triangles=tris, vertices=verts,
                nodes=len(j.get("nodes", [])), materials=len(j.get("materials", [])),
                skins=len(j.get("skins", [])), joints=sum(len(s["joints"]) for s in j.get("skins", [])),
                animations=len(j.get("animations", [])), extensions_used=j.get("extensionsUsed", []))
    textures = []
    for im in j.get("images", []):
        if "bufferView" in im:
            bv = bvs[im["bufferView"]]
            data = binchunk[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
            sz = image_size(data)
            textures.append({"mime": im.get("mimeType"), "width": sz[0] if sz else None,
                             "height": sz[1] if sz else None, "bytes": len(data)})
            if not sz:
                errors.append("could not read image header")
    info["textures"] = textures
    if not tris:
        errors.append("no triangles found")
    return errors, info


if __name__ == "__main__":
    errs, inf = validate(sys.argv[1])
    out = {"valid": not errs, "errors": errs, **inf}
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))
    sys.exit(1 if errs else 0)
