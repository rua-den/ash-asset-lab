"""Re-grade the original atlas while retaining its seams and wear in 2K PBR maps."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
INPUT = next((ROOT / "input/female warrior 3d model").glob("*.fbm"))
OUT = ROOT / "output/kagari_hybrid_v1/textures"


def ramp(lo, hi, x):
    alpha = np.clip((x - lo) / (hi - lo), 0, 1)
    return alpha * alpha * (3 - 2 * alpha)


def load(pattern, mode):
    with Image.open(next(INPUT.glob(pattern))) as image:
        return np.asarray(image.convert(mode).resize((2048, 2048), Image.Resampling.LANCZOS),
                          dtype=np.float32) / 255


def save(name, pixels):
    image = Image.fromarray(np.uint8(np.round(np.clip(pixels, 0, 1) * 255)))
    image.save(OUT / name)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    palette = json.loads((ROOT / "docs/kagari_palette_v1.json").read_text())["colors"]

    def target(name):
        return np.array(list(bytes.fromhex(palette[name][1:]))) / 255

    rgb = load("tripo_image*.jpg", "RGB")
    red, green, blue = np.moveaxis(rgb, -1, 0)
    luma = 0.2126 * red + 0.7152 * green + 0.0722 * blue
    wine = ramp(0.055, 0.15, red - green) * (1 - ramp(0.35, 0.52, green))
    ivory = ramp(0.34, 0.61, luma) * (1 - ramp(0.11, 0.29, red - blue))
    hardware = ramp(0.06, 0.16, green - blue) * ramp(0.25, 0.47, luma) * (1 - wine)
    dark = (1 - ramp(0.19, 0.33, luma)) * (1 - wine) * (1 - hardware)
    graded = rgb.copy()
    for mask, color, reference, blend in (
        (dark, "charcoal", 0.23, 0.28),
        (wine, "wine", 0.29, 0.52),
        (ivory, "ivory", 0.68, 0.26),
        (hardware, "brass", 0.57, 0.31),
    ):
        strength = (mask * blend)[..., None]
        graded = graded * (1 - strength) + target(color) * (luma / reference)[..., None] * strength

    # Attenuate baked red highlights separately from actual roughness.
    pigment = target("wine") * (0.43 + 0.84 * np.clip(luma, 0.06, 0.55))[..., None]
    graded = graded * (1 - 0.72 * wine[..., None]) + pigment * 0.72 * wine[..., None]
    rough = load("*roughness.jpg", "L")
    metal = load("*metallic.jpg", "L")
    rough = np.clip(0.56 + 0.31 * rough + 0.14 * wine + 0.10 * ivory - 0.16 * hardware, 0, 1)
    metal = metal * np.clip(hardware * 0.68 + 0.045, 0, 0.72)
    normal = load("Normal.jpg", "RGB")
    normal = 0.5 + (normal - 0.5) * np.array((0.74, 0.74, 1.0))
    save("base_color.png", graded)
    save("roughness.png", rough)
    save("metallic.png", metal)
    save("normal.png", normal)


if __name__ == "__main__":
    main()
