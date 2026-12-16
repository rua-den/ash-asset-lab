"""Package an append-only update against the exact original Kagari D BIN."""
from hashlib import sha256
from pathlib import Path
import argparse
import struct

BASE_SHA = "adac77c828622ce2e9db90254c6f7a271f3b958e45db27d6974e0f163422544d"


def split(path):
    data = path.read_bytes()
    magic, version, size, json_size, kind = struct.unpack_from("<4sIII4s", data)
    if (magic, version, size, kind) != (b"glTF", 2, len(data), b"JSON"):
        raise ValueError(f"Invalid GLB header: {path}")
    at = 20 + json_size
    bin_size, kind = struct.unpack_from("<I4s", data, at)
    if kind != b"BIN\0" or at + 8 + bin_size != len(data):
        raise ValueError(f"Expected exactly one BIN chunk: {path}")
    return data[:at + 8], data[at + 8:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", type=Path)
    ap.add_argument("candidate", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    if sha256(args.base.read_bytes()).hexdigest() != BASE_SHA:
        raise ValueError("Wrong Kagari D baseline")
    base_header, base_bin = split(args.base)
    head, payload = split(args.candidate)
    if not payload.startswith(base_bin):
        raise ValueError("Candidate is not an append-only graft onto the original BIN")
    tail = payload[len(base_bin):]
    sha = sha256(head + base_bin + tail).hexdigest()
    if sha != sha256(args.candidate.read_bytes()).hexdigest():
        raise ValueError("Reconstructed candidate hash differs")
    args.output.mkdir(parents=True, exist_ok=True)
    args.output.joinpath("kagari_refinement_header.bin").write_bytes(head)
    args.output.joinpath("kagari_refinement_tail.bin").write_bytes(tail)
    print(f"{sha} {len(base_header)} {len(base_bin)} {len(head)} {len(tail)}")


if __name__ == "__main__":
    main()
