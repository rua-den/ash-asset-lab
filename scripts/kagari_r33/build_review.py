"""Build a packed R33 scene using the R32 camera and lighting calibration."""
import runpy
from pathlib import Path

REVIEW = (
    "R33",
    "7ca785b4a5bb7551c536357f4d122838d46ab7b16e2049342a75010b8c56737b",
    "fde318cff5d9f6aa20f7391d5c73d457ddf65b01",
)

if __name__ == "__main__":
    builder = Path(__file__).resolve().parents[1] / "kagari_r32/build_review.py"
    runpy.run_path(str(builder), init_globals={"REVIEW": REVIEW})
