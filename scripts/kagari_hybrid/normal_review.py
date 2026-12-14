"""Render an A/B tangent normal convention check without editing the shipped maps."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np
from common import OUT, render


def main():
    bpy.ops.wm.open_mainfile(filepath=str(OUT / "kagari_hybrid_v1.blend"))
    cam = bpy.context.scene.camera
    render(cam, "hood", OUT / "normal_positive_y.png", 480)
    material = bpy.data.materials["Kagari woven cloth leather brass atlas"]
    normal = next(node for node in material.node_tree.nodes if node.type == "TEX_IMAGE"
                  and node.image.name == "normal.png")
    src = normal.image
    w, h = src.size
    pixels = np.empty(w * h * 4, dtype=np.float32)
    src.pixels.foreach_get(pixels)
    pixels[1::4] = 1 - pixels[1::4]
    flipped = bpy.data.images.new("Temporary normal Y inversion", w, h, alpha=False)
    flipped.colorspace_settings.name = "Non-Color"
    flipped.pixels.foreach_set(pixels)
    flipped.update()
    normal.image = flipped
    render(cam, "hood", OUT / "normal_inverted_y.png", 480)


if __name__ == "__main__":
    main()
