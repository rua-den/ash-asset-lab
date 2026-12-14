"""Compare V3 animation samples and frozen costume buffers with the V2 GLB."""

import argparse
import hashlib
import json
from pathlib import Path
import struct


class Asset:
    def __init__(self, filename):
        self.payload = Path(filename).read_bytes()
        if self.payload[:4] != b"glTF":
            raise ValueError(f"Invalid GLB: {filename}")
        json_size = struct.unpack_from("<I", self.payload, 12)[0]
        self.doc = json.loads(self.payload[20:20 + json_size])
        self.bin_start = 28 + json_size

    def signature(self, index):
        ac = self.doc["accessors"][index]
        view = self.doc["bufferViews"][ac["bufferView"]]
        size = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[ac["componentType"]]
        size *= {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[ac["type"]]
        offset = self.bin_start + view.get("byteOffset", 0) + ac.get("byteOffset", 0)
        stride = view.get("byteStride", size)
        if size == stride:
            data = self.payload[offset:offset + size * ac["count"]]
        else:
            data = b"".join(self.payload[offset + i*stride:offset + i*stride + size] for i in range(ac["count"]))
        return (ac["componentType"], ac["type"], ac["count"], ac.get("normalized", False),
                hashlib.sha256(data).hexdigest())

    def animations(self):
        result = {}
        for anim in self.doc["animations"]:
            entries = {}
            for channel in anim["channels"]:
                target = channel["target"]
                name = self.doc["nodes"][target["node"]]["name"]
                sampler = anim["samplers"][channel["sampler"]]
                key = (name, target["path"])
                if key in entries:
                    raise ValueError(f"Duplicate channel in {anim['name']}: {key}")
                entries[key] = (sampler.get("interpolation", "LINEAR"),
                                self.signature(sampler["input"]), self.signature(sampler["output"]))
            result[anim["name"]] = entries
        return result

    def costume(self):
        result = {}
        for node in self.doc["nodes"]:
            if "mesh" not in node or not node["name"].startswith("K_") or node["name"] == "K_Hair":
                continue
            primitives = self.doc["meshes"][node["mesh"]]["primitives"]
            result[node["name"]] = [
                (
                    self.signature(p["indices"]),
                    {key: self.signature(index) for key, index in p["attributes"].items()},
                    self.doc["materials"][p["material"]]["name"],
                )
                for p in primitives
            ]
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline")
    parser.add_argument("candidate")
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    baseline, candidate = Asset(args.baseline), Asset(args.candidate)
    prior, current = baseline.animations(), candidate.animations()
    old_costume, new_costume = baseline.costume(), candidate.costume()
    changed = sorted(name for name, original in old_costume.items() if new_costume.get(name) != original)
    report = {
        "baseline_sha256": hashlib.sha256(baseline.payload).hexdigest(),
        "candidate_sha256": hashlib.sha256(candidate.payload).hexdigest(),
        "clips": len(current),
        "animation_channels": sum(map(len, current.values())),
        "all_animation_samples_byte_equal": prior == current,
        "frozen_costume_objects": sorted(old_costume),
        "changed_costume_objects": changed,
    }
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    if changed or prior != current:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
