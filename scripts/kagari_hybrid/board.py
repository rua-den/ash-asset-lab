"""Assemble the canonical goal, fixed studio comparisons and isolated Godot capture."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/kagari_hybrid_v1"
BG = "#171c23"
PANEL = "#222b35"
INK = "#eee8dd"
MUTED = "#abb7c5"
ACCENT = "#e19b8f"


def font(size, bold=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def image_at(canvas, path, box):
    x, y, w, h = box
    with Image.open(path) as image:
        thumb = ImageOps.contain(image.convert("RGB"), (w, h), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x + (w - thumb.width) // 2, y + (h - thumb.height) // 2))


def board():
    w, panel, gap, margin = 1712, 508, 14, 40
    step = panel + 38
    rows = [
        ("Front", "front"), ("Three-quarter", "threequarter"), ("Side", "side"), ("Back", "back"),
        ("Face", "face"), ("Hood and hair", "hood"), ("Isometric", "isometric"),
        ("Sword attack", "attack"), ("Roll", "roll"), ("Godot gameplay camera", "gameplay"),
    ]
    canvas = Image.new("RGB", (w, 1120 + len(rows) * step + 22), BG)
    pen = ImageDraw.Draw(canvas)
    pen.text((margin, 36), "ASH ASSET LAB  /  CHARACTER REVIEW", font=font(23, True), fill=ACCENT)
    pen.text((margin, 80), "Kagari Hybrid V1", font=font(65, True), fill=INK)
    pen.text((margin, 164), "Canonical visual goal", font=font(30, True), fill=INK)
    image_at(canvas, ROOT / "docs/art/characters/kagari/KAGARI_VISUAL_GOAL_V1.png",
             (margin, 214, w - 2 * margin, 810))
    headers = ("Existing Blender", "Source Tripo", "Kagari Hybrid")
    left = [margin + i * (panel + gap) for i in range(3)]
    for x, label in zip(left, headers):
        pen.text((x, 1062), label, font=font(27, True), fill=INK)
    for i, (label, view) in enumerate(rows):
        y = 1120 + i * step
        pen.text((margin, y), label.upper(), font=font(18, True), fill=ACCENT)
        for x, prefix in zip(left, ("existing", "baseline_tripo", "hybrid")):
            pen.rectangle((x, y + 29, x + panel, y + 29 + panel), fill=PANEL)
            path = OUT / f"{prefix}_{view}.png"
            if view == "gameplay":
                path = OUT / "godot" / ("godot_gameplay.png" if prefix == "hybrid"
                                       else "existing_godot_gameplay.png")
                if prefix == "baseline_tripo":
                    path = OUT / "original_tripo_gameplay_not_available"
            if path.exists():
                image_at(canvas, path, (x, y + 29, panel, panel))
            else:
                pen.text((x + 28, y + 273), "Static source FBX", font=font(20), fill=MUTED)
    canvas.save(OUT / "comparison_board.png", optimize=True)


def face_trials():
    margin, size, gap = 26, 460, 10
    cols = ("repair", "adapt", "new")
    canvas = Image.new("RGB", (size * 3 + 2 * (gap + margin), size * 2 + 142), BG)
    pen = ImageDraw.Draw(canvas)
    pen.text((margin, 24), "Kagari  /  Face reconstruction trials", font=font(34, True), fill=INK)
    for i, (key, label) in enumerate(zip(cols, ("A  Repair Tripo", "B  Fit Quaternius", "C  Reconstruct surface"))):
        x = margin + i * (size + gap)
        pen.text((x, 86), label, font=font(20, True), fill=ACCENT)
        for j, view in enumerate(("face", "hood")):
            image_at(canvas, OUT / f"trial_{key}_{view}.png", (x, 116 + j * size, size, size))
    canvas.save(OUT / "face_trials.png", optimize=True)


if __name__ == "__main__":
    board()
    face_trials()
