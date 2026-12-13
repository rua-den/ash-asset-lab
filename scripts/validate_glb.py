"""Independent GLB validator (pure stdlib, no Blender needed).

    python -I scripts/validate_glb.py output/kagari_test/kagari_test.glb [--json out.json] [--embedded-textures]

Checks: header/magic/version/length, chunk layout, JSON parse, buffer length,
bufferView/accessor bounds, triangle count, texture sizes (PNG/JPEG headers),
skins, animations. Exit code 1 on any error.
"""
import argparse
import json
import struct
import sys

COMP = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


def image_size(data):
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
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


def texture_references(material):
    """Yield texture slots in core PBR materials and their extensions."""
    for key, value in material.items():
        if key == "extras" or not isinstance(value, dict):
            continue
        if key.endswith("Texture"):
            yield key, value.get("index")
        else:
            yield from texture_references(value)


def validate(path, embedded_textures=False):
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
    images = j.get("images", [])
    for i, im in enumerate(images):
        if embedded_textures and ("bufferView" not in im or "uri" in im):
            errors.append(f"image {i} is not embedded in the GLB")
        if "bufferView" in im:
            view = im["bufferView"]
            if type(view) is not int or not 0 <= view < len(bvs):
                errors.append(f"image {i} has an invalid bufferView")
                continue
            bv = bvs[view]
            data = binchunk[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
            sz = image_size(data)
            textures.append({"mime": im.get("mimeType"), "width": sz[0] if sz else None,
                             "height": sz[1] if sz else None, "bytes": len(data)})
            if not sz or min(sz) < 1:
                errors.append(f"could not read image {i} dimensions")
            elif embedded_textures and max(sz) > 2048:
                errors.append(f"image {i} exceeds 2048 pixels")
    if embedded_textures:
        gltf_textures = j.get("textures", [])
        for i, texture in enumerate(gltf_textures):
            source = texture.get("source")
            if type(source) is not int or not 0 <= source < len(images):
                errors.append(f"texture {i} has an invalid image source")
        for i, material in enumerate(j.get("materials", [])):
            for slot, index in texture_references(material):
                if type(index) is not int or not 0 <= index < len(gltf_textures):
                    errors.append(f"material {i} has an invalid {slot} reference")
    info["textures"] = textures
    if not tris:
        errors.append("no triangles found")
    return errors, info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb")
    parser.add_argument("--json")
    parser.add_argument("--embedded-textures", action="store_true",
                        help="require embedded PNG/JPEG textures within the 2048-pixel budget")
    args = parser.parse_args()
    errs, inf = validate(args.glb, embedded_textures=args.embedded_textures)
    out = {"valid": not errs, "errors": errs, **inf}
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))
    sys.exit(1 if errs else 0)
