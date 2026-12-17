"""Build a packed R34 scene with calibrated side views."""
import runpy
from pathlib import Path

REVIEW = (
    "R34",
    "3a5d159075b4e5c132186c2f63cd385ca90188100f0863a70b08590fa3542b9f",
    "ae625e615fed5716cd6a032d43a12fe3ee9f2dd0",
)

if __name__ == "__main__":
    builder = Path(__file__).resolve().parents[1] / "kagari_r32/build_review.py"
    runpy.run_path(str(builder), init_globals={"REVIEW": REVIEW, "CALIBRATE_PROFILES": True})
