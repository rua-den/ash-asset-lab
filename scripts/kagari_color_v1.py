"""Apply Kagari color-study palette to editable POC-01 costume (.blend).

Example:
blender -b --factory-startup -P scripts/kagari_color_v1.py -- \
  --input output/poc01/kagari_poc01.blend \
  --output output/kagari_color_v1.blend

This restores material editing only; it is not the lost V2 geometry builder.
"""
import argparse
import json
import os
from pathlib import Path
import sys
import bpy

def linear_hex(h):
    h = h.lstrip("#")
    s = [int(h[i:i+2], 16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in s)+(1.0,)

def main():
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--palette", default="docs/kagari_palette_v1.json")
    args = parser.parse_args(argv)
    spec = json.loads(Path(args.palette).read_text(encoding="utf-8"))
    source = Path(args.input).resolve()
    output = Path(args.output).resolve()
    if source == output:
        raise ValueError("Output must be separate from the source")
    bpy.ops.wm.open_mainfile(filepath=str(source))
    mapping = spec["material_targets"]
    missing = [name for name in mapping if name not in bpy.data.objects or bpy.data.objects[name].type != "MESH"]
    if missing:
        raise RuntimeError("Expected POC-01 costume mesh objects missing: "+str(missing))
    materials = {}
    for key, hex_value in spec["colors"].items():
        m = bpy.data.materials.new("ASH_Kagari_"+key)
        m.use_nodes = True
        node = m.node_tree.nodes.get("Principled BSDF")
        if node is None:
            raise RuntimeError("Missing Principled BSDF")
        node.inputs["Base Color"].default_value = linear_hex(hex_value)
        node.inputs["Roughness"].default_value = .55 if key=="brass" else .82
        node.inputs["Metallic"].default_value = .75 if key=="brass" else 0.0
        materials[key] = m
    for obj_name, key in mapping.items():
        mesh = bpy.data.objects[obj_name].data
        mesh.materials.clear()
        mesh.materials.append(materials[key])
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    assert output.is_file(), "Blender did not save output"
    print("PASS Kagari palette applied:", output)

if __name__ == "__main__":
    main()
