"""Verify the identical resolved E5C runtime package without extra dependencies."""
import hashlib
import json
import struct
from pathlib import Path
from urllib.parse import unquote

QA = Path(__file__).resolve().parent
ASSET = QA.parent / "KaneR4"
manifest = json.loads((QA / "ASSET_LAB_E5C.json").read_text(encoding="utf-8"))
pack = manifest["standard_gltf_package"]
content = {}
for filename, expected in pack["asset_hashes"].items():
    assert Path(filename).name == filename
    payload = (ASSET / filename).read_bytes()
    assert hashlib.sha256(payload).hexdigest() == expected, filename
    content[filename] = payload
draft = json.loads(content["Kane-R4-E5C.gltf"])
buffers = [content[unquote(b["uri"])] for b in draft["buffers"]]
assert [len(b) for b in buffers] == [b["byteLength"] for b in draft["buffers"]]
owner = content["Kane-R4.glb"]
jlen = struct.unpack_from("<I", owner, 12)[0]
original = json.loads(owner[20:20+jlen])
owner_bin = owner[28+jlen:]
assert all(original[k] == draft[k] for k in original if k not in ("accessors", "buffers", "bufferViews", "images"))
changed = set()
stream = hashlib.sha256()
for i, (old, new) in enumerate(zip(original["bufferViews"], draft["bufferViews"], strict=True)):
    off = new.get("byteOffset", 0)
    piece = buffers[new["buffer"]][off:off + new["byteLength"]]
    assert len(piece) == new["byteLength"], i
    off0 = old.get("byteOffset", 0)
    if piece != owner_bin[off0:off0 + old["byteLength"]]:
        changed.add(i)
    stream.update(struct.pack("<II", i, len(piece)))
    stream.update(piece)
expected = set(manifest["only_modified_from_owner"]["position_normal_buffer_view_ids"])
expected.add(manifest["only_modified_from_owner"]["retained_A2_neck_image_buffer_view_id"])
assert changed == expected
assert stream.hexdigest() == pack["decoded_buffer_view_sha256"]
for image, old in zip(draft["images"], original["images"], strict=True):
    view = draft["bufferViews"][old["bufferView"]]
    offset = view["byteOffset"]
    filename = unquote(image["uri"])
    assert Path(filename).name == filename
    assert (ASSET / filename).read_bytes() == buffers[view["buffer"]][offset:offset + view["byteLength"]]
print("Kane R4 E5C package PASS:", len(draft["bufferViews"]), "views", sorted(changed), stream.hexdigest())
