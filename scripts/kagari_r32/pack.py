"""Stage the exact R32 runtime using unchanged ranges from the R31 bundle."""
import argparse
import hashlib
import json
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[2] / "input/kagari_d_preview"
R31 = "8a33c8813ef0c7184da5f61983da4141376d7bcb67ddd04fc59f04e7c89eb0d4"
R32 = "f43ec698aba2c7c1d3239c54af62cac9de5fec453fa4880b41e4f7a893e73fcf"
CHUNK = 5_250_000


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_source(revision, checksum):
    data = bytearray()
    ranges = []
    for line in (BUNDLE / f"kagari_{revision}.map").read_text(encoding="ascii").splitlines():
        name, offset, size = line.split("\t")
        if Path(name).name != name or name in (".", ".."):
            raise ValueError(name)
        with (BUNDLE / name).open("rb") as src:
            src.seek(int(offset))
            start = len(data)
            data.extend(src.read(int(size)))
            ranges.append((start, len(data), name, int(offset)))
    if digest(data) != checksum:
        raise ValueError(f"{revision} source bundle checksum mismatch")
    return data, ranges


def views(data):
    end = 20 + int.from_bytes(data[12:16], "little")
    doc = json.loads(data[20:end])
    for view in sorted(doc["bufferViews"], key=lambda v: v.get("byteOffset", 0)):
        pos = end + 8 + view.get("byteOffset", 0)
        n = view["byteLength"]
        yield pos, n, digest(data[pos:pos + n])


def pack(source, dest, *, previous_revision="r31", previous_hash=R31,
         revision="r32", expected_hash=R32):
    current = source.read_bytes()
    if digest(current) != expected_hash:
        raise ValueError(f"Expected the verified {revision} GLB")
    previous, ranges = read_source(previous_revision, previous_hash)
    old = {key: pos for pos, size, key in views(previous)}
    shared = []
    for pos, size, key in views(current):
        if key not in old:
            continue
        at = old[key]
        if shared:
            p, q, n = shared[-1]
            if (0 <= pos - p - n <= 3 and at - q == pos - p
                    and current[p+n:pos] == previous[q+n:at]):
                shared[-1] = (p, q, pos - p + size)
                continue
        shared.append((pos, at, size))

    rows = []
    extra = bytearray()

    def add_bytes(start, stop):
        while start < stop:
            i, offset = divmod(len(extra), CHUNK)
            n = min(stop - start, CHUNK - offset)
            rows.append((f"kagari_{revision}.part{i:02d}", offset, n))
            extra.extend(current[start:start+n])
            start += n

    cursor = 0
    for pos, at, size in shared:
        if size < 4096:
            continue
        add_bytes(cursor, pos)
        for begin, end, name, offset in ranges:
            lo, hi = max(begin, at), min(end, at + size)
            if hi > lo:
                rows.append((name, offset + lo - begin, hi - lo))
        cursor = pos + size
    add_bytes(cursor, len(current))

    dest.mkdir(parents=True, exist_ok=True)
    for i, start in enumerate(range(0, len(extra), CHUNK)):
        (dest / f"kagari_{revision}.part{i:02d}").write_bytes(extra[start:start + CHUNK])
    check = hashlib.sha256()
    for name, offset, size in rows:
        folder = dest if name.startswith(f"kagari_{revision}.") else BUNDLE
        with (folder / name).open("rb") as src:
            src.seek(offset)
            check.update(src.read(size))
    if check.hexdigest() != expected_hash:
        raise ValueError(f"Reconstructed {revision} checksum mismatch")
    recipe = "".join(f"{name}\t{offset}\t{size}\n" for name, offset, size in rows).encode("ascii")
    (dest / f"kagari_{revision}.map").write_bytes(recipe)
    print(f"Reused {len(current)-len(extra)} bytes, added {len(extra)} bytes")
    print(f"{len(rows)} ranges, map SHA-256 {digest(recipe)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    pack(args.source, args.dest)
