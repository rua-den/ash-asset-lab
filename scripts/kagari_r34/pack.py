"""Write the verified R34 runtime ranges, reusing data from the R33 map."""
import argparse
import runpy
from pathlib import Path

R33 = "7ca785b4a5bb7551c536357f4d122838d46ab7b16e2049342a75010b8c56737b"
R34 = "3a5d159075b4e5c132186c2f63cd385ca90188100f0863a70b08590fa3542b9f"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    shared = runpy.run_path(str(Path(__file__).resolve().parents[1] / "kagari_r32/pack.py"))
    shared["pack"](args.source, args.dest, previous_revision="r33", previous_hash=R33,
                   revision="r34", expected_hash=R34)
