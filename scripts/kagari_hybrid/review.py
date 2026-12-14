"""Render the saved procedural candidate through the same studio as the hybrid."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "kagari")]

import bpy
import kg_anim as A
from common import OUT, VIEWS, render, studio


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blend", required=True, type=Path)
    parser.add_argument("--resolution", default=640, type=int)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()))
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE" and o.animation_data)
    for obj in list(bpy.context.scene.objects):
        if obj.type in {"LIGHT", "CAMERA"}:
            bpy.data.objects.remove(obj, do_unlink=True)
        elif obj.name.startswith("_Proxy") or obj.name == "Icosphere":
            obj.hide_render = True
    cam = studio()
    for view in VIEWS:
        clip, percentage = {"attack": ("Sword_Attack", 0.38), "roll": ("Roll", 0.45)}.get(
            view, ("Idle_Loop", 0))
        start, end = A.clip_range(arm, clip)
        A.pose(arm, clip, round(start + (end - start) * percentage))
        render(cam, view, OUT / f"existing_{view}.png", args.resolution)


if __name__ == "__main__":
    main()
