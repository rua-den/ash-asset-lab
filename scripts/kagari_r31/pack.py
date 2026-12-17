"""Reuse R28-V2 buffer views to serve the exact compact R31 GLB in the F5 viewer."""
import argparse
import hashlib
import json
from pathlib import Path

R28 = "94183efc961321671e5a12e077cdd80779fe4184a0674f2b41efd892645215dc"
R31 = "8a33c8813ef0c7184da5f61983da4141376d7bcb67ddd04fc59f04e7c89eb0d4"
CHUNK = 5_250_000
BUNDLE = Path(__file__).resolve().parents[2] / "input/kagari_d_preview"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load(path, expected):
    data = path.read_bytes()
    if digest(data) != expected:
        raise ValueError(f"Unexpected GLB digest for {path}")
    end = 20 + int.from_bytes(data[12:16], "little")
    views = json.loads(data[20:end])["bufferViews"]
    return data[:end + 8], data[end + 8:], views


def spans(data, views):
    for view in sorted(views, key=lambda v: v.get("byteOffset", 0)):
        offset = view.get("byteOffset", 0)
        length = view["byteLength"]
        yield offset, length, digest(data[offset:offset + length])


def pack(previous, current, out):
    _, old, old_views = load(previous, R28)
    header, new, views = load(current, R31)
    # Map the old BIN to the original shared files. The D header is skipped.
    files = [*sorted(BUNDLE.glob("KAGARI_SHOULDER_LEG.part*")),
             BUNDLE / "kagari_refinement_tail.bin",
             *sorted(BUNDLE.glob("kagari_portrait_suffix.part*"))]
    parts = {}
    ranges = []
    start = -2_546_160
    for path in files:
        data = path.read_bytes()
        parts[path.name] = data
        ranges.append((start, start + len(data), path.name))
        start += len(data)
    if b"".join(parts.values())[2_546_160:] != old:
        raise ValueError("Shared inputs do not match the R28-V2 BIN")

    old_offsets = {key: at for at, size, key in spans(old, old_views)}
    shared = []
    for at, size, key in spans(new, views):
        if key not in old_offsets:
            continue
        src = old_offsets[key]
        # Merge consecutive matching views including up to three alignment bytes.
        if shared:
            pos, off, n = shared[-1]
            if (0 <= at - pos - n <= 3 and src - off == at - pos and
                    old[off + n:src] == new[pos + n:at]):
                shared[-1] = (pos, off, at + size - pos)
                continue
        shared.append((at, src, size))

    head = "kagari_refinement_header.bin"
    parts[head] = header
    rows = [(head, 0, len(header))]
    extra = bytearray()

    def literal(data):
        while data:
            index, off = divmod(len(extra), CHUNK)
            n = min(len(data), CHUNK - off)
            rows.append((f"kagari_r31.part{index:02d}", off, n))
            extra.extend(data[:n])
            data = data[n:]

    cursor = 0
    for pos, src, n in shared:
        if n < 4096:
            continue
        literal(new[cursor:pos])
        for a, b, name in ranges:
            lo, hi = max(a, src), min(b, src + n)
            if hi > lo:
                rows.append((name, lo - a, hi - lo))
        cursor = pos + n
    literal(new[cursor:])
    for i, at in enumerate(range(0, len(extra), CHUNK)):
        parts[f"kagari_r31.part{i:02d}"] = extra[at:at + CHUNK]
    rebuilt = b"".join(parts[f][o:o + n] for f, o, n in rows)
    if digest(rebuilt) != R31:
        raise ValueError("Reconstruction failed")
    manifest = "".join(f"{f}\t{o}\t{n}\n" for f, o, n in rows).encode("ascii")
    out.mkdir(parents=True, exist_ok=True)
    for name, data in parts.items():
        if name == head or name.startswith("kagari_r31."):
            (out / name).write_bytes(data)
    (out / "kagari_r31.map").write_bytes(manifest)
    print(f"{len(rows)} ranges, {len(new) - len(extra)} bytes reused, map SHA-256 {digest(manifest)}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("previous", type=Path, help="Exact R28-V2 GLB")
    p.add_argument("current", type=Path, help="Exact R31 GLB")
    p.add_argument("out", type=Path, help="Staging folder for the new parts and range map")
    args = p.parse_args()
    pack(args.previous, args.current, args.out)
