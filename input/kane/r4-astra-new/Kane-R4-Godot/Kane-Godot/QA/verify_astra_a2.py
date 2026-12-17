"""Verify the paired R4 / A2 glTF inputs without Godot or third-party deps."""
import hashlib
import json
import struct
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
ASSET = ROOT.parent / "KaneR4"
manifest = json.loads((ROOT / "ASSET_LAB_A2.json").read_text(encoding="utf-8"))
package = manifest["standard_gltf_package"]
files = {}
for name, expected in package["asset_hashes"].items():
    assert Path(name).name == name, name
    data = (ASSET / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, name
    files[name] = data
packed = json.loads(files["Kane-R4-A2.gltf"])
buffers = [files[unquote(b["uri"])] for b in packed["buffers"]]
assert [len(b) for b in buffers] == [b["byteLength"] for b in packed["buffers"]]

owner_bytes = files["Kane-R4.glb"]
owner_json_n = struct.unpack_from("<I", owner_bytes, 12)[0]
original = json.loads(owner_bytes[20:20+owner_json_n])
owner_bin = owner_bytes[28+owner_json_n:]
assert all(original[k] == packed[k] for k in original if k not in ("buffers", "bufferViews", "images"))
changed = set()
stream = hashlib.sha256()
for i, (owner, new) in enumerate(zip(original["bufferViews"], packed["bufferViews"], strict=True)):
    off = new["byteOffset"]
    chunk = buffers[new["buffer"]][off:off + new["byteLength"]]
    assert len(chunk) == new["byteLength"], i
    old = owner["byteOffset"]
    if chunk != owner_bin[old:old + owner["byteLength"]]:
        changed.add(i)
    stream.update(struct.pack("<II", i, len(chunk)))
    stream.update(chunk)
assert changed == set(manifest["changed_binary_views"].values())
assert stream.hexdigest() == package["decoded_buffer_view_sha256"]
for image, old in zip(packed["images"], original["images"], strict=True):
    view = packed["bufferViews"][old["bufferView"]]
    offset = view["byteOffset"]
    name = unquote(image["uri"])
    assert Path(name).name == name
    assert (ASSET / name).read_bytes() == buffers[view["buffer"]][offset:offset + view["byteLength"]]
print("Kane R4 A2 package PASS:", len(packed["bufferViews"]), "verified views", sorted(changed), stream.hexdigest())
