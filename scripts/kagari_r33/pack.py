"""Write the verified R33 runtime ranges, reusing data from the R32 map."""
import argparse
import runpy
from pathlib import Path

R33 = "7ca785b4a5bb7551c536357f4d122838d46ab7b16e2049342a75010b8c56737b"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    shared = runpy.run_path(str(Path(__file__).resolve().parents[1] / "kagari_r32/pack.py"))
    shared["pack"](args.source, args.dest, previous_revision="r32", previous_hash=shared["R32"],
                   revision="r33", expected_hash=R33)
