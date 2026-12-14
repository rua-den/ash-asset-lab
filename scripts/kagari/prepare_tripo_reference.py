"""Prepare one character-only input from the locked Kagari V1 board.

Run from repository root: python scripts/kagari/prepare_tripo_reference.py
Requires Pillow. No network access or credit consumption.
"""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png"
OUTPUT = ROOT / "output/kagari_tripo/reference_front.png"

def main():
    with Image.open(SOURCE) as source:
        source = source.convert("RGB")
        w, h = source.size
        if abs(w / h - 1.5) > 0.01:
            raise ValueError(f"Unexpected goal board dimensions: {w}x{h}")
        # Coordinates on the 1536x1024 board, scaled to source dimensions.
        # Exclude the title, nearby turnaround poses and expression panels.
        coords = (335, 32, 529, 507)
        x0, y0, x1, y1 = [round(v * (w / 1536 if i % 2 == 0 else h / 1024)) for i, v in enumerate(coords)]
        cropped = source.crop((x0, y0, x1, y1))
        padded = ImageOps.expand(cropped, border=(24, 12, 24, 12), fill=(25, 25, 25))
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        padded.save(OUTPUT)
    print(f"Review before upload: {OUTPUT}")

if __name__ == "__main__":
    main()
